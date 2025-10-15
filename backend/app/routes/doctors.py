# backend/app/routes/doctors.py
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.inspection import inspect

from app.database import get_db
from app.models.doctor import Doctor  # your SQLAlchemy model
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorOut
from .auth import get_current_user  # must return user with .role

router = APIRouter(prefix="/api/v1/doctors", tags=["doctors"])

# ----- auth guard (admin only for write ops) -----
def require_admin(user=Depends(get_current_user)):
    if getattr(user, "role", None) != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

# ----- small helpers -----
def _model_columns(model) -> set[str]:
    # Limit inputs to real DB columns so extra CSV fields won’t break anything
    try:
        return {c.key for c in inspect(model).mapper.column_attrs}
    except Exception:
        return set(dir(model))

def _only_model_fields(model, data: Dict[str, Any]) -> Dict[str, Any]:
    cols = _model_columns(model)
    return {k: v for k, v in data.items() if k in cols}

def _normalize_headers(headers: List[str]) -> List[str]:
    return [h.strip().lower().replace(" ", "_") for h in headers]

def _read_csv(file: UploadFile) -> List[Dict[str, Any]]:
    import csv
    file.file.seek(0)
    content = file.file.read().decode("utf-8-sig", errors="ignore")
    reader = csv.DictReader(content.splitlines())
    if not reader.fieldnames:
        return []
    keys = _normalize_headers(reader.fieldnames)
    rows: List[Dict[str, Any]] = []
    for raw in reader:
        rows.append({k: raw.get(orig) for k, orig in zip(keys, reader.fieldnames)})
    return rows

def _read_xlsx(file: UploadFile) -> List[Dict[str, Any]]:
    try:
        from openpyxl import load_workbook
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Reading .xlsx requires 'openpyxl' in requirements.txt",
        )
    file.file.seek(0)
    wb = load_workbook(filename=file.file, read_only=True, data_only=True)
    ws = wb.active
    rows_iter = ws.iter_rows(values_only=True)
    headers = next(rows_iter, None)
    if not headers:
        return []
    keys = _normalize_headers([str(h) for h in headers])
    out: List[Dict[str, Any]] = []
    for r in rows_iter:
        out.append({k: v for k, v in zip(keys, r)})
    return out

def _parse_doctor_rows(raw_rows: List[Dict[str, Any]]) -> tuple[list[DoctorCreate], list[Dict[str, Any]]]:
    ok: list[DoctorCreate] = []
    errors: list[Dict[str, Any]] = []
    for idx, row in enumerate(raw_rows, start=2):  # header is row 1
        try:
            payload = DoctorCreate.model_validate(row) if hasattr(DoctorCreate, "model_validate") else DoctorCreate.parse_obj(row)
            ok.append(payload)
        except Exception as e:
            errors.append({"row": idx, "error": str(e), "data": row})
    return ok, errors

# ----- public reads -----
@router.get("", response_model=List[DoctorOut], summary="List doctors")
def list_doctors(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(None, description="Search by name or specialty"),
    limit: int = Query(20, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    query = db.query(Doctor)
    if q:
        conds = []
        if hasattr(Doctor, "full_name"):
            conds.append(Doctor.full_name.ilike(f"%{q}%"))
        if hasattr(Doctor, "specialty"):
            conds.append(Doctor.specialty.ilike(f"%{q}%"))
        if conds:
            query = query.filter(or_(*conds))
    return query.order_by(getattr(Doctor, "id")).offset(offset).limit(limit).all()

@router.get("/{doctor_id}", response_model=DoctorOut, summary="Get a doctor by id")
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doc = db.get(Doctor, doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doc

# ----- admin CRUD -----
@router.post("", response_model=DoctorOut, status_code=201,
             summary="Create doctor (admin)", dependencies=[Depends(require_admin)])
def create_doctor(payload: DoctorCreate, db: Session = Depends(get_db)):
    data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
    data = _only_model_fields(Doctor, data)

    # Optional uniqueness by email (if column exists)
    if "email" in data and hasattr(Doctor, "email") and data["email"]:
        exists = db.query(Doctor).filter(Doctor.email == data["email"]).first()
        if exists:
            raise HTTPException(status_code=409, detail="Doctor with this email already exists")

    doc = Doctor(**data)
    db.add(doc)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(doc)
    return doc

@router.patch("/{doctor_id}", response_model=DoctorOut,
              summary="Update doctor (admin)", dependencies=[Depends(require_admin)])
def update_doctor(doctor_id: int, payload: DoctorUpdate, db: Session = Depends(get_db)):
    doc = db.get(Doctor, doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found")

    data = payload.model_dump(exclude_unset=True) if hasattr(payload, "model_dump") else payload.dict(exclude_unset=True)
    data = _only_model_fields(Doctor, data)

    if "email" in data and hasattr(Doctor, "email"):
        conflict = db.query(Doctor).filter(Doctor.email == data["email"], Doctor.id != doctor_id).first()
        if conflict:
            raise HTTPException(status_code=409, detail="Another doctor with this email already exists")

    for k, v in data.items():
        setattr(doc, k, v)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc

@router.delete("/{doctor_id}", status_code=204,
               summary="Delete doctor (admin)", dependencies=[Depends(require_admin)])
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doc = db.get(Doctor, doctor_id)
    if not doc:
        return  # idempotent
    db.delete(doc)
    db.commit()
    return

# ----- bulk import (CSV / XLSX) -----
@router.post("/bulk", summary="Bulk import doctors from CSV/XLSX (admin)",
             dependencies=[Depends(require_admin)])
def bulk_import_doctors(file: UploadFile = File(...), db: Session = Depends(get_db)):
    fname = (file.filename or "").lower()
    if fname.endswith(".csv"):
        raw_rows = _read_csv(file)
    elif fname.endswith(".xlsx"):
        raw_rows = _read_xlsx(file)
    else:
        raise HTTPException(status_code=415, detail="Only .csv and .xlsx are supported")

    rows, errors = _parse_doctor_rows(raw_rows)
    if not rows and errors:
        return {"created": 0, "skipped_duplicates": 0, "errors": errors}

    cols = _model_columns(Doctor)
    created, skipped = 0, 0

    # Simple dedupe by email if the model has that column
    dedupe_by_email = "email" in cols
    existing_emails: set[str] = set()
    if dedupe_by_email:
        emails = [r.email for r in rows if getattr(r, "email", None)]
        if emails:
            for d in db.query(Doctor).filter(Doctor.email.in_(emails)).all():
                if getattr(d, "email", None):
                    existing_emails.add(d.email)

    for payload in rows:
        data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
        data = _only_model_fields(Doctor, data)
        if dedupe_by_email and data.get("email") in existing_emails:
            skipped += 1
            continue
        db.add(Doctor(**data))
        created += 1

    db.commit()
    return {"created": created, "skipped_duplicates": skipped, "errors": errors}