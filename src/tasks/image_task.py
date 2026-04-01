import uuid
import asyncio
from io import BytesIO
from celery import Celery
from minio import Minio
from PIL import Image

from src.core.celery_app import celery_app
from src.config import settings
from src.db.session import async_session_maker


@celery_app.task(bind=True)
def process_image_task(self, review_id: str, image_data: bytes) -> str:
    """Process and upload review image asynchronously"""
    async def process_image():
        async with async_session_maker() as db:
            try:
                # Initialize MinIO client
                client = Minio(
                    settings.MINIO_ENDPOINT,
                    access_key=settings.MINIO_ACCESS_KEY,
                    secret_key=settings.MINIO_SECRET_KEY,
                    secure=settings.MINIO_SECURE,
                )
                
                # Ensure bucket exists
                if not client.bucket_exists(settings.MINIO_BUCKET_NAME):
                    client.make_bucket(settings.MINIO_BUCKET_NAME)
                
                # Process image (resize, optimize)
                image = Image.open(BytesIO(image_data))
                
                # Resize if too large (max 800x800)
                max_size = (800, 800)
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary
                if image.mode in ("RGBA", "P"):
                    image = image.convert("RGB")
                
                # Save processed image to bytes
                img_buffer = BytesIO()
                image_format = "JPEG" if image.mode == "RGB" else "PNG"
                image.save(img_buffer, format=image_format, quality=85, optimize=True)
                img_buffer.seek(0)
                
                # Generate unique filename
                filename = f"reviews/{review_id}/{uuid.uuid4()}.{image_format.lower()}"
                
                # Upload to MinIO
                client.put_object(
                    settings.MINIO_BUCKET_NAME,
                    filename,
                    img_buffer,
                    length=img_buffer.getbuffer().nbytes,
                    content_type=f"image/{image_format.lower()}",
                )
                
                # Generate URL
                image_url = f"http://{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET_NAME}/{filename}"
                
                # Update review with image URL
                await db.execute(
                    "UPDATE reviews SET image_url = :image_url WHERE id = :review_id",
                    {"image_url": image_url, "review_id": review_id}
                )
                await db.commit()
                
                return f"Image processed and uploaded for review {review_id}: {image_url}"
                
            except Exception as e:
                await db.rollback()
                return f"Error processing image for review {review_id}: {str(e)}"
    
    return asyncio.run(process_image())
