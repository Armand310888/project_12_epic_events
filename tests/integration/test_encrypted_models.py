"""Integration tests for encrypted model attributes and blind indexes."""

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from epic_events.models import Customer, Employee
from epic_events.security.encryption import (
    compute_email_index,
    decrypt_text,
)


@pytest.mark.parametrize(
    "fixture_name, query, values",
    [
        (
            "sample_employee",
            "SELECT full_name, email FROM employee "
            "WHERE id_employee = :id",
            {
                "full_name": "Jean Dupont",
                "email": "jean@example.com",
            },
        ),
        (
            "sample_customer",
            "SELECT full_name, email, phone_number, company "
            "FROM customer WHERE id_customer = :id",
            {
                "full_name": "Marie Martin",
                "email": "marie@example.com",
                "phone_number": "0612345678",
                "company": "Example Company",
            },
        ),
        (
            "sample_event",
            "SELECT name, location, notes FROM event "
            "WHERE id_event = :id",
            {
                "name": "Annual Conference",
                "location": "Paris",
                "notes": "Confidential event information",
            },
        ),
    ],
    ids=["employee", "customer", "event"],
)
def test_encrypted_attributes(
    db_session,
    request,
    fixture_name,
    query,
    values,
):
    """Verify encrypted storage and transparent ORM decryption."""
    resource = request.getfixturevalue(fixture_name)

    for field, value in values.items():
        setattr(resource, field, value)

    db_session.flush()

    resource_id = getattr(
        resource,
        fixture_name.replace("sample_", "id_"),
    )

    row = db_session.execute(
        text(query),
        {"id": resource_id},
    ).mappings().one()

    for field, value in values.items():
        assert isinstance(row[field], bytes)
        assert row[field] != value.encode("utf-8")
        assert decrypt_text(row[field]) == value

    db_session.refresh(resource)

    for field, value in values.items():
        assert getattr(resource, field) == value


@pytest.mark.parametrize(
    "fixture_name",
    ["sample_employee", "sample_customer"],
)
def test_email_index_synchronization(
    db_session,
    request,
    fixture_name,
):
    """Verify that email blind indexes are stored and updated."""
    resource = request.getfixturevalue(fixture_name)
    model = type(resource)

    db_session.refresh(resource)

    old_email = resource.email
    old_index = resource.email_index

    assert old_index == compute_email_index(old_email)

    new_email = "updated@example.com"
    resource.email = new_email

    db_session.flush()
    db_session.refresh(resource)

    assert resource.email == new_email
    assert resource.email_index == compute_email_index(new_email)
    assert resource.email_index != old_index

    statement = select(model).where(
        model.email_index == compute_email_index(new_email)
    )

    assert db_session.scalar(statement) is resource


@pytest.mark.parametrize(
    "fixture_name",
    ["sample_employee", "sample_customer"],
)
def test_email_index_uniqueness(
    db_session,
    request,
    fixture_name,
):
    """Verify database rejection of duplicate email blind indexes."""
    resource = request.getfixturevalue(fixture_name)

    duplicate_email = resource.email.upper()

    if isinstance(resource, Employee):
        duplicate = Employee(
            full_name="Duplicate Employee",
            email=duplicate_email,
            password_hash="test-password-hash",
            id_role=resource.id_role,
        )
    else:
        duplicate = Customer(
            full_name="Duplicate Customer",
            email=duplicate_email,
            phone_number="0612345678",
            id_sales_employee=resource.id_sales_employee,
        )

    with pytest.raises(IntegrityError, match="Duplicate entry"), db_session.begin_nested():
        db_session.add(duplicate)
        db_session.flush()


def test_nullable_encrypted_attributes(
    db_session,
    sample_customer,
    sample_event,
):
    """Verify that nullable encrypted attributes preserve SQL NULL."""
    sample_customer.company = None
    sample_event.notes = None

    db_session.flush()

    company = db_session.execute(
        text(
            "SELECT company FROM customer "
            "WHERE id_customer = :id"
        ),
        {"id": sample_customer.id_customer},
    ).scalar_one()

    notes = db_session.execute(
        text(
            "SELECT notes FROM event "
            "WHERE id_event = :id"
        ),
        {"id": sample_event.id_event},
    ).scalar_one()

    assert company is None
    assert notes is None

    db_session.refresh(sample_customer)
    db_session.refresh(sample_event)

    assert sample_customer.company is None
    assert sample_event.notes is None
