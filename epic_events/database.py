"""Configure database connectivity and SQLAlchemy components."""


import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

database = os.environ["EPIC_EVENTS_DB_NAME"]
username = os.environ["EPIC_EVENTS_DB_USERNAME"]
password = os.environ["EPIC_EVENTS_DB_PASSWORD"]
host = os.environ["EPIC_EVENTS_DB_HOST"]
port = int(os.environ["EPIC_EVENTS_DB_PORT"])

url = URL.create(
    drivername="mysql+pymysql",
    username=username,
    password=password,
    host=host,
    port=port,
    database=database
)

engine = create_engine(url=url, echo=False)

if __name__ == "__main__":
    with engine.connect() as connection:
        print("Connection successful!")


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


session_factory = sessionmaker(bind=engine)
