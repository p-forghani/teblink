# backend/app/schemas/doctor.py
from __future__ import annotations
from pydantic import BaseModel, Field, EmailStr, field_validator

# ✳️ Adjust/trim fields if your SQLAlchemy Doctor model is different.
class DoctorBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    specialty: str | None = Field(None, max_length=80)
    email: EmailStr | None = None
    phone: str | None = None
    about: str | None = None
    location: str | None = None
    is_active: bool = True

    @field_validator("full_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("full_name cannot be empty")
        return v

class DoctorCreate(DoctorBase):
    pass

class DoctorUpdate(BaseModel):
    # all optional; only provided fields are updated
    full_name: str | None = Field(None, min_length=2, max_length=120)
    specialty: str | None = Field(None, max_length=80)
    email: EmailStr | None = None
    phone: str | None = None
    about: str | None = None
    location: str | None = None
    is_active: bool | None = None

class DoctorOut(BaseModel):
    id: int
    full_name: str
    specialty: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    about: str | None = None
    location: str | None = None
    is_active: bool

    # Pydantic v2: allow reading from ORM objects
    model_config = {"from_attributes": True}