import asyncio
import io
import uuid

import boto3
from botocore.config import Config
from PIL import Image, ImageOps, UnidentifiedImageError

from deckbyte_learn_api.config import settings


class ImageError(Exception):
    pass


def _s3():
    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint,
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        region_name="auto",
        config=Config(signature_version="s3v4"),
    )


def process_image(data: bytes, max_size: int = 1280) -> bytes:
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img)
        img.load()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise ImageError("Upload a valid image file.") from exc

    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    img.thumbnail((max_size, max_size))

    buffer = io.BytesIO()
    img.save(buffer, format="WEBP", quality=80)
    return buffer.getvalue()


def _put_sync(key: str, data: bytes) -> None:
    _s3().put_object(
        Bucket=settings.r2_bucket_name,
        Key=key,
        Body=data,
        ContentType="image/webp",
        CacheControl="public, max-age=31536000, immutable",
    )


def _delete_sync(key: str) -> None:
    _s3().delete_object(Bucket=settings.r2_bucket_name, Key=key)


async def save_image(data: bytes, folder: str, max_size: int = 1280) -> str:
    max_bytes = settings.max_image_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise ImageError(f"Image too large. Max {settings.max_image_upload_mb} MB.")

    processed = await asyncio.to_thread(process_image, data, max_size)
    key = f"{folder}/{uuid.uuid4().hex}.webp"
    await asyncio.to_thread(_put_sync, key, processed)
    return key


async def delete_image(key: str | None) -> None:
    if key:
        await asyncio.to_thread(_delete_sync, key)


def media_url(key: str | None) -> str | None:
    if not key:
        return None
    return f"https://{settings.media_domain}/{key}"
