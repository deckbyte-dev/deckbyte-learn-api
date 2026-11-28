from fastapi import FastAPI

from deckbyte_learn_api.health import router as health_router
from deckbyte_learn_api.config import setting

app = FastAPI(title="Deckbyte Learn API", debug=setting.debug)

app.include_router(health_router)
