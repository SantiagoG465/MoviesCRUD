import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, Session, create_engine

load_dotenv()


def _build_database_url() -> str:
    direct_url = os.getenv("DATABASE_URL")
    if direct_url:
        if direct_url.startswith("postgresql://"):
            return direct_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return direct_url

    pg_user = os.getenv("PGUSER")
    pg_password = os.getenv("PGPASSWORD")
    pg_host = os.getenv("PGHOST")
    pg_database = os.getenv("PGDATABASE")

    if pg_user and pg_password and pg_host and pg_database:
        sslmode = os.getenv("PGSSLMODE", "require")
        channel_binding = os.getenv("PGCHANNELBINDING", "require")
        return (
            f"postgresql+psycopg://{pg_user}:{pg_password}"
            f"@{pg_host}/{pg_database}"
            f"?sslmode={sslmode}&channel_binding={channel_binding}"
        )

    if os.getenv("VERCEL"):
        return "sqlite:////tmp/movies.db"
    return "sqlite:///movies.db"


DATABASE_URL = _build_database_url()

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
    )


def create_db_tables() -> None:
    from models.genre import Genre  # noqa: F401
    from models.director import Director  # noqa: F401
    from models.movie import Movie  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
