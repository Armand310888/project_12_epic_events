"""Define CLI commands for customer management."""

import click

from epic_events.cli.display import display_customers
from epic_events.database import session_factory
from epic_events.security.authorizations import (
    Permission,
    PermissionDeniedError,
    require_general_permission,
)
from epic_events.services.auth_service import get_current_employee
from epic_events.services.customer_service import (
    _UNSET,
    get_customers,
)
from epic_events.services.customer_service import (
    create_customer as service_create_customer,
)
from epic_events.services.customer_service import (
    update_customer as service_update_customer,
)


@click.group()
def customers():
    """Manage customers."""


@customers.command(name="list")
@click.option(
    "--name",
    type=str,
    default=None,
    help="Filter customers by name."
)
@click.option(
    "--id",
    "customer_id",
    type=int,
    default=None,
    help="Filter customers by ID."
)
def list_customers(
    name: str | None,
    customer_id: int | None,
):
    """List customers with optional filters."""
    try:
        with session_factory() as session:
            customers = get_customers(
                session,
                customer_id=customer_id,
                customer_name=name,
            )

            display_customers(customers)

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception


@customers.command(name="create")
def create_customer() -> None:
    """Create a new customer."""
    try:
        with session_factory() as session:
            employee = get_current_employee(session)
            require_general_permission(
                employee,
                Permission.CUSTOMER_CREATE)

    except PermissionDeniedError as exception:
        raise click.ClickException(str(exception)) from exception

    full_name = click.prompt("Full name")
    email = click.prompt("Email")
    phone_number = click.prompt("Phone number")
    company = click.prompt(
        "Company",
        default="",
        show_default=False,
    )
    company = company or None

    try:
        with session_factory() as session:
            customer = service_create_customer(
                session,
                full_name,
                email,
                phone_number,
                company,
            )

            session.commit()

            customer_name = customer.full_name

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    click.echo(f"Customer '{customer_name}' created successfully.")


@customers.command(name="update")
@click.argument("customer_id", type=int)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Update the customer's full name."
)
@click.option(
    "--email",
    type=str,
    default=None,
    help="Update the customer's email."
)
@click.option(
    "--phone-number",
    type=str,
    default=None,
    help="Update the customer's phone number."
)
@click.option(
    "--company",
    type=str,
    default=None,
    help="Update the customer's company."
)
@click.option(
    "--clear-company",
    is_flag=True,
    help="Remove the customer's company.",
)
@click.option(
    "--active/--inactive",
    default=None,
    help="Change the customer's active status."
)
def update_customer(
    customer_id: int,
    clear_company: bool,
    name: str | None,
    email: str | None,
    phone_number: str | None,
    company: str | None,
    active: bool | None,
) -> None:
    """Update the custome's information."""
    if (
        all(
            value is None
            for value in (name, email, phone_number, company, active)
        )
        and not clear_company
    ):
        raise click.UsageError(
            "At least one update option must be provided."
        )

    if company is not None and clear_company:
        raise click.UsageError(
            "Options '--company' and '--clear-company' cannot be combined."
        )

    if clear_company:
        company_value = None
    elif company is None:
        company_value = _UNSET
    else:
        company_value = company

    try:
        with session_factory() as session:
            customer = service_update_customer(
                session,
                customer_id=customer_id,
                full_name=name,
                email=email,
                phone_number=phone_number,
                company=company_value,
                is_active=active,
            )

            customer_name = customer.full_name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    click.echo(f"Customer '{customer_name}' updated successfully.")
