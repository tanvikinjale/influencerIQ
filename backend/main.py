import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from fastapi import FastAPI
from app.routes.influencers import router as influencers_router
from app.routes.category import router as category_router
from app.routes.sentiment import router as comments_router
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Update this to match your frontend URL
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

app.include_router(influencers_router, prefix="/influencers")
app.include_router(category_router, prefix="/category")
app.include_router(comments_router, prefix="/comments")

@app.get("/")
def root():
    return {
        "message": "YouTube Analyzer API with Spark",
        "version": "2.0.0",
        "features": [
            "Distributed sentiment analysis using Apache Spark",
            "Parallel YouTube data fetching",
            "Batch processing support"
        ],
        "endpoints": {
            "analyze_single": "/comments/analyze_sentiment",
            "analyze_batch": "/comments/analyze_sentiment_batch",
            "health": "/health"
        }
    }

# @app.get("/health")
# def health_check():
#     """Health check endpoint"""
#     from app.routes.sentiment import get_spark_session
    
#     spark_status = "healthy"
    
#     try:
#         spark = get_spark_session()
#         if spark is None:
#             spark_status = "unavailable"
#         else:
#             # Test Spark with a simple operation
#             spark.sparkContext.parallelize([1, 2, 3]).count()
#     except Exception as e:
#         spark_status = f"error: {str(e)}"
    
#     return {
#         "status": "healthy",
#         "services": {
#             "spark": spark_status,
#             "model": "loaded"
#         }
#     }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )