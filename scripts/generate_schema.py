"""Preview the MySQL database schema generated from SQLAlchemy ORM models."""
from pathlib import Path

from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateTable

# Import all ORM models to register their tables in Base.metadata.
import epic_events.models
from epic_events.database import Base

schema_path = Path(__file__).parent / "schema.sql"

with schema_path.open("w", encoding="utf-8") as file:
    for table in Base.metadata.sorted_tables:
        table_creator = CreateTable(table).compile(dialect=mysql.dialect())

        file.write(f"{str(table_creator).rstrip()};\n")

print(f"SQL schema generated: {schema_path}")
