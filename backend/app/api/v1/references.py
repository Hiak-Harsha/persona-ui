import io
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from PIL import Image
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.ssrf import SSRFError
from app.core.storage import get_storage
from app.engines.design_dna import build_design_dna
from app.engines.reference_intelligence import (
    analyze_image_bytes,
    analyze_public_url,
    analyze_text_description,
)
from app.engines.semantic_search import semantic_rank_references
from app.engines.starter_catalog import seed_starter_references
from app.models.reference import DesignDNA, DesignReference, ReferenceAsset
from app.models.user import User
from app.schemas.reference import (
    DesignDNACorrectRequest,
    DesignDNAResponse,
    ReferenceCreateDescriptionRequest,
    ReferenceCreateURLRequest,
    ReferenceResponse,
    ReferenceUpdateRequest,
)

router = APIRouter(prefix="/references", tags=["references"])


@router.get("", response_model=list[ReferenceResponse])
def list_references(
    q: str | None = None,
    category: str | None = None,
    collection: str | None = None,
    semantic: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(DesignReference).filter(DesignReference.user_id == current_user.id)
    if category:
        query = query.filter(DesignReference.category == category)
    if collection:
        query = query.filter(DesignReference.collection_name == collection)
    refs = query.order_by(DesignReference.created_at.desc()).all()
    if q:
        if semantic:
            refs = semantic_rank_references(q, refs)
        else:
            ql = q.lower()
            refs = [
                r for r in refs
                if ql in r.title.lower()
                or ql in r.notes.lower()
                or any(ql in t.lower() for t in (r.tags or []))
            ]
    return refs


@router.post("/seed-starters")
def load_starter_references(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    added = seed_starter_references(db, current_user.id)
    return {"added": added}


@router.post("/upload", response_model=ReferenceResponse, status_code=status.HTTP_201_CREATED)
async def upload_screenshot_reference(
    title: str = Form(...),
    category: str = Form("web_app"),
    collection_name: str = Form("General"),
    notes: str = Form(""),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await file.read()
    storage = get_storage()
    try:
        storage_key, sha256 = storage.save_bytes(current_user.id, file.filename or "upload.png", data)
        img = Image.open(io.BytesIO(data))
        width, height = img.size
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid image upload: {exc}") from exc

    ref = DesignReference(
        user_id=current_user.id,
        title=title,
        source_type="screenshot",
        source_attribution="user_upload",
        collection_name=collection_name,
        category=category,
        notes=notes,
        processing_status="processing",
        content_hash=sha256,
    )
    db.add(ref)
    db.flush()

    asset = ReferenceAsset(
        reference_id=ref.id,
        storage_key=storage_key,
        filename=file.filename or "upload.png",
        mime_type=file.content_type or "image/png",
        size_bytes=len(data),
        width=width,
        height=height,
        sha256=sha256,
    )
    db.add(asset)

    try:
        extracted = analyze_image_bytes(data)
        dna_payload = build_design_dna("screenshot", extracted, category=category)
        dna = DesignDNA(reference_id=ref.id, **dna_payload)
        db.add(dna)
        ref.processing_status = "completed"
    except Exception as exc:
        ref.processing_status = "failed"
        ref.processing_error = str(exc)

    db.commit()
    db.refresh(ref)
    return ref


@router.post("/url", response_model=ReferenceResponse, status_code=status.HTTP_201_CREATED)
def create_url_reference(
    payload: ReferenceCreateURLRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        extracted = analyze_public_url(payload.source_url)
    except SSRFError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        # Preserve reference with failed status so user never loses it
        ref = DesignReference(
            user_id=current_user.id,
            title=payload.title,
            source_type="url",
            source_url=payload.source_url,
            source_attribution=payload.source_attribution or payload.source_url,
            collection_name=payload.collection_name,
            category=payload.category,
            tags=payload.tags,
            notes=payload.notes,
            processing_status="failed",
            processing_error=str(exc),
        )
        db.add(ref)
        db.commit()
        db.refresh(ref)
        return ref

    ref = DesignReference(
        user_id=current_user.id,
        title=payload.title,
        source_type="url",
        source_url=payload.source_url,
        source_attribution=payload.source_attribution or payload.source_url,
        collection_name=payload.collection_name,
        category=payload.category,
        tags=payload.tags,
        notes=payload.notes,
        processing_status="completed",
    )
    db.add(ref)
    db.flush()

    dna_payload = build_design_dna("url", extracted, category=payload.category)
    db.add(DesignDNA(reference_id=ref.id, **dna_payload))
    db.commit()
    db.refresh(ref)
    return ref


@router.post("", response_model=ReferenceResponse, status_code=status.HTTP_201_CREATED)
def create_description_reference(
    payload: ReferenceCreateDescriptionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    extracted = analyze_text_description(payload.description_text)
    ref = DesignReference(
        user_id=current_user.id,
        title=payload.title,
        source_type="description",
        source_attribution=payload.source_attribution,
        collection_name=payload.collection_name,
        category=payload.category,
        tags=payload.tags,
        notes=payload.notes or payload.description_text,
        processing_status="completed",
    )
    db.add(ref)
    db.flush()

    dna_payload = build_design_dna("description", extracted, category=payload.category)
    db.add(DesignDNA(reference_id=ref.id, **dna_payload))
    db.commit()
    db.refresh(ref)
    return ref


@router.get("/{reference_id}", response_model=ReferenceResponse)
def get_reference(reference_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ref = db.query(DesignReference).filter(DesignReference.id == reference_id, DesignReference.user_id == current_user.id).first()
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reference not found.")
    return ref


@router.patch("/{reference_id}", response_model=ReferenceResponse)
def update_reference(
    reference_id: str,
    payload: ReferenceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ref = db.query(DesignReference).filter(DesignReference.id == reference_id, DesignReference.user_id == current_user.id).first()
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reference not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ref, field, value)
    db.commit()
    db.refresh(ref)
    return ref


@router.patch("/{reference_id}/dna", response_model=DesignDNAResponse)
def correct_design_dna(
    reference_id: str,
    payload: DesignDNACorrectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ref = db.query(DesignReference).filter(DesignReference.id == reference_id, DesignReference.user_id == current_user.id).first()
    if not ref or not ref.dna:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reference Design DNA not found.")

    dna = ref.dna
    corrections = dict(dna.manual_corrections or {})
    updates = payload.model_dump(exclude_unset=True, exclude={"correction_note"})
    for field, value in updates.items():
        current_val = dict(getattr(dna, field) or {})
        current_val.update(value)
        setattr(dna, field, current_val)
        corrections[field] = {"updated": value, "note": payload.correction_note}

    dna.manual_corrections = corrections
    dna.version += 1
    db.commit()
    db.refresh(dna)
    return dna


@router.delete("/{reference_id}")
def delete_reference(reference_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ref = db.query(DesignReference).filter(DesignReference.id == reference_id, DesignReference.user_id == current_user.id).first()
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reference not found.")
    storage = get_storage()
    for asset in ref.assets:
        storage.delete(asset.storage_key)
    db.delete(ref)
    db.commit()
    return {"deleted": True, "reference_id": reference_id}
