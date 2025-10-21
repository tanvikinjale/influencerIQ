from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import torch
import torch.nn.functional as F
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
import matplotlib.pyplot as plt
from collections import defaultdict
import base64
import io
import os
from googleapiclient.discovery import build
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col, avg as spark_avg
from pyspark.sql.types import StructType, StructField, StringType, FloatType, MapType
import redis
import json
import sys


# ----------------------
# Initialize Router & Spark
# ----------------------
router = APIRouter()

# Initialize Spark Session (singleton pattern)
spark = None

def get_spark_session():
    global spark
    if spark is None:

        python_path = sys.executable
        os.environ['PYSPARK_PYTHON'] = python_path
        os.environ['PYSPARK_DRIVER_PYTHON'] = python_path

        spark = SparkSession.builder \
            .appName("YouTubeAnalysis") \
            .config("spark.executor.memory", "4g") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.cores", "4") \
            .config("spark.default.parallelism", "8") \
            .getOrCreate()
        
       
    return spark

# ----------------------
# Global variables
# ----------------------
sent_model = None
sent_tokenizer = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
label_map = {0: "negative", 1: "neutral", 2: "positive"}

YOUTUBE_API_KEY = "AIzaSyAGzED9S1a-M8lqUEaqqlIedyDWorAjT8g"
youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

# ----------------------
# Load model on startup
# ----------------------
@router.on_event("startup")
def load_sentiment_model():
    global sent_model, sent_tokenizer

    # Navigate from app/routers/ to app/models/
    router_dir = os.path.dirname(os.path.abspath(__file__))  # app/routers/
    app_dir = os.path.dirname(router_dir)  # app/
    models_base_path = os.path.join(app_dir, 'models')
    sent_model_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_model"))
    sent_tokenizer_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_tokenizer"))

    try:
        sent_model = DistilBertForSequenceClassification.from_pretrained(sent_model_path)
        sent_tokenizer = DistilBertTokenizerFast.from_pretrained(sent_tokenizer_path)
        sent_model.to(device)
        sent_model.eval()
        
        # Initialize Spark
        get_spark_session()
        
        print("✅ Sentiment model and Spark initialized successfully.")
    except Exception as e:
        print(f"❌ Error loading model or initializing services: {str(e)}")

# ----------------------
# Request Model
# ----------------------
class SentimentRequest(BaseModel):
    channel_id: str
    max_videos: int = 5
    max_comments_per_video: int = 100

# ----------------------
# Broadcast Model to Spark Workers
# ----------------------
def broadcast_model_to_workers(spark_session):
    """Broadcast the model and tokenizer to all Spark workers"""
    model_broadcast = spark_session.sparkContext.broadcast({
        'model_path': os.path.normpath(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 
            '..', 'models', 'sarcasm_aware_sentiment_model'
        )),
        'tokenizer_path': os.path.normpath(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 
            '..', 'models', 'sarcasm_aware_sentiment_tokenizer'
        ))
    })
    return model_broadcast

# ----------------------
# Distributed Prediction Function (runs on Spark workers)
# ----------------------
def predict_sentiment_spark(text):
    """Prediction function that runs on each Spark worker"""
    try:
        # Load model on worker (cached per executor)
        if not hasattr(predict_sentiment_spark, 'model'):
            from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
            import torch
            
            model_path = predict_sentiment_spark.model_path
            tokenizer_path = predict_sentiment_spark.tokenizer_path
            
            predict_sentiment_spark.model = DistilBertForSequenceClassification.from_pretrained(model_path)
            predict_sentiment_spark.tokenizer = DistilBertTokenizerFast.from_pretrained(tokenizer_path)
            predict_sentiment_spark.device = torch.device("cpu")  # Workers use CPU
            predict_sentiment_spark.model.to(predict_sentiment_spark.device)
            predict_sentiment_spark.model.eval()
        
        # Tokenize and predict
        inputs = predict_sentiment_spark.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=128
        ).to(predict_sentiment_spark.device)
        
        with torch.no_grad():
            outputs = predict_sentiment_spark.model(**inputs)
            logits = outputs.logits
            probs = F.softmax(logits, dim=-1).cpu().numpy()[0]
        
        label_map = {0: "negative", 1: "neutral", 2: "positive"}
        prob_dict = {label_map[i]: float(probs[i] * 100) for i in range(len(probs))}
        predicted_label = max(prob_dict, key=prob_dict.get)
        
        return {
            'predicted_label': predicted_label,
            'negative': prob_dict['negative'],
            'neutral': prob_dict['neutral'],
            'positive': prob_dict['positive']
        }
    except Exception as e:
        return {
            'predicted_label': 'neutral',
            'negative': 33.33,
            'neutral': 33.33,
            'positive': 33.33,
            'error': str(e)
        }

# ----------------------
# Fetch comments with pagination
# ----------------------
def fetch_all_comments_parallel(channel_id, max_videos=10, max_comments=100):
    """Fetch comments from multiple videos in parallel"""
    # Get video IDs
    video_request = youtube.search().list(
        part="id",
        channelId=channel_id,
        maxResults=max_videos,
        order="date",
        type="video"
    )
    video_response = video_request.execute()
    
    video_ids = [item["id"]["videoId"] for item in video_response.get("items", [])]
    
    if not video_ids:
        return []
    
    # Fetch comments for all videos (can be parallelized with ThreadPoolExecutor)
    all_comments = []
    from concurrent.futures import ThreadPoolExecutor
    
    def fetch_video_comments(video_id):
        comments = []
        try:
            comment_request = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=max_comments,
                textFormat="plainText"
            )
            comment_response = comment_request.execute()
            
            for c in comment_response.get("items", []):
                comment_text = c["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                comments.append({
                    'video_id': video_id,
                    'comment': comment_text
                })
        except Exception as e:
            print(f"Error fetching comments for video {video_id}: {e}")
        
        return comments
    
    # Parallel fetch using thread pool
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = executor.map(fetch_video_comments, video_ids)
        for result in results:
            all_comments.extend(result)
    
    return all_comments

# ----------------------
# Spark-based Distributed Analysis
# ----------------------
def analyze_with_spark(comments_data, model_broadcast):
    """Process comments using Spark distributed computing"""
    spark_session = get_spark_session()
    
    # Create DataFrame from comments
    schema = StructType([
        StructField("video_id", StringType(), True),
        StructField("comment", StringType(), True)
    ])
    
    comments_df = spark_session.createDataFrame(comments_data, schema=schema)
    
    # Define UDF for sentiment prediction
    sentiment_schema = StructType([
        StructField("predicted_label", StringType(), True),
        StructField("negative", FloatType(), True),
        StructField("neutral", FloatType(), True),
        StructField("positive", FloatType(), True)
    ])
    
    # Set model paths for worker function
    predict_sentiment_spark.model_path = model_broadcast.value['model_path']
    predict_sentiment_spark.tokenizer_path = model_broadcast.value['tokenizer_path']
    
    sentiment_udf = udf(predict_sentiment_spark, sentiment_schema)
    
    # Apply sentiment analysis in parallel
    results_df = comments_df.withColumn("sentiment", sentiment_udf(col("comment")))
    
    # Extract sentiment fields
    results_df = results_df.select(
        col("video_id"),
        col("comment"),
        col("sentiment.predicted_label").alias("predicted_label"),
        col("sentiment.negative").alias("negative"),
        col("sentiment.neutral").alias("neutral"),
        col("sentiment.positive").alias("positive")
    )
    
    # Calculate aggregated statistics
    avg_stats = results_df.agg(
        spark_avg("negative").alias("avg_negative"),
        spark_avg("neutral").alias("avg_neutral"),
        spark_avg("positive").alias("avg_positive")
    ).collect()[0]
    
    # Collect detailed results
    detailed_results = results_df.collect()
    
    return {
        'avg_negative': float(avg_stats['avg_negative']),
        'avg_neutral': float(avg_stats['avg_neutral']),
        'avg_positive': float(avg_stats['avg_positive']),
        'total_comments': len(detailed_results),
        'detailed_results': [row.asDict() for row in detailed_results[:100]]  # Limit for response
    }

# ----------------------
# Plot Helper (base64)
# ----------------------
def plot_sentiment_distribution(avg_probs):
    labels = list(avg_probs.keys())
    values = list(avg_probs.values())

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].pie(values, labels=labels, autopct='%1.1f%%',
                colors=['#ff6666', '#ffcc66', '#66b3ff'])
    axes[0].set_title("Average Sentiment Distribution (Pie Chart)")

    axes[1].bar(labels, values, color=['#ff6666', '#ffcc66', '#66b3ff'])
    axes[1].set_ylabel("Average Probability (%)")
    axes[1].set_title("Average Sentiment Distribution (Bar Chart)")

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode()
    plt.close(fig)

    return img_base64

# ----------------------
# API Endpoint with Spark
# ----------------------
@router.post("/analyze_sentiment")
def analyze_sentiment(req: SentimentRequest):
    if not req.channel_id:
        raise HTTPException(status_code=400, detail="No channel_id provided")
    
    # Fetch comments in parallel
    print(f"Fetching comments for channel: {req.channel_id}")
    comments_data = fetch_all_comments_parallel(
        req.channel_id, 
        max_videos=req.max_videos,
        max_comments=req.max_comments_per_video
    )
    
    if not comments_data:
        raise HTTPException(status_code=404, detail="No comments found for this channel")
    
    print(f"Fetched {len(comments_data)} comments. Starting Spark analysis...")
    
    # Broadcast model to Spark workers
    spark_session = get_spark_session()
    model_broadcast = broadcast_model_to_workers(spark_session)
    
    # Analyze with Spark
    spark_results = analyze_with_spark(comments_data, model_broadcast)
    
    # Prepare response
    avg_probs = {
        'negative': round(spark_results['avg_negative'], 2),
        'neutral': round(spark_results['avg_neutral'], 2),
        'positive': round(spark_results['avg_positive'], 2)
    }
    
    img_base64 = plot_sentiment_distribution(avg_probs)
    
    response = {
        "channel_id": req.channel_id,
        "total_comments": spark_results['total_comments'],
        "average_probabilities": avg_probs,
        "sentiment_distribution_chart": img_base64,
        "processing_method": "Apache Spark (Distributed)",
        "sample_results": spark_results['detailed_results'][:10]
    }
    
    return response

# ----------------------
# Batch Processing Endpoint
# ----------------------
@router.post("/analyze_sentiment_batch")
def analyze_sentiment_batch(channel_ids: list[str]):
    """Analyze multiple channels in parallel using Spark"""
    if not channel_ids:
        raise HTTPException(status_code=400, detail="No channel IDs provided")
    
    spark_session = get_spark_session()
    results = []
    
    for channel_id in channel_ids:
        try:
            result = analyze_sentiment(SentimentRequest(
                channel_id=channel_id,
                max_videos=5,
                max_comments_per_video=50
            ))
            results.append({
                "channel_id": channel_id,
                "status": "success",
                "data": result
            })
        except Exception as e:
            results.append({
                "channel_id": channel_id,
                "status": "error",
                "error": str(e)
            })
    
    return {"batch_results": results}