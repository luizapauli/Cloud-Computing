from sqlalchemy import Column, DateTime, Integer, String
from .database import Base
   

class Room(Base):
    __tablename__ = "room"

    id_room = Column(String, primary_key=True)
    number_room = Column(Integer, nullable=False, index=True)
    guest_name = Column(String, nullable=False)
    type_stay = Column(Integer, nullable=False)  # 0: short stay; 1: long stay
    checkin_date = Column(DateTime, nullable=False)
    last_cleaning = Column(DateTime, nullable=False)
    expect_checkout_date = Column(DateTime, nullable=False)
    real_checkout_date = Column(DateTime, nullable=True)
    tenant_id = Column(String, nullable=False, index=True)
