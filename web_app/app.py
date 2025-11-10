from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from pydantic_extra_types.phone_numbers import PhoneNumber
from redis import Redis
from rq import Queue

from web_app.src.database import engine, init_db, save_phone_to_db_sync
from web_app.src.logger import get_logger
from web_app.src.config import Config


logger = get_logger()

class PhoneNumberRequest(BaseModel):
    phone: PhoneNumber


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()    
    yield
    await engine.dispose()
    
app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="web_app/static"), name="static")
templates = Jinja2Templates(directory="web_app/templates")

redis_conn = Redis(host="redis", port=6379, db=0)
redis_rq = Queue(connection=redis_conn)


@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/submit-order")
async def submit_order(request: Request, phone_number: PhoneNumberRequest):
    ip = request.client.host
    key = f"rate_limit:{ip}"

    current = redis_conn.incr(key)
    if current == 1:
        redis_conn.expire(key, Config.RATE_LIMIT_DURATATION)

    if current > Config.RATE_LIMIT_COUNT:
        return JSONResponse(status_code=429, content={"status": "failed", "message": "Слишком много запросов, попробуйте позже."})

    num = str(phone_number.phone).split(":")[1].replace("-", "")
    redis_rq.enqueue(save_phone_to_db_sync, num)

    logger.info(f"The application number {num} has been received.")

    return JSONResponse(status_code=200, content={"status": "success", "message": "Ваш заказ принят!"})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    logger.warning(f"The phone number entered is incorrect, err {exc.errors()}")

    return JSONResponse(
        status_code=422,
        content={"status": "failed", "message": "Номер телефона введён неверно!"},
    )
