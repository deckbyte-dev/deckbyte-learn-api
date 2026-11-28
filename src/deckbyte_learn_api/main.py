from fastapi import FastAPI

from deckbyte_learn_api.config import settings
from deckbyte_learn_api.health import router as health_router

app = FastAPI(title="Deckbyte Learn API", debug=settings.debug)

app.include_router(health_router)
