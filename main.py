import uvicorn

from web_app.src.config import Config


def start_server():
    uvicorn.run(
        "web_app.app:app",
        host=Config.HOST,
        port=Config.PORT,
        workers=Config.WORKERS,
        log_level=Config.LOG_LEVEL
    )


if __name__ == "__main__":
    start_server()