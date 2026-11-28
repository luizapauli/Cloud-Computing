from pwdlib import PasswordHash
from . import database, models

password_hash = PasswordHash.recommended()

async def initial_data():
    async with database.SessionLocal() as db:

        tenant_a = await db.get(models.Tenant, "tenant_A")
        tenant_b = await db.get(models.Tenant, "tenant_B")

        if tenant_a is None:
            tenant_a = models.Tenant(
                tenant_id="tenant_A",
                name="Hotel A"
            )
            db.add(tenant_a)

        if tenant_b is None:
            tenant_b = models.Tenant(
                tenant_id="tenant_B",
                name="Hotel B"
            )
            db.add(tenant_b)

        await db.flush()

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
                "tenant_id": "tenant_A",
                "username": "cleaning_A",
                "password": "12345",
                "role": "cleaner"
            },
            {
                "id_user": "user_03",
                "tenant_id": "tenant_A",
                "username": "manager_A",
                "password": "12345",
                "role": "manager"
            },
            {
                "id_user": "user_04",
                "tenant_id": "tenant_B",
                "username": "reception_B",
                "password": "12345",
                "role": "receptionist"
            },
            {
                "id_user": "user_05",
                "tenant_id": "tenant_B",
                "username": "cleaning_B",
                "password": "12345",
                "role": "cleaner"
            },
            {
                "id_user": "user_06",
                "tenant_id": "tenant_B",
                "username": "manager_B",
                "password": "12345",
                "role": "manager"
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

            db.add(models.User(**user_data))

        await db.commit() 