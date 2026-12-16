from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import auth, components, designs, integrations, palettes, preferences, profiles, projects, references, system
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.rate_limit import rate_limit_dependency
import app.models  # noqa: F401  Ensure all models are registered before create_all


@asynccontextmanager
async def lifespan(_app: FastAPI):
    cfg = get_settings()
    if cfg.APP_ENV == "production":
        if "dev-secret" in cfg.SECRET_KEY or len(cfg.SECRET_KEY) < 32:
            raise RuntimeError("Insecure SECRET_KEY configured for production.")
    else:
        Base.metadata.create_all(bind=engine)
    yield


settings = get_settings()

app = FastAPI(
    title="PERSONA UI API",
    version="1.0.0",
    description="Personal Design Intelligence, Preference Learning & Universal UI/UX Generation Infrastructure",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_deps = [Depends(rate_limit_dependency)]

app.include_router(system.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(auth.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(profiles.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(preferences.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(references.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(projects.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(designs.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(components.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(integrations.router, prefix="/api/v1", dependencies=api_deps)
app.include_router(palettes.router, prefix="/api/v1", dependencies=api_deps)


@app.get("/")
def root():
    return {"name": "PERSONA UI", "docs": "/docs", "health": "/api/v1/system/health"}
