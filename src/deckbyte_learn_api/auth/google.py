from collections.abc import Mapping
from typing import Any

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from deckbyte_learn_api.config import settings


def verify_google_token(token: str) -> Mapping[str, Any]:
    return id_token.verify_oauth2_token(
        token, google_requests.Request(), settings.google_client_id
    )
