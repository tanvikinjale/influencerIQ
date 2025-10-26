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
import time
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import sys
import pickle
import os
import base64
from dotenv import load_dotenv
load_dotenv()

# ----------------------
# Initialize Router
# ----------------------
router = APIRouter()

# ----------------------
# Spark Configuration for Windows
# ----------------------
def create_spark_session():
    """Create Spark session with Windows-specific configuration"""
    try:
        import os
        import sys
        
        # Set Python executable paths for Windows
        python_executable = sys.executable
        os.environ['PYSPARK_PYTHON'] = python_executable
        os.environ['PYSPARK_DRIVER_PYTHON'] = python_executable
        
        print(f"🔧 Using Python executable: {python_executable}")
        
        from pyspark.sql import SparkSession
        
        spark = SparkSession.builder \
            .appName("SentimentAnalysis") \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.executor.memory", "2g") \
            .config("spark.driver.memory", "2g") \
            .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
            .config("spark.python.worker.reuse", "true") \
            .config("spark.sql.execution.arrow.pyspark.enabled", "false") \
            .config("spark.sql.legacy.allowUntypedScalaUDF", "true") \
            .getOrCreate()
        
        # Test Spark
        test_rdd = spark.sparkContext.parallelize([1, 2, 3])
        count = test_rdd.count()
        print(f"✅ Spark session created successfully. Test count: {count}")
        print(f"🌐 Spark UI URL: {spark.sparkContext.uiWebUrl}")
        return spark
        
    except Exception as e:
        print(f"❌ Spark session creation failed: {e}")
        print("🔄 Falling back to local processing mode")
        return None

# Initialize Spark
spark = create_spark_session()

# ----------------------
# Global variables
# ----------------------
sent_model = None
sent_tokenizer = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
label_map = {0: "negative", 1: "neutral", 2: "positive"}

#YOUTUBE_API_KEY = "AIzaSyAGzED9S1a-M8lqUEaqqlIedyDWorAjT8g"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

# ----------------------
# Load model on startup and prepare for Spark distribution
# ----------------------
@router.on_event("startup")
def load_sentiment_model():
    global sent_model, sent_tokenizer

    model_dir = os.path.dirname(os.path.abspath(__file__))
    models_base_path = os.path.join(model_dir, '..', 'models')
    sent_model_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_model"))
    sent_tokenizer_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_tokenizer"))

    try:
        print("🔄 Loading sentiment model...")
        sent_model = DistilBertForSequenceClassification.from_pretrained(sent_model_path)
        sent_tokenizer = DistilBertTokenizerFast.from_pretrained(sent_tokenizer_path)
        sent_model.to(device)
        sent_model.eval()
        print("✅ Sentiment model and tokenizer loaded successfully.")
        
        # Broadcast model paths to Spark workers
        if spark is not None:
            spark.sparkContext.broadcast(sent_model_path)
            spark.sparkContext.broadcast(sent_tokenizer_path)
            print("✅ Model paths broadcasted to Spark workers")
            
    except Exception as e:
        print(f"❌ Error loading model or tokenizer: {str(e)}")

# ----------------------
# Request Model
# ----------------------
class SentimentRequest(BaseModel):
    channel_id: str

# ----------------------
# Local Prediction Function
# ----------------------
def predict_sentiment_local(text: str):
    """Local sentiment prediction"""
    if sent_model is None or sent_tokenizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet. Try again later.")

    try:
        inputs = sent_tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=128
        ).to(device)

        with torch.no_grad():
            outputs = sent_model(**inputs)
            logits = outputs.logits
            probs = F.softmax(logits, dim=-1).cpu().numpy()[0]

        prob_dict = {label_map[i]: float(probs[i] * 100) for i in range(len(probs))}
        predicted_label = max(prob_dict, key=prob_dict.get)
        return predicted_label, prob_dict
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return "neutral", {"negative": 0.0, "neutral": 100.0, "positive": 0.0}

# ----------------------
# Simple Comment Wrapper Class
# ----------------------
class SimpleCommentRow:
    """Simple wrapper to mimic Spark Row behavior"""
    def __init__(self, comment, sentiment, negative, neutral, positive):
        self.comment = comment
        self.sentiment = sentiment
        self.negative = negative
        self.neutral = neutral
        self.positive = positive

# ----------------------
# Spark-based Analysis with ACTUAL MODEL
# ----------------------
def analyze_with_spark_model(comments):
    """Spark analysis using the actual sentiment model"""
    if spark is None:
        raise Exception("Spark session not available")
    
    print(f"🔄 Processing {len(comments)} comments with Spark using REAL model...")
    
    try:
        from pyspark.sql import Row
        
        # Model loading function for Spark workers
        def load_model_on_worker():
            """Load model on each Spark worker"""
            import torch
            from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
            
            model_dir = os.path.dirname(os.path.abspath(__file__))
            models_base_path = os.path.join(model_dir, '..', 'models')
            sent_model_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_model"))
            sent_tokenizer_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_tokenizer"))
            
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            model = DistilBertForSequenceClassification.from_pretrained(sent_model_path)
            tokenizer = DistilBertTokenizerFast.from_pretrained(sent_tokenizer_path)
            model.to(device)
            model.eval()
            
            label_map = {0: "negative", 1: "neutral", 2: "positive"}
            return model, tokenizer, device, label_map
        
        # Sentiment analysis function for Spark workers
        def sentiment_analysis_with_model(comment):
            """Use the actual model for sentiment analysis on Spark workers"""
            try:
                # Load model on worker (this happens once per worker)
                if not hasattr(sentiment_analysis_with_model, 'model'):
                    (sentiment_analysis_with_model.model, 
                     sentiment_analysis_with_model.tokenizer, 
                     sentiment_analysis_with_model.device, 
                     sentiment_analysis_with_model.label_map) = load_model_on_worker()
                
                model = sentiment_analysis_with_model.model
                tokenizer = sentiment_analysis_with_model.tokenizer
                device = sentiment_analysis_with_model.device
                label_map = sentiment_analysis_with_model.label_map
                
                # Perform prediction with actual model
                inputs = tokenizer(
                    comment,
                    return_tensors="pt",
                    truncation=True,
                    padding=True,
                    max_length=128
                ).to(device)

                with torch.no_grad():
                    outputs = model(**inputs)
                    logits = outputs.logits
                    probs = F.softmax(logits, dim=-1).cpu().numpy()[0]

                prob_dict = {label_map[i]: float(probs[i] * 100) for i in range(len(probs))}
                predicted_label = max(prob_dict, key=prob_dict.get)
                
                return Row(
                    comment=comment,
                    sentiment=predicted_label,
                    negative=prob_dict["negative"],
                    neutral=prob_dict["neutral"],
                    positive=prob_dict["positive"]
                )
                
            except Exception as e:
                print(f"Worker model prediction error: {e}")
                return Row(
                    comment=comment,
                    sentiment="neutral",
                    negative=0.0,
                    neutral=100.0,
                    positive=0.0
                )
        
        # Convert to RDD and process with actual model
        comments_rdd = spark.sparkContext.parallelize(comments, numSlices=min(len(comments), 10))
        results_rdd = comments_rdd.map(sentiment_analysis_with_model)
        results = results_rdd.collect()
        
        return results
        
    except Exception as e:
        print(f"Spark model processing error: {e}")
        raise

# ----------------------
# Alternative: Pre-process with model, then use Spark for aggregation
# ----------------------
def analyze_with_hybrid_approach(comments):
    """Hybrid approach: use local model, Spark for aggregation"""
    if spark is None:
        raise Exception("Spark session not available")
    
    print(f"🔄 Using hybrid approach for {len(comments)} comments...")
    
    try:
        from pyspark.sql import Row
        
        # Pre-process comments locally with model
        processed_data = []
        for comment in comments:
            sentiment, probs = predict_sentiment_local(comment)
            processed_data.append((comment, sentiment, probs["negative"], probs["neutral"], probs["positive"]))
        
        # Use Spark for aggregation and analysis
        def create_row(data):
            comment, sentiment, neg, neu, pos = data
            return Row(
                comment=comment,
                sentiment=sentiment,
                negative=neg,
                neutral=neu,
                positive=pos
            )
        
        processed_rdd = spark.sparkContext.parallelize(processed_data)
        results_rdd = processed_rdd.map(create_row)
        results = results_rdd.collect()
        
        return results
        
    except Exception as e:
        print(f"Hybrid approach error: {e}")
        raise

# ----------------------
# Improved YouTube Comments Fetcher
# ----------------------
def fetch_top_video_comments(channel_id, max_videos=5, max_comments=10):
    """Fetch top videos and their comments with error handling"""
    comments = []
    
    try:
        # Get videos from the channel
        video_request = youtube.search().list(
            part="id,snippet",
            channelId=channel_id,
            maxResults=max_videos,
            order="date",
            type="video"
        )
        video_response = video_request.execute()
        
        if not video_response.get("items"):
            print(f"No videos found for channel: {channel_id}")
            return comments
        
        for item in video_response.get("items", []):
            video_id = item["id"]["videoId"]
            video_title = item["snippet"]["title"]
            print(f"📹 Fetching comments for video: {video_title}")
            
            try:
                comment_request = youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    maxResults=max_comments,
                    textFormat="plainText",
                    order="relevance"
                )
                comment_response = comment_request.execute()
                
                for c in comment_response.get("items", []):
                    comment_text = c["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                    comments.append(comment_text)
                
                # Add delay to avoid rate limiting
                time.sleep(0.1)
                
            except HttpError as e:
                print(f"⚠️ Error fetching comments for video {video_id}: {e}")
                continue
            except Exception as e:
                print(f"⚠️ Unexpected error for video {video_id}: {e}")
                continue
                
    except HttpError as e:
        print(f"❌ YouTube API error: {e}")
        raise HTTPException(status_code=500, detail=f"YouTube API error: {str(e)}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
    
    print(f"✅ Successfully fetched {len(comments)} comments")
    return comments

# ----------------------
# Plot Helper (base64)
# ----------------------
def plot_sentiment_distribution(avg_probs):
    """Generate sentiment distribution charts"""
    labels = list(avg_probs.keys())
    values = list(avg_probs.values())

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # Pie chart
    axes[0].pie(values, labels=labels, autopct='%1.1f%%',
                colors=['#ff6666', '#ffcc66', '#66b3ff'])
    axes[0].set_title("Average Sentiment Distribution (Pie Chart)")

    # Bar chart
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
# Main Analysis Endpoint
# ----------------------
@router.post("/analyze_sentiment")
def analyze_sentiment(req: SentimentRequest):
    if not req.channel_id:
        raise HTTPException(status_code=400, detail="No channel_id provided")

    try:
        # Fetch comments
        comments = fetch_top_video_comments(req.channel_id, max_videos=5, max_comments=100)
        
        if not comments:
            raise HTTPException(status_code=404, detail="No comments found for this channel")

        processing_engine = "Local Processing"
        results = []
        
        # Choose processing strategy based on comment count and Spark availability
        if spark is not None:
            if len(comments) > 10:
                try:
                    print("🚀 Attempting Spark processing with REAL model...")
                    results = analyze_with_spark_model(comments)
                    processing_engine = "Apache Spark (Real Model)"
                    print(f"✅ Successfully processed {len(results)} comments with Spark using real model")
                except Exception as e:
                    print(f"❌ Spark model processing failed, trying hybrid approach: {e}")
                    try:
                        results = analyze_with_hybrid_approach(comments)
                        processing_engine = "Hybrid (Local Model + Spark Aggregation)"
                        print(f"✅ Successfully processed with hybrid approach")
                    except Exception as e2:
                        print(f"❌ Hybrid approach failed, falling back to local: {e2}")
                        processing_engine = "Local Processing (All Spark failed)"
                        # Fall back to pure local processing
                        for comment in comments:
                            sentiment, probs = predict_sentiment_local(comment)
                            results.append(SimpleCommentRow(
                                comment=comment,
                                sentiment=sentiment,
                                negative=probs["negative"],
                                neutral=probs["neutral"],
                                positive=probs["positive"]
                            ))
            else:
                # Small dataset, use local processing
                processing_engine = "Local Processing (Small Dataset)"
                for comment in comments:
                    sentiment, probs = predict_sentiment_local(comment)
                    results.append(SimpleCommentRow(
                        comment=comment,
                        sentiment=sentiment,
                        negative=probs["negative"],
                        neutral=probs["neutral"],
                        positive=probs["positive"]
                    ))
        else:
            # Spark not available, use local processing
            processing_engine = "Local Processing (Spark Unavailable)"
            for comment in comments:
                sentiment, probs = predict_sentiment_local(comment)
                results.append(SimpleCommentRow(
                    comment=comment,
                    sentiment=sentiment,
                    negative=probs["negative"],
                    neutral=probs["neutral"],
                    positive=probs["positive"]
                ))

        # Calculate statistics
        total_comments = len(results)
        avg_probs = {"negative": 0.0, "neutral": 0.0, "positive": 0.0}
        sentiment_counts = {"negative": 0, "neutral": 0, "positive": 0}
        
        for row in results:
            avg_probs["negative"] += row.negative
            avg_probs["neutral"] += row.neutral
            avg_probs["positive"] += row.positive
            sentiment_counts[row.sentiment] += 1
        
        # Calculate averages
        avg_probs = {k: round(v/total_comments, 2) for k, v in avg_probs.items()}
        
        # Generate visualization
        img_base64 = plot_sentiment_distribution(avg_probs)
        
        # Sample analyzed comments for response
        sample_comments = [
            {
                "text": row.comment[:100] + "..." if len(row.comment) > 100 else row.comment,
                "sentiment": row.sentiment,
                "confidence": round(max(row.negative, row.neutral, row.positive), 2),
                "probabilities": {
                    "negative": round(row.negative, 2),
                    "neutral": round(row.neutral, 2),
                    "positive": round(row.positive, 2)
                }
            }
            for row in results[:5]  # First 5 comments as sample
        ]

        return {
            "total_comments": total_comments,
            "average_probabilities": avg_probs,
            "sentiment_counts": sentiment_counts,
            "sentiment_distribution_chart": img_base64,
            "sample_analyzed_comments": sample_comments,
            "processing_engine": processing_engine,
            "status": "success"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

# ----------------------
# Health Check Endpoint
# ----------------------
@router.get("/health")
def health_check():
    """Check the health of the sentiment analysis service"""
    status = {
        "spark_available": spark is not None,
        "model_loaded": sent_model is not None and sent_tokenizer is not None,
        "device": str(device),
        "python_executable": sys.executable
    }
    return status

@router.on_event("shutdown")
def shutdown_spark():
    """Cleanup Spark session on shutdown"""
    if spark is not None:
        spark.stop()
        print("✅ Spark session stopped")