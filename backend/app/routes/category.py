from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from googleapiclient.discovery import build
import joblib
import matplotlib.pyplot as plt
import pandas as pd
import io
import os
import base64
from dotenv import load_dotenv
load_dotenv()

script_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(script_dir, '..', 'models', 'youtube_category_model.pkl')
model_path = os.path.normpath(model_path)


# file_path = 'C:\\Users\\tanvi kinjale\\OneDrive\\Desktop\\projects\\influencer projects\\contentClassifier\\youtube_category_model.pkl'
model = joblib.load(model_path)

# YOUTUBE_API_KEY = "AIzaSyAGzED9S1a-M8lqUEaqqlIedyDWorAjT8g"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)

router = APIRouter()

class ChannelRequest(BaseModel):
    channel_id: str

def fetch_top_videos(channel_id, max_results=50):
    request = youtube.search().list(
        part="snippet",
        channelId=channel_id,
        maxResults=max_results,
        order="date",
        type="video"
    )
    response = request.execute()
    videos = []
    for item in response['items']:
        title = item['snippet']['title']
        desc = item['snippet']['description']
        videos.append({"title": title, "description": desc})
    return pd.DataFrame(videos)

def predict_categories(df):
    df['text'] = df['title'] + " " + df['description']
    df['category'] = model.predict(df['text'])
    return df

def plot_category_distribution(df):
    counts = df['category'].value_counts(normalize=True) * 100
    fig, ax = plt.subplots()
    counts.plot(kind='bar', ax=ax)
    ax.set_ylabel("Percentage")
    ax.set_xlabel("Category")
    ax.set_title("Category Distribution (Top 50 Videos)")
    
    # Save figure to base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode()
    plt.close(fig)
    return img_base64

@router.post("/analyze_category")
def analyze_category(req: ChannelRequest):      
    df = fetch_top_videos(req.channel_id)
    df = predict_categories(df)
    img_base64 = plot_category_distribution(df)
    return {
        "videos": df.to_dict(orient="records"),
        "category_distribution_chart": img_base64
    }
