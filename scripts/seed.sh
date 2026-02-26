#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -c "
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from src.core.config import settings
from src.core.security import hash_password
from src.models.base import Base
from src.models.user import User
from src.models.product import Product

async def seed():
    engine = create_async_engine(settings.database_url)
    Session = async_sessionmaker(engine)
    async with Session() as s:
        s.add(User(email='admin@example.com', hashed_password=hash_password('changeme'), status='active'))
        s.add(Product(slug='starter', name='Starter Pack', delivery_type='email'))
        await s.commit()
    await engine.dispose()
    print('Seed complete')

asyncio.run(seed())
"
