from fastapi import APIRouter

router = APIRouter()

@router.get("/bookings")
async def get_bookings():
    pass
    # TODO: List patients bookings

@router.post("/booking/add")
async def add_booking():
    pass
    # TODO: Create a new booking for a doctor