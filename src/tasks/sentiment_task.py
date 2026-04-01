import asyncio
from sqlalchemy import text
from celery import Celery

from src.core.celery_app import celery_app
from src.db.session import async_session_maker


# Simple sentiment analysis (for MVP)
# In production, you would use a proper ML model
def analyze_sentiment_simple(text: str) -> str:
    """Very basic sentiment analysis for MVP"""
    positive_words = ["хороший", "отличный", "прекрасный", "замечательный", "великолепный", "супер", "класс", "люблю", "нравится"]
    negative_words = ["плохой", "ужасный", "отвратительный", "терrible", "ненавижу", "разочарован", "плохо"]
    
    text_lower = text.lower()
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"


@celery_app.task(bind=True)
def analyze_sentiment_task(self, review_id: str) -> str:
    """Analyze sentiment of a review asynchronously"""
    async def run_analysis():
        async with async_session_maker() as db:
            try:
                # Get the review
                result = await db.execute(
                    text("SELECT id, text FROM reviews WHERE id = :review_id"),
                    {"review_id": review_id}
                )
                review = result.fetchone()
                
                if not review:
                    return f"Review {review_id} not found"
                
                # Analyze sentiment
                sentiment = analyze_sentiment_simple(review.text)
                
                # Update the review
                await db.execute(
                    text("UPDATE reviews SET sentiment = :sentiment WHERE id = :review_id"),
                    {"sentiment": sentiment, "review_id": review_id}
                )
                await db.commit()
                
                return f"Sentiment analysis completed for review {review_id}: {sentiment}"
                
            except Exception as e:
                await db.rollback()
                return f"Error analyzing sentiment for review {review_id}: {str(e)}"
    
    return asyncio.run(run_analysis())
