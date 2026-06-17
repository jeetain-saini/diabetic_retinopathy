"""Create/update the demo accounts for each role (idempotent).

Run:  cd backend && ../.venv/python.exe -m app.scripts.seed_users
"""

from __future__ import annotations

import asyncio

from app.core.database import get_sessionmaker
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user import UserRepository

DEMO_USERS = [
    ("admin@retinaiq.com", "Dr. Admin", "admin", "Admin@12345"),
    ("doctor@retinaiq.com", "Dr. Mehta", "doctor", "Doctor@12345"),
    ("tech@retinaiq.com", "T. Rao", "technician", "Tech@12345"),
]


async def main() -> None:
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        repo = UserRepository(session)
        for email, name, role, password in DEMO_USERS:
            user = await repo.get_by_email(email)
            if user:
                user.full_name = name
                user.role = role
                user.is_active = True
                user.hashed_password = hash_password(password)
            else:
                session.add(User(email=email, full_name=name, role=role,
                                 is_active=True, hashed_password=hash_password(password)))
        await session.commit()
    print("Demo users ready:")
    for email, _, role, password in DEMO_USERS:
        print(f"  {role:<10} {email}  /  {password}")


if __name__ == "__main__":
    asyncio.run(main())
