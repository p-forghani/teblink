from fastapi import APIRouter

router = APIRouter()

@router.get("/test")
async def test_route():
    """This is a test route to check if the API is running"""
    return {"message": "FastAPI + Supabase Auth is running!"}

@router.get("/doctors")
async def get_doctors():
    pass  
    # TODO: fetch doctors from DB (Public)

@router.post("/doctor/add")
async def add_doctor():
    pass  
    # TODO: add doctor to DB (Admin only)

@router.put("/doctor/update")
async def update_doctor():
    pass  
    # TODO: update doctor in DB (Admin only)

@router.delete("/doctor/delete")
async def delete_doctor():
    pass  
    # TODO: delete doctor from DB (Admin only)