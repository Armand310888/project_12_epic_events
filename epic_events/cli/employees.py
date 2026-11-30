"""Define CLI commands for employee management."""

import click
import sentry_sdk

from epic_events.cli.display import display_employees
from epic_events.database import session_factory
from epic_events.security.authorizations import (
    Permission,
    PermissionDeniedError,
    require_general_permission,
)
from epic_events.services.auth_service import get_current_employee
from epic_events.services.employee_service import (
    create_employee as service_create_employee,
)
from epic_events.services.employee_service import (
    delete_employee as service_delete_employee,
)
from epic_events.services.employee_service import (
    get_employee_by_id,
    get_employees,
    get_role_by_name,
)
from epic_events.services.employee_service import (
    update_employee as service_update_employee,
)


@click.group()
def employees():
    """Manage employees."""


@employees.command(name="create")
def create_employee() -> None:
    """Create a new employee."""
    try:
        with session_factory() as session:
            current_employee = get_current_employee(session)
            require_general_permission(
                current_employee,
                Permission.EMPLOYEE_CREATE,
            )

            actor_id = current_employee.id_employee

    except PermissionDeniedError as exception:
        raise click.ClickException(str(exception)) from exception

    full_name = click.prompt("Full name")
    email = click.prompt("Email")
    password = click.prompt(
        "Password",
        hide_input=True,
        confirmation_prompt=True,
    )
    role_name = click.prompt("Role (management, sales, support)")

    try:
        with session_factory() as session:
            role = get_role_by_name(session, role_name)

            if role is None:
                raise click.ClickException("Unknown role.")

            employee = service_create_employee(
                session,
                full_name,
                email,
                password,
                role.id_role,
            )

            session.flush()

            employee_id = employee.id_employee
            employee_name = employee.full_name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    sentry_sdk.logger.info(
        "Employee created successfully.",
        attributes={
            "action": "employee.created",
            "actor_id": actor_id,
            "employee_id": employee_id,
        },
    )

    click.echo(f"Employee '{employee_name}' created successfully.")


@employees.command(name="list")
@click.option(
    "--name",
    type=str,
    default=None,
    help="Filter employees by name."
)
@click.option(
    "--role",
    type=str,
    default=None,
    help="Filter employees by role."
)
def list_employees(
    name: str | None,
    role: str | None,
) -> None:
    """List employees with optional filters."""
    try:
        with session_factory() as session:
            employees = get_employees(
                session,
                name=name,
                role_name=role,
            )

            display_employees(employees)

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception


@employees.command(name="update")
@click.argument("employee_id", type=int)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Update the employee's full name.",
)
@click.option(
    "--email",
    type=str,
    default=None,
    help="Update the employee's email address.",
)
@click.option(
    "--change-password",
    is_flag=True,
    help="Change the employee's password.",
)
@click.option(
    "--role",
    type=str,
    default=None,
    help="Update the employee's role.",
)
@click.option(
    "--active/--inactive",
    default=None,
    help="Change the employee's active status.",
)
def update_employee(
    employee_id: int,
    name: str | None,
    email: str | None,
    change_password: bool,
    role: str | None,
    active: bool | None,
) -> None:
    """Update an employee's account information."""
    if (
        all(value is None for value in (name, email, role, active))
        and not change_password
    ):
        raise click.UsageError(
            "At least one update option must be provided."
        )

    try:
        with session_factory() as session:
            current_employee = get_current_employee(session)
            require_general_permission(
                current_employee,
                Permission.EMPLOYEE_UPDATE,
            )

            actor_id = current_employee.id_employee

            id_role = None
            password = None

            if role is not None:
                employee_role = get_role_by_name(session, role)

                if employee_role is None:
                    raise ValueError(f"Role '{role}' does not exist.")

                id_role = employee_role.id_role

            if change_password:
                password = click.prompt(
                    "New password",
                    hide_input=True,
                    confirmation_prompt=True,
                )

            employee = service_update_employee(
                session,
                employee_id=employee_id,
                full_name=name,
                email=email,
                password=password,
                id_role=id_role,
                is_active=active,
            )

            employee_name = employee.full_name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    fields = {
        "full_name": name is not None,
        "email": email is not None,
        "id_role": role is not None,
        "is_active": active is not None,
        "password": change_password,
    }

    requested_fields = [field for field, value in fields.items() if value]

    sentry_sdk.logger.info(
        "Employee updated successfully.",
        attributes={
            "action": "employee.updated",
            "actor_id": actor_id,
            "employee_id": employee_id,
            "requested_fields": ", ".join(requested_fields),
        },
    )

    click.echo(f"Employee '{employee_name}' updated successfully.")


@employees.command(name="delete")
@click.argument("employee_id", type=int)
def delete_employee(employee_id: int) -> None:
    """Permanently delete an employee."""
    try:
        with session_factory() as session:
            current_employee = get_current_employee(session)
            require_general_permission(
                current_employee,
                Permission.EMPLOYEE_DELETE,
            )

            actor_id = current_employee.id_employee

            employee = get_employee_by_id(session, employee_id)

            if employee is None:
                raise ValueError(
                    f"Employee with ID {employee_id} does not exist."
                )

            employee_name = employee.full_name

        click.confirm(
            f"Are you sure you want to permanently delete "
            f"employee '{employee_name}' (ID: {employee_id})?",
            abort=True,
        )

        with session_factory() as session:
            service_delete_employee(session, employee_id)

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    sentry_sdk.logger.info(
        "Employee deleted successfully.",
        attributes={
            "action": "employee.deleted",
            "actor_id": actor_id,
            "employee_id": employee_id,
        },
    )

    click.echo(f"Employee '{employee_name}' deleted successfully.")
