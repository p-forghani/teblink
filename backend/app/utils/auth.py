from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.supabase_client import supabase

bearer_scheme = HTTPBearer()

async def get_current_patient(
    token: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    try:
        jwt_token = token.credentials
        user_response = supabase.auth.get_user(jwt_token)

        user = getattr(user_response, "user", None)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
            )
        return user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
