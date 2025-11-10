import os
from dotenv import load_dotenv

load_dotenv()


class Config():
    HOST = os.environ.get("HOST")
    PORT = int(os.environ.get("PORT"))
    WORKERS = int(os.environ.get("WORKERS", 1))
    RATE_LIMIT_COUNT = int(os.environ.get("RATE_LIMIT_COUNT", 5))
    RATE_LIMIT_DURATATION = int(os.environ.get("RATE_LIMIT_DURATATION", 60))
    
    RETRY_BD_DELAY = int(os.environ.get("RETRY_BD_DELAY", 3))
    POOL_SIZE_BD = int(os.environ.get("POOL_SIZE_BD", 3))
    MAX_OVERFLOW_BD = int(os.environ.get("MAX_OVERFLOW_BD", 3))

    DB_HOST = os.environ.get("POSTGRES_HOST")
    DB_PORT = os.environ.get("POSTGRES_PORT")
    DB_NAME = os.environ.get("POSTGRES_DB")
    DB_USER = os.environ.get("POSTGRES_USER")
    DB_PASSWORD = os.environ.get("POSTGRES_PASSWORD")

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "info")