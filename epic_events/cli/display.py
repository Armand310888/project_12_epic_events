"""Provide Rich-based formatting and display utilities for the CLI."""

from rich.console import Console
from rich.table import Table

from epic_events.models import Contract, Customer, Employee, Event

console = Console()


def display_customers(customers: list[Customer]) -> None:
    """Display customers in a formatted table."""
    if not customers:
        console.print("No customers found.")
        return

    table = Table(
        title="Customers",
        show_lines=True,
    )
    table.add_column("ID", overflow="fold")
    table.add_column("Name", overflow="fold")
    table.add_column("Email", overflow="fold")
    table.add_column("Phone number", overflow="fold")
    table.add_column("Company", overflow="fold")
    table.add_column("Status", overflow="fold")
    table.add_column("Creation datetime", overflow="fold")
    table.add_column("Last update datetime", overflow="fold")
    table.add_column("Sales employee", overflow="fold")

    for customer in customers:
        table.add_row(
            str(customer.id_customer),
            customer.full_name,
            f"[blue underline]{customer.email}[/blue underline]",
            customer.phone_number,
            customer.company or "-",
            "[green]Active[/green]"
            if customer.is_active else "[red]Inactive[/red]",
            str(customer.creation_datetime),
            str(customer.last_update_datetime),
            f"{customer.sales_employee.full_name} "
            f"(#{customer.sales_employee.id_employee})",
        )

    console.print(table)


def display_contracts(contracts: list[Contract]) -> None:
    """Display contracts in a formatted table."""
    if not contracts:
        console.print("No contracts found.")
        return

    table = Table(
        title="Contracts",
        show_lines=True,
    )
    table.add_column("ID", overflow="fold")
    table.add_column("Customer", overflow="fold")
    table.add_column("Company", overflow="fold")
    table.add_column("Is signed", overflow="fold")
    table.add_column("Amount", overflow="fold")
    table.add_column("Outstanding balance", overflow="fold")
    table.add_column("Creation datetime", overflow="fold")
    table.add_column("Sales employee", overflow="fold")

    for contract in contracts:
        table.add_row(
            str(contract.id_contract),
            contract.customer.full_name,
            contract.customer.company or "-",
            "[green]Yes[/green]" if contract.is_signed else "[red]No[/red]",
            str(contract.total_amount),
            str(contract.outstanding_balance),
            str(contract.creation_datetime),
            f"{contract.customer.sales_employee.full_name} "
            f"(#{contract.customer.sales_employee.id_employee})",
        )

    console.print(table)


def display_events(events: list[Event]) -> None:
    """Display events in a formatted table."""
    if not events:
        console.print("No events found.")
        return

    table = Table(
        title="Events",
        show_lines=True,
    )
    table.add_column("ID", overflow="fold")
    table.add_column("Name", overflow="fold")
    table.add_column("Start datetime", overflow="fold")
    table.add_column("End datetime", overflow="fold")
    table.add_column("Location", overflow="fold")
    table.add_column("Attendees count", overflow="fold")
    table.add_column("Notes", overflow="fold")
    table.add_column("ID Contract", overflow="fold")
    table.add_column("Customer", overflow="fold")
    table.add_column("Support employee", overflow="fold")

    for event in events:
        table.add_row(
            str(event.id_event),
            event.name,
            str(event.start_datetime),
            str(event.end_datetime),
            event.location,
            str(event.attendees_count),
            event.notes or "-",
            str(event.id_contract),
            f"{event.contract.customer.full_name} "
            f"(#{event.contract.customer.id_customer})\n"
            f"{event.contract.customer.phone_number}\n"
            f"[blue underline]{event.contract.customer.email}[/blue underline]\n"
            f"[italic]{event.contract.customer.company or '-'}[/italic]",
            f"{event.support_employee.full_name}"
            f"(#{event.support_employee.id_employee})"
            if event.support_employee is not None else "-",
        )

    console.print(table)


def display_employees(employees: list[Employee]) -> None:
    """Display employees in a formatted table"""
    if not employees:
        console.print("No employees found.")
        return

    table = Table(
        title="Employees",
        show_lines=True,
    )
    table.add_column("ID", overflow="fold")
    table.add_column("Name", overflow="fold")
    table.add_column("Email", overflow="fold")
    table.add_column("Role", overflow="fold")
    table.add_column("Status", overflow="fold")

    for employee in employees:
        table.add_row(
            str(employee.id_employee),
            employee.full_name,
            f"[blue underline]{employee.email}[/blue underline]",
            employee.role.name,
            "[green]Active[/green]"
            if employee.is_active else "[red]Inactive[/red]",
        )

    console.print(table)
