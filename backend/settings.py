import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    screenshots_dir: str = os.path.join(os.path.dirname(__file__), "..", "screenshots")
    viewport_width: int = 1280
    viewport_height: int = 900
    database_url: str = f"sqlite+aiosqlite:///{os.path.join(os.path.dirname(__file__), '..', 'data.db')}"


settings = Settings()
