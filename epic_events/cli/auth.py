"""Define CLI commands for employee authentication and logout."""

import click

from epic_events.database import session_factory
from epic_events.services.auth_service import (
    AlreadyAuthenticatedError,
    get_current_employee,
    login_employee,
    logout_employee,
)


@click.group()
def auth():
    """Manage employee authentication."""


@auth.command(name="login")
def login():
    """
    Authenticate an employee using their email and password.

    Prompt for credentials without displaying the password.
    """
    with session_factory() as session:
        employee = get_current_employee(session)

        if employee is not None:
            raise click.ClickException(
                "You are already logged in. "
                "Please log out before starting a new session."
            )

    email = click.prompt("Email")
    password = click.prompt(
        "Password",
        hide_input=True,
    )

    try:
        with session_factory() as session:
            employee = login_employee(
                session,
                email,
                password,
            )

            if employee is not None:
                employee_name = employee.full_name

    except AlreadyAuthenticatedError as exception:
        raise click.ClickException(str(exception)) from exception

    if employee is None:
        raise click.ClickException("Invalid email or password.")

    click.echo(f"Welcome, {employee_name}!")


@auth.command(name="logout")
def logout():
    """Log out the current employee."""
    result = logout_employee()
    if result is False:
        click.echo("No active session to log out.")
    else:
        click.echo("Successfully logged out.")


@auth.command(name="whoami")
def whoami() -> None:
    """Display the currently authenticated employee."""
    with session_factory() as session:
        current_employee = get_current_employee(session)

        if current_employee is None:
            raise click.ClickException(
                "No active session. Please log in first."
            )

        employee_id = current_employee.id_employee
        full_name = current_employee.full_name
        email = current_employee.email
        role_name = current_employee.role.name

    click.echo(f"Employee ID: {employee_id}")
    click.echo(f"Full name: {full_name}")
    click.echo(f"Email: {email}")
    click.echo(f"Role: {role_name}")
