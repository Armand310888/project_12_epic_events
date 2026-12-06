"""Create the initial management employee during application setup."""

from getpass import getpass

from sqlalchemy import select

from epic_events.database import session_factory
from epic_events.models import Employee, Role
from epic_events.security.passwords import hash_password
from epic_events.services.validators import (
    validate_full_name,
    validate_password,
    validate_user_email,
)


def create_initial_manager() -> None:
    """Create the initial manager if no management employee exists."""
    with session_factory.begin() as session:
        role_id = session.scalar(
            select(Role.id_role).where(
                Role.name == "management"
            )
        )

        if role_id is None:
            raise ValueError("The management role does not exist.")

        existing_manager = session.scalar(
            select(Employee.id_employee)
            .where(Employee.id_role == role_id)
            .limit(1)
        )

        if existing_manager is not None:
            raise ValueError("A management employee already exists.")

        full_name = validate_full_name(input("Full name: "))
        email = validate_user_email(input("Email: "))
        password = validate_password(getpass("Password: "))
        password_confirmation = getpass("Confirm password: ")

        if password != password_confirmation:
            raise ValueError("Passwords do not match.")

        employee = Employee(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            id_role=role_id,
        )

        session.add(employee)

    print("Initial manager successfully created.")


if __name__ == "__main__":
    try:
        create_initial_manager()
    except ValueError as error:
        raise SystemExit(str(error)) from error
