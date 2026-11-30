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
            "user_info": False,
            "stack_frame_variables": False,
            "database_query_data": False,
        },
    )

    try:
        cli()
    finally:
        sentry_sdk.flush(timeout=5)
