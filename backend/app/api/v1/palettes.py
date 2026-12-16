from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.deps import get_current_user
from app.engines.palette_intelligence import (
    CURATED_PALETTES,
    recommend_palettes_for_context,
    remix_palette_to_ui_system,
)
from app.models.user import User

router = APIRouter(prefix="/palettes", tags=["palettes"])


class PaletteRecommendRequest(BaseModel):
    project_category: str = "saas"
    description: str = ""
    preferred_polarity: str = "auto"  # auto | light | dark


class PaletteRemixRequest(BaseModel):
    raw_colors: list[str] = Field(min_length=2, max_length=6)
    target_polarity: str = "auto"
    project_category: str = "saas"


@router.get("")
def list_curated_palettes(_current_user: User = Depends(get_current_user)):
    return [
        {
            **pal,
            "remixed": remix_palette_to_ui_system(pal["raw_colors"], "auto", pal["best_for"][0]),
        }
        for pal in CURATED_PALETTES
    ]


@router.post("/recommend")
def recommend_palettes(
    payload: PaletteRecommendRequest,
    _current_user: User = Depends(get_current_user),
):
    return {
        "recommendations": recommend_palettes_for_context(
            project_category=payload.project_category,
            description=payload.description,
            preferred_polarity=payload.preferred_polarity,
        )
    }


@router.post("/remix")
def remix_custom_palette(
    payload: PaletteRemixRequest,
    _current_user: User = Depends(get_current_user),
):
    return remix_palette_to_ui_system(
        raw_colors=payload.raw_colors,
        target_polarity=payload.target_polarity,
        project_category=payload.project_category,
    )
