"""Define the main CLI entry point and register command groups."""

import os

import click
import sentry_sdk
from dotenv import load_dotenv

from epic_events.cli.auth import auth
from epic_events.cli.contracts import contracts
from epic_events.cli.customers import customers
from epic_events.cli.employees import employees
from epic_events.cli.events import events


@click.group()
def cli():
    """Epic Events command-line interface."""


cli.add_command(auth)
cli.add_command(customers)
cli.add_command(employees)
cli.add_command(contracts)
cli.add_command(events)


if __name__ == "__main__":
    load_dotenv()

    sentry_dsn = os.environ["SENTRY_DSN"]

    sentry_sdk.init(
        dsn=sentry_dsn,
        environment="development",
        data_collection={
            # Information about the application user.
            "user_info": False,
            # Local variable values within functions in the call stack.
            "stack_frame_variables": False,
            # Data associated with database queries.
            "database_query_data": False,
        },
    )

    try:
        cli()
    finally:
        # Allow up to 5 seconds to send pending errors and logs to Sentry
        # before the application exits, even if an exception occurs.
        sentry_sdk.flush(timeout=5)
