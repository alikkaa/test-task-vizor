import asyncio

from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError, DBAPIError, IntegrityError

from web_app.src.config import Config
from web_app.src.logger import get_logger

logger = get_logger()
DATABASE_URL = f"postgresql+asyncpg://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_size=Config.POOL_SIZE_BD,
    max_overflow=Config.MAX_OVERFLOW_BD,
)

AsyncSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, autoflush=False, autocommit=False)
Base = declarative_base()


class PhoneNumberDB(Base):
    __tablename__ = "phone_numbers"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, nullable=False)


async def init_db():
    attempt = 0
    while True:
        attempt += 1
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

            logger.info("Database connected and tables created successfully")

            return

        except Exception as e:
            logger.warning(f"Database connection attempt {attempt} failed: {e}")
            await asyncio.sleep(Config.RETRY_BD_DELAY)

async def save_phone_to_db_async(phone_number: str):
    attempt = 0

    while True:
        try:
            async with AsyncSessionLocal() as db:
                entry = PhoneNumberDB(phone=phone_number)
                db.add(entry)

                await db.commit()
            return
        
        except IntegrityError as e:
            logger.info(f"Phone number {phone_number} already exists in DB.")
            return

        except (OperationalError, DBAPIError) as e:
            if isinstance(e, DBAPIError) and not e.connection_invalidated:
                logger.error(f"Unexpected DB error: {e}")

                return

            attempt += 1
            logger.warning(f"DB connection failed (attempt {attempt}): {e}")
            await asyncio.sleep(Config.RETRY_BD_DELAY)

        except Exception as e:
            logger.error(f"Unexpected DB error: {e}")
            
            return
def save_phone_to_db_sync(phone_number: str):
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(save_phone_to_db_async(phone_number))
        
    except RuntimeError:
        asyncio.run(save_phone_to_db_async(phone_number))