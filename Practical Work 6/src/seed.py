from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
from . import database, models

password_hash = PasswordHash.recommended()

async def initial_data():
    async with database.SessionLocal() as db:

        now = datetime.now(timezone.utc)

        # -------------------------
        # TENANTS
        # -------------------------

        tenant_a = await db.get(models.Tenant, "tenant_A")
        tenant_b = await db.get(models.Tenant, "tenant_B")

        if tenant_a is None:
            db.add(models.Tenant(
                tenant_id="tenant_A",
                name="Hotel A",
                plan=1
            ))

        if tenant_b is None:
            db.add(models.Tenant(
                tenant_id="tenant_B",
                name="Hotel B",
                plan=1
            ))

        await db.flush()

        # -------------------------
        # USERS
        # -------------------------

        users = [
            {
                "id_user": "user_01",
                "tenant_id": "tenant_A",
                "username": "reception_A",
                "password": "12345",
                "role": "receptionist"
            },
            {
                "id_user": "user_02",
                "tenant_id": "tenant_B",
                "username": "reception_B",
                "password": "12345",
                "role": "receptionist"
            }
        ]

        for user_data in users:
            existing_user = await db.get(
                models.Users,
                user_data["id_user"]
            )

            if existing_user is None:
                user_data["password"] = password_hash.hash(
                    user_data["password"]
                )
                db.add(models.Users(**user_data))

        # -------------------------
        # ROOMS - TENANT A
        # -------------------------

        # 1. Long stay already cleaned at least once.

        long_stay = await db.get(
            models.Room,
            "seed_room_01"
        )

        if long_stay is None:
            db.add(models.Room(
                id_room="seed_room_01",
                number_room=101,
                guest_name="Guest Long Stay",
                type_stay=1,
                checkin_date=now - timedelta(days=40),
                last_cleaning=now - timedelta(days=15),
                expect_checkout_date=now + timedelta(days=20),
                real_checkout_date=None,
                tenant_id="tenant_A"
            ))
            db.add(models.Room(
                id_room="seed_room_105",
                number_room=105,
                guest_name="Guest Long Stay",
                type_stay=1,
                checkin_date=now - timedelta(days=40),
                last_cleaning=now - timedelta(days=15),
                expect_checkout_date=now + timedelta(days=20),
                real_checkout_date=None,
                tenant_id="tenant_A"
            ))

        # 2. Short stay with checkout today.

        short_stay = await db.get(
            models.Room,
            "seed_room_02"
        )

        if short_stay is None:
            db.add(models.Room(
                id_room="seed_room_02",
                number_room=102,
                guest_name="Guest Short Stay",
                type_stay=0,
                checkin_date=now - timedelta(days=5),
                last_cleaning=now - timedelta(days=5),
                expect_checkout_date=now,
                real_checkout_date=now,
                tenant_id="tenant_A"
            ))
            db.add(models.Room(
                id_room="seed_room_103",
                number_room=103,
                guest_name="Guest Short Stay",
                type_stay=0,
                checkin_date=now - timedelta(days=5),
                last_cleaning=now - timedelta(days=5),
                expect_checkout_date=now,
                real_checkout_date=now,
                tenant_id="tenant_A"
            ))
            db.add(models.Room(
                id_room="seed_room_104",
                number_room=104,
                guest_name="Guest Short Stay",
                type_stay=0,
                checkin_date=now - timedelta(days=5),
                last_cleaning=now - timedelta(days=5),
                expect_checkout_date=now,
                real_checkout_date=now,
                tenant_id="tenant_A"
            ))

        # -------------------------
        # ROOMS - TENANT B
        # -------------------------

        # 50 registered rooms: Standard plan limit reached.
        # The first 5 rooms require cleaning.

        for i in range(1, 51):
            room_id = f"seed_room_B_{i:02d}"

            existing_room = await db.get(
                models.Room,
                room_id
            )

            if existing_room is None:
                db.add(models.Room(
                    id_room=room_id,
                    number_room=200 + i,
                    guest_name=f"Guest B {i}",
                    type_stay=1,
                    checkin_date=now - timedelta(days=30),
                    last_cleaning=now - timedelta(
                        days=15 if i <= 5 else 2
                    ),
                    expect_checkout_date=now + timedelta(days=30),
                    real_checkout_date=None,
                    tenant_id="tenant_B"
                ))

        await db.commit()
