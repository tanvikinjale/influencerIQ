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


# ----------------------
# Initialize Router
# ----------------------
router = APIRouter()

# ----------------------
# Global variables (lazy-loaded later)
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
    global sent_model, sent_tokenizer  # <--- add this

    model_dir = os.path.dirname(os.path.abspath(__file__))
    models_base_path = os.path.join(model_dir, '..', 'models')
    sent_model_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_model"))
    sent_tokenizer_path = os.path.normpath(os.path.join(models_base_path, "sarcasm_aware_sentiment_tokenizer"))

    try:
        sent_model = DistilBertForSequenceClassification.from_pretrained(sent_model_path)
        sent_tokenizer = DistilBertTokenizerFast.from_pretrained(sent_tokenizer_path)
        sent_model.to(device)
        sent_model.eval()
        print("✅ Sentiment model and tokenizer loaded successfully.")
    except Exception as e:
        print(f"❌ Error loading model or tokenizer: {str(e)}")


# ----------------------
# Request Model
# ----------------------
class SentimentRequest(BaseModel):
    channel_id: str

# ----------------------
# Prediction Function
# ----------------------
def predict_sentiment_probs(text: str):
    if sent_model is None or sent_tokenizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet. Try again later.")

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


def fetch_top_video_comments(channel_id, max_videos=10, max_comments=100):
    """Fetch top videos and their comments"""
    video_request = youtube.search().list(
        part="id",
        channelId=channel_id,
        maxResults=max_videos,
        order="date",
        type="video"
    )
    video_response = video_request.execute()
    comments = []
    for item in video_response.get("items", []):
        video_id = item["id"]["videoId"]
        comment_request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=max_comments,
            textFormat="plainText"
        )
        comment_response = comment_request.execute()
        for c in comment_response.get("items", []):
            comment_text = c["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
            comments.append(comment_text)
    return comments

# ---------------------- API Endpoint ----------------------

@router.post("/analyze_sentiment")
def analyze_sentiment(req: SentimentRequest):
    if not req.channel_id:
        raise HTTPException(status_code=400, detail="No channel_id provided")

    # Fetch top 5 videos comments
    comments = fetch_top_video_comments(req.channel_id, max_videos=5, max_comments=10)
    if not comments:
        raise HTTPException(status_code=404, detail="No comments found for this channel")

    overall_probs = defaultdict(float)
    for comment in comments:
        _, prob_dict = predict_sentiment_probs(comment)
        for k, v in prob_dict.items():
            overall_probs[k] += v

    num_comments = len(comments)
    avg_probs = {k: round(v/num_comments, 2) for k,v in overall_probs.items()}
    img_base64 = plot_sentiment_distribution(avg_probs)

    return {
        "total_comments": num_comments,
        "average_probabilities": avg_probs,
        "sentiment_distribution_chart": img_base64
    }