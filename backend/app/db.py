from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import URL, create_engine

env_file = Path(__file__).resolve().parents[1] / ".env"
config = dotenv_values(env_file, interpolate=False)

password = config.get("DOC_MANAGER_DB_PASSWORD")
if not password:
    raise RuntimeError("Set DOC_MANAGER_DB_PASSWORD in backend/.env.")

database_url = URL.create(
    "postgresql+psycopg",
    username=config.get("DOC_MANAGER_DB_USER"),
    password=password,
    host=config.get("DOC_MANAGER_DB_HOST"),
    port=int(config.get("DOC_MANAGER_DB_PORT") or "5433"),
    database=config.get("DOC_MANAGER_DB_NAME"),
)

engine = create_engine(database_url, pool_pre_ping=True)
