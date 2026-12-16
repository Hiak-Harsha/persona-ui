from fastapi import APIRouter, Depends, HTTPException, status
import httpx
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.ssrf import SSRFError, validate_safe_url
from app.engines.decision_engine import generate_design_candidates
from app.engines.profile_manager import resolve_effective_preferences
from app.engines.project_context import generate_project_brief
from app.engines.quality_engine import audit_html_document, audit_with_playwright, evaluate_design_contract
from app.engines.remix_engine import execute_remix
from app.engines.semantic_search import semantic_rank_references
from app.engines.starter_catalog import seed_starter_references
from app.engines.ui_generation import generate_design_artifacts
from app.engines.ux_intelligence import build_ux_specification
from app.models.component_eval import Evaluation
from app.models.project import DesignSpecification, DesignVersion, Project, RemixOperation
from app.models.reference import DesignDNA, DesignReference
from app.models.user import User
from app.schemas.project import DesignDirectionsRequest, DesignEvaluateRequest, DesignGenerateRequest, DesignRemixRequest

router = APIRouter(prefix="/designs", tags=["designs"])


def _resolve_project_references(
    db: Session,
    user_id: str,
    project: Project,
    reference_ids: list[str],
) -> tuple[list[DesignReference], dict | None]:
    """Load explicit references, or auto-retrieve the top 3 matching UI inspirations for the project."""
    if reference_ids:
        refs = (
            db.query(DesignReference)
            .filter(DesignReference.user_id == user_id, DesignReference.id.in_(reference_ids))
            .all()
        )
    else:
        all_refs = db.query(DesignReference).filter(DesignReference.user_id == user_id).all()
        if not all_refs:
            seed_starter_references(db, user_id)
            all_refs = db.query(DesignReference).filter(DesignReference.user_id == user_id).all()
        query = f"{project.category} {project.description} {project.name}".strip()
        ranked = semantic_rank_references(query, all_refs) if query else []
        refs = ranked[:3] if ranked else [r for r in all_refs if r.category == project.category][:3] or all_refs[:3]

    dna_map = {r.id: r.dna for r in refs if r.dna is not None}
    composed_dna = execute_remix(dna_map, {}, "")["composed_dna"] if dna_map else None
    return refs, composed_dna


@router.post("/directions")
def generate_design_directions(
    payload: DesignDirectionsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate 3 distinct, ranked design directions with trade-offs, conflicts, and concrete recommendations."""
    project = db.query(Project).filter(Project.id == payload.project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    resolved = resolve_effective_preferences(db, current_user.id, project.category, project.project_profile)
    brief = generate_project_brief(
        name=project.name,
        category=project.category,
        description=project.description,
        target_users=project.target_users,
        functional_requirements=project.functional_requirements,
        data_density_requirement=project.data_density_requirement,
        accessibility_level=project.accessibility_level,
        resolved_preferences=resolved,
    )
    project.context_brief = brief
    db.commit()

    refs, composed_dna = _resolve_project_references(db, current_user.id, project, payload.reference_ids)
    ref_summaries = [{"id": r.id, "title": r.title, "category": r.category} for r in refs]
    return generate_design_candidates(
        project_name=project.name,
        project_category=project.category,
        framework=payload.framework,
        resolved_preferences=resolved,
        context_brief=brief,
        references=ref_summaries,
        composed_dna=composed_dna,
    )


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def generate_design(
    payload: DesignGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == payload.project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    resolved = resolve_effective_preferences(db, current_user.id, project.category, project.project_profile)
    brief = generate_project_brief(
        name=project.name,
        category=project.category,
        description=project.description,
        target_users=project.target_users,
        functional_requirements=project.functional_requirements,
        data_density_requirement=project.data_density_requirement,
        accessibility_level=project.accessibility_level,
        resolved_preferences=resolved,
    )
    project.context_brief = brief

    refs, composed_dna = _resolve_project_references(db, current_user.id, project, payload.reference_ids)
    ref_summaries = [{"id": r.id, "title": r.title, "category": r.category} for r in refs]
    ref_provenance = [r.id for r in refs if r.dna is not None]

    directions = generate_design_candidates(
        project_name=project.name,
        project_category=project.category,
        framework=payload.framework,
        resolved_preferences=resolved,
        context_brief=brief,
        references=ref_summaries,
        composed_dna=composed_dna,
    )
    selected_candidate = directions["recommended_direction"]
    if payload.selected_candidate_id:
        for cand in directions["candidates"]:
            if cand["id"] == payload.selected_candidate_id:
                selected_candidate = cand
                break

    ux_spec = build_ux_specification(project.category, resolved, brief)
    artifacts = generate_design_artifacts(
        project_name=project.name,
        project_category=project.category,
        framework=payload.framework,
        resolved_preferences=resolved,
        context_brief=brief,
        ux_spec=ux_spec,
        composed_dna=composed_dna,
        selected_candidate=selected_candidate,
    )
    contract_with_decisions = {
        **artifacts["contract_json"],
        "selected_direction": {
            "id": selected_candidate["id"],
            "name": selected_candidate["name"],
            "overall_score": selected_candidate["overall_score"],
            "confidence": selected_candidate["confidence"],
            "trade_offs": selected_candidate["trade_offs"],
        },
        "recommendations": selected_candidate["recommendations"],
        "conflicts_detected": selected_candidate["conflicts"],
    }

    latest = (
        db.query(DesignSpecification)
        .filter(DesignSpecification.project_id == project.id)
        .order_by(DesignSpecification.version.desc())
        .first()
    )
    next_version = (latest.version + 1) if latest else 1

    spec = DesignSpecification(
        project_id=project.id,
        version=next_version,
        framework=payload.framework,
        contract_json=contract_with_decisions,
        tokens_json=artifacts["tokens_json"],
        css_variables=artifacts["css_variables"],
        tailwind_config=artifacts["tailwind_config"],
        ux_spec_json=ux_spec,
        provenance={"reference_ids": ref_provenance, "hierarchy": resolved["hierarchy"], "selected_direction_id": selected_candidate["id"]},
    )
    db.add(spec)
    db.flush()

    db.add(
        DesignVersion(
            specification_id=spec.id,
            version_number=next_version,
            snapshot=contract_with_decisions,
            change_note=payload.change_note,
        )
    )
    db.commit()
    db.refresh(spec)

    return {
        "specification_id": spec.id,
        "project_id": project.id,
        "version": spec.version,
        "framework": spec.framework,
        "contract": spec.contract_json,
        "tokens": spec.tokens_json,
        "css_variables": spec.css_variables,
        "tailwind_config": spec.tailwind_config,
        "ux_spec": spec.ux_spec_json,
        "framework_artifacts": artifacts.get("framework_artifacts", {}),
        "directions": directions,
    }


@router.post("/remix", status_code=status.HTTP_201_CREATED)
def remix_references(
    payload: DesignRemixRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.project_id:
        proj = db.query(Project).filter(Project.id == payload.project_id, Project.user_id == current_user.id).first()
        if not proj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    refs = (
        db.query(DesignReference)
        .filter(DesignReference.user_id == current_user.id, DesignReference.id.in_(payload.reference_ids))
        .all()
    )
    dna_map: dict[str, DesignDNA] = {r.id: r.dna for r in refs if r.dna is not None}
    if not dna_map:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No analyzed Design DNA found for the provided reference IDs.",
        )

    result = execute_remix(dna_map, payload.property_map, payload.instruction)

    op = RemixOperation(
        user_id=current_user.id,
        project_id=payload.project_id,
        source_reference_ids=payload.reference_ids,
        instruction=payload.instruction,
        operations_applied=payload.property_map,
        conflicts_detected=result["conflicts_detected"],
        resulting_spec=result["composed_dna"],
    )
    db.add(op)
    db.commit()
    db.refresh(op)

    return {
        "remix_id": op.id,
        "composed_dna": result["composed_dna"],
        "conflicts_detected": result["conflicts_detected"],
        "provenance": result["provenance"],
    }


@router.post("/evaluate")
def evaluate_design(
    payload: DesignEvaluateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    contract = payload.contract_override
    spec_id = payload.specification_id
    proj_id = payload.project_id

    if contract is None:
        if spec_id:
            spec = (
                db.query(DesignSpecification)
                .join(Project, DesignSpecification.project_id == Project.id)
                .filter(DesignSpecification.id == spec_id, Project.user_id == current_user.id)
                .first()
            )
        elif proj_id:
            spec = (
                db.query(DesignSpecification)
                .join(Project, DesignSpecification.project_id == Project.id)
                .filter(Project.id == proj_id, Project.user_id == current_user.id)
                .order_by(DesignSpecification.version.desc())
                .first()
            )
        else:
            spec = None

        if not spec:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Design specification not found.")
        contract = spec.contract_json
        spec_id = spec.id
        proj_id = spec.project_id

    report = evaluate_design_contract(contract)
    ev = Evaluation(
        user_id=current_user.id,
        project_id=proj_id,
        specification_id=spec_id,
        overall_score=report["overall_score"],
        dimension_scores=report["dimension_scores"],
        anti_patterns_detected=report["anti_patterns_detected"],
        evidence=report["evidence"],
        recommendations=report["recommendations"],
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)

    return {"evaluation_id": ev.id, **report}


class AuditUrlRequest(BaseModel):
    url: str | None = None
    html_snapshot: str | None = None
    use_browser: bool = False


@router.post("/audit-url")
def audit_live_url(
    payload: AuditUrlRequest,
    _current_user: User = Depends(get_current_user),
):
    """Audit a public URL (with SSRF protection) or an HTML snapshot for WCAG landmarks and AI-slop."""
    if payload.html_snapshot:
        return audit_html_document(payload.html_snapshot, payload.url or "html_snapshot")
    if not payload.url:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide either url or html_snapshot.")
    try:
        safe_url = validate_safe_url(payload.url)
        if payload.use_browser:
            pw_result = audit_with_playwright(safe_url)
            if pw_result is not None:
                return pw_result
        with httpx.Client(timeout=10.0, follow_redirects=False) as client:
            resp = client.get(safe_url, headers={"User-Agent": "PersonaUI-Auditor/1.0"})
            resp.raise_for_status()
            return audit_html_document(resp.text, safe_url)
    except SSRFError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to fetch URL: {exc}") from exc
