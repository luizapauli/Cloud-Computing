from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


from datetime import datetime, timedelta, timezone
from uuid import uuid4
from pwdlib import PasswordHash
import jwt
from . import database, models
from .seed import initial_data

password_hash = PasswordHash.recommended()

SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with database.engine.begin() as conn:
        await conn.run_sync(database.Base.metadata.create_all)
    await initial_data()
    yield
    await database.engine.dispose()

app = FastAPI(lifespan=lifespan)


class NewRoom(BaseModel):
    number_room: int
    guest_name: str 
    checkin_date: datetime
    expect_checkout_date: datetime

class RoomResponse(BaseModel):
    id_room: str
    number_room: int
    guest_name: str 
    type_stay: int # 0: short stay; 1: long stay
    checkin_date: datetime
    last_cleaning: datetime
    expect_checkout_date: datetime
    real_checkout_date: datetime | None
    tenant_id: str

    model_config = ConfigDict(from_attributes=True)

class UserResponse(BaseModel):
    id_user: str
    tenant_id: str
    username: str
    role: str

    model_config = ConfigDict(from_attributes=True)

class LoginRequest(BaseModel):
    username: str
    password: str

async def authenticate_user(username: str, password: str, db: AsyncSession):
    result = await db.execute(select(models.Users).where(models.Users.username == username))

    user = result.scalars().first()
    if user is None: return None
    if not password_hash.verify(password, user.password): return None
    return user

async def create_access_token(user: models.Users):
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": user.id_user,
        "tenant_id": user.tenant_id,
        "role": user.role,
        "exp": expire
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

async def get_current_user(db: Annotated[AsyncSession, Depends(database.get_db)], credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    current_user_id = payload.get("sub")
    if current_user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token: missing user ID")

    result = await db.execute(select(models.Users).where(models.Users.id_user == current_user_id))

    current_user = result.scalars().first()
    if current_user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return current_user
    

@app.post("/login")
async def login(credential:LoginRequest, db: Annotated[AsyncSession, Depends(database.get_db)]):
    user = await authenticate_user(credential.username, credential.password, db)
    if user is None:
        raise HTTPException(status_code=401,
                            detail="Invalid username or password")
    access_token = await create_access_token(user)
    return {"access_token": access_token,
            "token_type": "bearer"}

@app.post("/rooms/checkin", response_model=RoomResponse, status_code=201)
async def checkin_room(room: NewRoom, db: Annotated[AsyncSession, Depends(database.get_db)]):
    
    if room.expect_checkout_date <= room.checkin_date:
        raise HTTPException(
            status_code = 400,
            detail = "Check-out date must be after check-in date"
        )
    if room.expect_checkout_date - room.checkin_date <= timedelta(days=14):
        type_stay = 0
    else:
        type_stay = 1

    db_room = models.Room(
        id_room= str(uuid4()),
        number_room=room.number_room,
        guest_name=room.guest_name,
        type_stay=type_stay,
        checkin_date=room.checkin_date,
        last_cleaning=room.checkin_date,
        expect_checkout_date=room.expect_checkout_date,
        real_checkout_date=None,
        tenant_id=None,
    )

    db.add(db_room)
    await db.commit()
    await db.refresh(db_room)
    return db_room

@app.post("/rooms/checkout", status_code=201)
async def checkout_room(room: RoomResponse, db: Annotated[AsyncSession, Depends(database.get_db)]):
    db_room = await db.get(models.Room, room.number_room)
    if not db_room:
        return {"error": "Room not found"}
    
    db_room.real_checkout_date = datetime.now()
    await db.commit()
    await db.refresh(db_room)
    return db_room

@app.get("/rooms/", response_model=list[RoomResponse])
async def get_rooms(db: Annotated[AsyncSession, Depends(database.get_db)]):
    #FALTA FILTRAR POR TENANT ID
    result = await db.execute(models.Room.__table__.select())
    rooms = result.scalars().all()
    return rooms

@app.get("/rooms/cleaningSchedule", response_model=RoomResponse)
async def get_cleaning_schedule(db: Annotated[AsyncSession, Depends(database.get_db)]):
    now = datetime.now(timezone.utc)
    cleaning_threshold = now - timedelta(days=14)

    result = await db.execute(
        models.Room.__table__.select().where(models.Room.last_cleaning == cleaning_threshold)
    )
    rooms_to_clean = result.scalars().all()

    if not rooms_to_clean:
        raise HTTPException(status_code=404, detail="No rooms require cleaning.")

    return rooms_to_clean

@app.post("/rooms/cleaned", status_code=201)
async def mark_room_cleaned(room: RoomResponse, db: Annotated[AsyncSession, Depends(database.get_db)]):
    db_room = await db.get(models.Room, room.number_room)
    if not db_room:
        return {"error": "Room not found"}
    
    db_room.last_cleaning = datetime.now()
    await db.commit()
    await db.refresh(db_room)
    return db_room

@app.delete("/rooms/{room_id}", status_code=204)
async def delete_room(db: Annotated[AsyncSession, Depends(database.get_db)]):
    now =datetime.now(timezone.utc)
    db_room = await db.get(models.Room, real_checkout_date= now - timedelta(days=1))
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    await db.delete(db_room)
    await db.commit()
    return {"message": "Room deleted successfully"}

@app.get("/users/", response_model=list[UserResponse])
async def get_users(
    db: Annotated[AsyncSession, Depends(database.get_db)]
):
    result = await db.execute(select(models.Users))
    users = result.scalars().all()

    return users