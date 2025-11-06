from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.utils.config import settings


database_url = settings.database_url
connect_args = {}

try:
    url = make_url(database_url)
except Exception:
    url = None

if url is not None:
    query = dict(url.query)
    schema = query.pop("schema", None)
    if schema:
        connect_args["options"] = f"-csearch_path={schema}"
        url = url.set(query=query)
        database_url = url.render_as_string(hide_password=False)

engine = create_engine(database_url, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
