from sqlalchemy import Column, DateTime, Integer, String, ForeignKey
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
    tenant_id = Column(String, ForeignKey("tenant.tenant_id"), nullable=False, index=True)

class Tenant(Base):
    __tablename__ = "tenant"

    tenant_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    plan = Column(Integer, nullable=False)  
        # 01: Standard, 02: Standard+, 03: Business, 04: Luxury

class Users(Base):
    __tablename__ = "users"

    id_user = Column(String, primary_key=True) # receptionist_example, cleaner_example, manager_example
    tenant_id = Column(String, ForeignKey("tenant.tenant_id"), nullable=False, index=True)
    username = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)  # receptionist, cleaner, manager

