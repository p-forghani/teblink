# backend/app/routes/auth.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Literal

bearer = HTTPBearer(auto_error=False)

class User:
    def __init__(self, user_id: int, role: Literal["patient","doctor","admin"] = "patient"):
        self.id = user_id
        self.role = role


def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> User:
    """Minimal auth dependency for local development.
    - Requires an Authorization: Bearer <token>
    - token "admin"   -> role=admin
    - token "doctor"  -> role=doctor
    - any other token  -> role=patient
    """
    if not creds or creds.scheme.lower() != "bearer" or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")

    token = creds.credentials.strip()
    role: Literal["patient","doctor","admin"] = "patient"
    if token.lower() == "admin":
        role = "admin"
    elif token.lower() == "doctor":
        role = "doctor"

    return User(user_id=1, role=role)