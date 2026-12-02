import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from dotenv import load_dotenv
from sqlmodel import SQLModel, Session, create_engine

load_dotenv()


def _normalize_postgres_url(raw_url: str) -> str:
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)

    parts = urlsplit(url)
    allowed_params = {"sslmode", "channel_binding", "connect_timeout", "application_name"}
    filtered_query = [
        (k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k in allowed_params
    ]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(filtered_query), parts.fragment))


def _build_database_url() -> str:
    direct_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL_NON_POOLING")
        or os.getenv("POSTGRES_URL")
    )
    if direct_url:
        if direct_url.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
            return _normalize_postgres_url(direct_url)
        return direct_url

    pg_user = os.getenv("PGUSER") or os.getenv("POSTGRES_USER")
    pg_password = os.getenv("PGPASSWORD") or os.getenv("POSTGRES_PASSWORD")
    pg_host = os.getenv("PGHOST") or os.getenv("POSTGRES_HOST")
    pg_database = os.getenv("PGDATABASE") or os.getenv("POSTGRES_DATABASE")

    if pg_user and pg_password and pg_host and pg_database:
        sslmode = os.getenv("PGSSLMODE", "require")
        return (
            f"postgresql+psycopg://{pg_user}:{pg_password}"
            f"@{pg_host}/{pg_database}?sslmode={sslmode}"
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
