"""Define CLI commands for event management."""

from datetime import datetime

import click

from epic_events.cli.display import display_events
from epic_events.database import session_factory
from epic_events.security.authorizations import (
    Permission,
    PermissionDeniedError,
    require_general_permission,
)
from epic_events.services.auth_service import get_current_employee
from epic_events.services.event_service import (
    _UNSET,
    assign_support_employee_to_event,
    get_events,
)
from epic_events.services.event_service import (
    create_event as service_create_event,
)
from epic_events.services.event_service import (
    update_event as service_update_event,
)


@click.group()
def events():
    """Manage events."""


@events.command(name="list")
@click.option(
    "--unassigned",
    is_flag=True,
    help="Show only events with no support employee."
)
@click.option(
    "--mine",
    type=bool,
    is_flag=True,
    help="Show only events assigned to the current employee."
)
@click.option(
    "--upcoming",
    is_flag=True,
    help="Show only upcoming events."
)
@click.option(
    "--past",
    is_flag=True,
    help="Show only past events."
)
@click.option(
    "--contract-id",
    type=int,
    default=None,
    help="Filter events by contract ID."
)
@click.option(
    "--customer",
    type=str,
    default=None,
    help="Filter events by customer name."
)
@click.option(
    "--support-employee",
    type=str,
    default=None,
    help="Filter events by support employee name"
)
def list_events(
    unassigned: bool,
    mine: bool,
    upcoming: bool,
    past: bool,
    contract_id: int | None,
    customer: str | None,
    support_employee: str | None,
) -> None:
    """List events with optional filters."""
    try:
        with session_factory() as session:
            events_list = get_events(
                session,
                unassigned=unassigned,
                upcoming=upcoming,
                past=past,
                contract_id=contract_id,
                customer_name=customer,
                support_employee_name=support_employee,
                mine=mine,
            )

            display_events(events_list)

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception


@events.command(name="create")
def create_event() -> None:
    """Create a new event."""
    try:
        with session_factory() as session:
            employee = get_current_employee(session)
            require_general_permission(
                employee,
                Permission.EVENT_CREATE,
            )

    except PermissionDeniedError as exception:
        raise click.ClickException(str(exception)) from exception

    name = click.prompt("Name")

    start_datetime = click.prompt(
        "Start datetime",
        type=click.DateTime(
            formats=["%Y-%m-%d %H:%M"]
        ),
    )

    end_datetime = click.prompt(
        "End datetime",
        type=click.DateTime(
            formats=["%Y-%m-%d %H:%M"]
        ),
    )
    location = click.prompt("Location")

    attendees_count = click.prompt(
        "Attendees count",
        type=int,
    )

    notes = click.prompt(
        "Notes",
        default="",
        show_default=False,
    )

    notes = notes.strip() or None

    id_contract = click.prompt(
        "ID contract",
        type=int,
    )

    try:
        with session_factory() as session:
            event = service_create_event(
                session,
                name,
                start_datetime,
                end_datetime,
                location,
                attendees_count,
                id_contract,
                notes
            )

            event_name = event.name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    click.echo(f"Event '{event_name}' created successfully.")


@events.command(name="update")
@click.argument("event_id", type=int)
@click.option(
    "--name",
    type=str,
    default=None,
    help="Update the event's name.",
)
@click.option(
    "--start-datetime",
    type=click.DateTime(formats=["%Y-%m-%d %H:%M"]),
    default=None,
    help="Update the event's start datetime (YYYY-MM-DD HH:MM).",
)
@click.option(
    "--end-datetime",
    type=click.DateTime(formats=["%Y-%m-%d %H:%M"]),
    default=None,
    help="Update the event's end datetime (YYYY-MM-DD HH:MM).",
)
@click.option(
    "--location",
    type=str,
    default=None,
    help="Update the event's location.",
)
@click.option(
    "--attendees-count",
    type=int,
    default=None,
    help="Update the event's number of attendees.",
)
@click.option(
    "--notes",
    type=str,
    default=None,
    help="Update the event's notes.",
)
@click.option(
    "--clear-notes",
    is_flag=True,
    help="Remove the event's notes.",
)
def update_event(
    event_id: int,
    name: str | None,
    start_datetime: datetime | None,
    end_datetime: datetime | None,
    location: str | None,
    attendees_count: int | None,
    notes: str | None,
    clear_notes: bool,
) -> None:
    """Update an event's information."""
    if (
        all(
            value is None
            for value in (
                name,
                start_datetime,
                end_datetime,
                location,
                attendees_count,
                notes,
            )
        )
        and not clear_notes
    ):
        raise click.UsageError(
            "At least one update option must be provided."
        )

    if notes is not None and clear_notes:
        raise click.UsageError(
            "Options '--notes' and '--clear-notes' cannot be combined."
        )

    if clear_notes:
        notes_value = None
    elif notes is None:
        notes_value = _UNSET
    else:
        notes_value = notes

    try:
        with session_factory() as session:
            event = service_update_event(
                session,
                event_id=event_id,
                name=name,
                start_datetime=start_datetime,
                end_datetime=end_datetime,
                location=location,
                attendees_count=attendees_count,
                notes=notes_value,
            )

            event_name = event.name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    click.echo(f"Event '{event_name}' updated successfully.")


@events.command(name="assign-support")
@click.argument("event_id", type=int)
@click.argument("support_id", type=int)
def assign_support(
    event_id: int,
    support_id: int,
) -> None:
    """Assign a support employee to an event."""
    try:
        with session_factory() as session:
            event = assign_support_employee_to_event(
                session,
                event_id=event_id,
                id_support_employee=support_id,
            )

            event_name = event.name

            session.commit()

    except (ValueError, TypeError, PermissionDeniedError) as exception:
        raise click.ClickException(str(exception)) from exception

    click.echo(
        f"Support employee #{support_id} successfully assigned "
        f"to event '{event_name}'."
    )
