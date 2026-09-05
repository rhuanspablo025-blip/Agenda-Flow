from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, dashboard, internal, public
from app.config import get_settings

settings = get_settings()

app = FastAPI(title="AgendaFlow API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(public.router)
app.include_router(internal.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}