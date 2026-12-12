from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.component_eval import ComponentDefinition, ComponentVersion
from app.models.user import User
from app.schemas.project import ComponentCreateRequest

router = APIRouter(prefix="/components", tags=["components"])


def _default_react_template(name: str, component_type: str) -> str:
    safe_name = "".join(ch for ch in name.title() if ch.isalnum()) or "PersonaComponent"
    return (
        f"import React from 'react';\n\n"
        f"export interface {safe_name}Props {{\n"
        f"  variant?: 'default' | 'compact';\n"
        f"  children?: React.ReactNode;\n"
        f"}}\n\n"
        f"export function {safe_name}({{ variant = 'default', children }}: {safe_name}Props) {{\n"
        f"  return (\n"
        f"    <div\n"
        f"      data-component=\"{component_type}\"\n"
        f"      data-variant={{variant}}\n"
        f"      style={{{{ borderRadius: 'var(--pui-radius-md)', border: '1px solid var(--pui-border)' }}}}\n"
        f"    >\n"
        f"      {{children}}\n"
        f"    </div>\n"
        f"  );\n"
        f"}}\n"
    )


@router.get("")
def list_components(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comps = db.query(ComponentDefinition).filter(ComponentDefinition.user_id == current_user.id).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "component_type": c.component_type,
            "description": c.description,
            "variants": c.variants,
            "version": c.version,
            "interaction_contract": c.interaction_contract,
            "accessibility_contract": c.accessibility_contract,
        }
        for c in comps
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_component(
    payload: ComponentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comp = ComponentDefinition(
        user_id=current_user.id,
        name=payload.name,
        component_type=payload.component_type,
        description=payload.description,
        variants=payload.variants,
        props_schema=payload.props_schema,
        interaction_contract=payload.interaction_contract or {"keyboard": "Tab/Enter/Escape"},
        token_bindings=payload.token_bindings or {"surface": "var(--pui-surface)", "radius": "var(--pui-radius-md)"},
        accessibility_contract=payload.accessibility_contract or {"role": "region", "focus_visible": True},
    )
    db.add(comp)
    db.flush()

    code = payload.code_artifact or _default_react_template(payload.name, payload.component_type)
    ver = ComponentVersion(
        component_id=comp.id,
        version_number=1,
        framework=payload.framework,
        code_artifact=code,
        snapshot={"variants": comp.variants, "token_bindings": comp.token_bindings},
    )
    db.add(ver)
    db.commit()
    db.refresh(comp)

    return {
        "id": comp.id,
        "name": comp.name,
        "component_type": comp.component_type,
        "version": comp.version,
        "code_artifact": code,
    }


@router.get("/{component_id}")
def get_component(component_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comp = (
        db.query(ComponentDefinition)
        .filter(ComponentDefinition.id == component_id, ComponentDefinition.user_id == current_user.id)
        .first()
    )
    if not comp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Component not found.")
    latest_ver = comp.versions[-1] if comp.versions else None
    return {
        "id": comp.id,
        "name": comp.name,
        "component_type": comp.component_type,
        "description": comp.description,
        "variants": comp.variants,
        "interaction_contract": comp.interaction_contract,
        "accessibility_contract": comp.accessibility_contract,
        "token_bindings": comp.token_bindings,
        "code_artifact": latest_ver.code_artifact if latest_ver else "",
    }
