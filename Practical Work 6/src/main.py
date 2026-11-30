from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, or_, and_, func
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

PLAN_LIMITS = {
    1: 50,    # Standard
    2: 100,   # Standard+
    3: 500,   # Business
    4: None   # Luxury (unlimited)
}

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

class RoomCheckoutRequest(BaseModel):
    number_room: int

class RoomCleanedRequest(BaseModel):
    number_room: int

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

async def get_current_user(db: Annotated[AsyncSession, Depends(database.get_db)], 
                           credentials:Annotated[HTTPAuthorizationCredentials, Depends(security)]):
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

async def check_plan_limit(db: AsyncSession,
                           current_user: models.Users):
    tenant = await db.get(models.Tenant,
                          current_user.tenant_id)

    if tenant is None:
        raise HTTPException(status_code=404,
                            detail="Tenant not found")

    plan_limit = PLAN_LIMITS.get(tenant.plan)

    if plan_limit is None:
        return

    result = await db.execute(select(func.count(models.Room.id_room)).where(
        models.Room.tenant_id == current_user.tenant_id
        )
    )

    room_count = result.scalar_one()

    if room_count >= plan_limit:
        raise HTTPException(status_code=403,
                            detail="Room limit reached. Upgrade your plan."
                            )

@app.post("/login")
async def login(credentials:LoginRequest, db: Annotated[AsyncSession, Depends(database.get_db)]):
    user = await authenticate_user(credentials.username, credentials.password, db)
    if user is None:
        raise HTTPException(status_code=401,
                            detail="Invalid username or password")
    access_token = await create_access_token(user)
    return {"access_token": access_token,
            "token_type": "bearer"}


@app.post("/rooms/checkin", response_model=RoomResponse, status_code=201)
async def checkin_room(room: NewRoom,
                       db: Annotated[AsyncSession, Depends(database.get_db)],
                       current_user: Annotated[models.Users, Depends(get_current_user)]):
    
    
    await check_plan_limit(db, current_user)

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
        tenant_id=current_user.tenant_id
    )

    db.add(db_room)
    await db.commit()
    await db.refresh(db_room)
    return db_room

@app.post("/rooms/checkout", status_code=200)
async def checkout_room(room: RoomCheckoutRequest, 
                        db: Annotated[AsyncSession, Depends(database.get_db)],
                        current_user: Annotated[models.Users, Depends(get_current_user)]):
    
    db_room = await db.execute(select(models.Room).where(
        models.Room.number_room == room.number_room,
        models.Room.tenant_id == current_user.tenant_id,
        models.Room.real_checkout_date == None)
    )

    db_room = db_room.scalars().first()
    
    if db_room is None:
        raise HTTPException(status_code=404, 
                            detail="Room not found or already checked out")
    
    db_room.real_checkout_date = datetime.now()

    await db.commit()
    await db.refresh(db_room)

    return db_room

@app.get("/rooms", response_model=list[RoomResponse])
async def get_rooms(
    db: Annotated[AsyncSession, Depends(database.get_db)],
    current_user: Annotated[models.Users, Depends(get_current_user)]):
    checkout_threshold = datetime.now(timezone.utc) - timedelta(days=1)

    await db.execute(
        delete(models.Room).where(
            models.Room.tenant_id == current_user.tenant_id,
            models.Room.real_checkout_date.is_not(None),
            models.Room.real_checkout_date <= checkout_threshold)
    )
    await db.commit()

    result = await db.execute(
        select(models.Room).where(
            models.Room.tenant_id == current_user.tenant_id)
    )

    rooms = result.scalars().all()
    return rooms

@app.get("/rooms/cleaningSchedule", response_model=list[RoomResponse])
async def get_cleaning_schedule(db: Annotated[AsyncSession, Depends(database.get_db)],
                                current_user: Annotated[models.Users, Depends(get_current_user)]):
    now = datetime.now(timezone.utc)
    cleaning_threshold = now - timedelta(days=14)

    result = await db.execute(select(models.Room).where(
                    models.Room.tenant_id == current_user.tenant_id,
                    or_(
                        and_(
                            models.Room.real_checkout_date.is_(None),
                            models.Room.last_cleaning <= cleaning_threshold
                        ),
                        and_(
                            models.Room.real_checkout_date.is_not(None),
                            models.Room.last_cleaning < models.Room.real_checkout_date
                        )
                    )
                ).order_by(models.Room.type_stay.asc())
            )
    rooms_to_clean = result.scalars().all()

    if not rooms_to_clean:
        raise HTTPException(status_code=404, detail="No rooms require cleaning.")

    return rooms_to_clean

@app.post("/rooms/cleaned/{room_number}", status_code=200)
async def mark_room_cleaned(room_number: int,
                            db: Annotated[AsyncSession, Depends(database.get_db)],
                            current_user: Annotated[models.Users, Depends(get_current_user)]):
    
    db_room = await db.execute(select(models.Room).where(
        models.Room.tenant_id == current_user.tenant_id,
        models.Room.number_room == room_number)
    )
    db_room = db_room.scalars().first()

    if db_room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    
    db_room.last_cleaning = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(db_room)
    return db_room

@app.get("/users", response_model=list[UserResponse])
async def get_users(db: Annotated[AsyncSession, Depends(database.get_db)],
                    current_user: Annotated[models.Users, Depends(get_current_user)]):
    result = await db.execute(select(models.Users).where(
                    models.Users.tenant_id == current_user.tenant_id)
                    )
    users = result.scalars().all()

    return users