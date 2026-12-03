import hashlib
import time

from deckbyte_learn_api.config import settings

EMBED_BASE_URL = "https://iframe.mediadelivery.net/embed"


def build_embed_url(video_id: str) -> str:
    expires = int(time.time()) + settings.bunny_token_ttl_seconds
    raw = f"{settings.bunny_token_key}{video_id}{expires}"
    token = hashlib.sha256(raw.encode()).hexdigest()

    return (
        f"{EMBED_BASE_URL}/{settings.bunny_library_id}/{video_id}"
        f"?token={token}&expires={expires}"
    )
