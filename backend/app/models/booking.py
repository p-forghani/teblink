from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, Time, 
    DateTime, Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func


Base = declarative_base()

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    
    # Supabase auth.users uses UUID
    user_id = Column(
        UUID(as_uuid=True), 
        nullable=False,
        index=True
    )
    
    doctor_id = Column(
        Integer, 
        ForeignKey("doctors.id"), 
        nullable=False,
        index=True
    )
    
    date = Column(Date, nullable=False, index=True)
    time = Column(Time, nullable=False)
    
    # Status: pending, confirmed, completed, cancelled, no_show
    status = Column(
        String(20), 
        nullable=False, 
        default='pending',
        index=True
    )
    payment_status = Column(String(20), nullable=False, default='pending')
    
    # Optional fields for better functionality
    notes = Column(Text, nullable=True)  # Patient notes
    cancellation_reason = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True), 
        onupdate=func.now(),
        server_default=func.now(),
        nullable=False
    )