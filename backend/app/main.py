from fastapi import FastAPI
from app.routes import doctors  # even if empty, must exist


def create_app() -> FastAPI:
    app = FastAPI(title="Teblink API MVP")
    app.include_router(doctors.router, prefix="/api", tags=["Doctors"])
    return app

app = create_app()
