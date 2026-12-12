import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.engines.profile_manager import ensure_default_profile, resolve_effective_preferences
from app.engines.project_context import generate_project_brief
from app.models.component_eval import ComponentDefinition
from app.models.project import DesignSpecification, Project, ProjectProfile
from app.models.user import User
from app.schemas.project import ProjectCreateRequest, ProjectOverrideRequest, ProjectResponse

router = APIRouter(prefix="/projects", tags=["projects"])


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "project"


@router.get("", response_model=list[ProjectResponse])
def list_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.created_at.desc()).all()


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base_profile_id = payload.base_profile_id or ensure_default_profile(db, current_user.id).id
    slug = payload.slug or _slugify(payload.name)

    project = Project(
        user_id=current_user.id,
        name=payload.name,
        slug=slug,
        description=payload.description,
        category=payload.category,
        target_users=payload.target_users,
        primary_use_cases=payload.primary_use_cases,
        functional_requirements=payload.functional_requirements,
        tech_stack=payload.tech_stack,
        device_targets=payload.device_targets,
        accessibility_level=payload.accessibility_level,
        data_density_requirement=payload.data_density_requirement,
    )
    db.add(project)
    db.flush()

    proj_prof = ProjectProfile(project_id=project.id, base_profile_id=base_profile_id)
    db.add(proj_prof)
    db.flush()

    resolved = resolve_effective_preferences(db, current_user.id, payload.category, proj_prof)
    project.context_brief = generate_project_brief(
        name=project.name,
        category=project.category,
        description=project.description,
        target_users=project.target_users,
        functional_requirements=project.functional_requirements,
        data_density_requirement=project.data_density_requirement,
        accessibility_level=project.accessibility_level,
        resolved_preferences=resolved,
    )
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


@router.put("/{project_id}/overrides")
def set_project_overrides(
    project_id: str,
    payload: ProjectOverrideRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Set project-specific or component-specific overrides without modifying the user's global profile."""
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    pp = project.project_profile
    if not pp:
        pp = ProjectProfile(project_id=project.id, base_profile_id=ensure_default_profile(db, current_user.id).id)
        db.add(pp)

    merged_proj = dict(pp.project_overrides or {})
    merged_proj.update(payload.project_overrides)
    pp.project_overrides = merged_proj

    merged_comp = dict(pp.component_overrides or {})
    merged_comp.update(payload.component_overrides)
    pp.component_overrides = merged_comp

    db.commit()
    db.refresh(pp)
    return {
        "project_id": project.id,
        "project_overrides": pp.project_overrides,
        "component_overrides": pp.component_overrides,
        "global_profile_modified": False,
    }


@router.get("/{project_id}/design")
def get_project_design(project_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    spec = (
        db.query(DesignSpecification)
        .filter(DesignSpecification.project_id == project.id)
        .order_by(DesignSpecification.version.desc())
        .first()
    )
    if not spec:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No design specification generated yet for this project. Call POST /api/v1/designs/generate.",
        )
    return {
        "specification_id": spec.id,
        "project_id": project.id,
        "version": spec.version,
        "framework": spec.framework,
        "contract": spec.contract_json,
        "ux_spec": spec.ux_spec_json,
        "provenance": spec.provenance,
    }


@router.get("/{project_id}/tokens")
def get_project_tokens(project_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    spec = (
        db.query(DesignSpecification)
        .filter(DesignSpecification.project_id == project.id)
        .order_by(DesignSpecification.version.desc())
        .first()
    )
    if not spec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No design tokens generated yet.")
    return {
        "project_id": project.id,
        "version": spec.version,
        "tokens": spec.tokens_json,
        "css_variables": spec.css_variables,
        "tailwind_config": spec.tailwind_config,
    }


@router.get("/{project_id}/components")
def get_project_components(project_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    comps = db.query(ComponentDefinition).filter(ComponentDefinition.user_id == current_user.id).all()
    overrides = project.project_profile.component_overrides if project.project_profile else {}
    return {
        "project_id": project.id,
        "component_overrides": overrides,
        "components": [
            {
                "id": c.id,
                "name": c.name,
                "component_type": c.component_type,
                "variants": c.variants,
                "interaction_contract": c.interaction_contract,
                "accessibility_contract": c.accessibility_contract,
            }
            for c in comps
        ],
    }
