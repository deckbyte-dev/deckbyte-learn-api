from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from deckbyte_learn_api.auth.schemas import GoogleUser
from deckbyte_learn_api.config import settings


def verify_google_token(token: str) -> GoogleUser:
    info = id_token.verify_oauth2_token(
        token, google_requests.Request(), settings.google_client_id
    )

    return GoogleUser.model_validate(info)
