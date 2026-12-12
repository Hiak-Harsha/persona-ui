from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.ai_provider import get_ai_client
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.component_eval import Evaluation
from app.models.preference import DesignProfile
from app.models.project import Project
from app.models.reference import DesignReference
from app.models.user import User

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health")
def health():
    ai = get_ai_client()
    return {
        "status": "ok",
        "service": "persona-ui-api",
        "ollama_available": ai.is_ollama_available(),
    }


@router.get("/overview")
def overview_metrics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {
        "profiles_count": db.query(DesignProfile).filter(DesignProfile.user_id == current_user.id).count(),
        "references_count": db.query(DesignReference).filter(DesignReference.user_id == current_user.id).count(),
        "projects_count": db.query(Project).filter(Project.user_id == current_user.id).count(),
        "evaluations_count": db.query(Evaluation).filter(Evaluation.user_id == current_user.id).count(),
    }
