import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'maps.db'}")  # tests use their own file

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    with SessionLocal() as db:
        yield db


def init_db():
    from models.map import DBMap

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(DBMap).first() is None:
            load_seed_data(db)


def load_seed_data(db):
    from models.map import DBMap
    from seed import demo_maps

    db.query(DBMap).delete()
    for db_map in demo_maps():
        db.add(db_map)
    db.commit()
