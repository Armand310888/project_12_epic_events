# Epic Events

Epic Events is a command-line CRM developed for the OpenClassrooms Python Developer training program (Project 12). It allows sales, management and support employees to manage customers, contracts and events through authenticated, role-based access.

## Features and permissions

All active, authenticated employees with a recognized role can view and filter customers, contracts and events. Other permissions depend on the employee's role and, where applicable, resource ownership.

| Operation                                 | Management | Sales                           | Support         |
| ----------------------------------------- | ---------- | ------------------------------- | --------------- |
| List, create, update and delete employees | Yes        | —                               | —               |
| Create customers                          | —          | Yes (automatically assigned)    | —               |
| Update customers                          | —          | Own customers                   | —               |
| Create contracts                          | Yes        | —                               | —               |
| Update contracts                          | All        | Own customers' contracts        | —               |
| Create events                             | —          | Own customers' signed contracts | —               |
| Assign support employees to events        | Yes        | —                               | —               |
| Update event details                      | —          | —                               | Assigned events |

Employees with customer or event assignments cannot be deleted. Customers can be deactivated rather than deleted. Only management can change the customer associated with a contract.

## Technology and architecture

- Python 3.12, Click and Rich for the CLI.
- MySQL and SQLAlchemy ORM, using PyMySQL and parameterized queries.
- Argon2id for password hashing; PyJWT for signed authentication tokens.
- Sentry for error monitoring and business event logging.
- pytest and Coverage.py for automated testing.
- Cryptography (Fernet) for authenticated data encryption and HMAC-SHA256 for email blind indexing.

```text
epic_events/
    cli/          # Commands, presentation and transaction management
    models/       # ORM models, relationships and encrypted column types
    security/     # Encryption, blind indexing, passwords, JWTs, token storage and authorization
    services/     # Business rules and input validation
    database.py   # Database connection and session configuration
scripts/          # SQL schema generation and initial manager creation
tests/            # Unit and integration tests
```

Services enforce business rules and permissions independently of the CLI. The CLI commits successful write transactions; SQL constraints provide an additional layer of data integrity.

## Installation

### 1. Prerequisites and dependencies

Before installing the application, ensure that the following prerequisites
are met:

- Python 3.12.
- MySQL Server 8.0.16 or later, with InnoDB as the default storage engine.
- MySQL Workbench (recommended for database setup and administration).
- Windows (PowerShell) or Linux, including WSL (Bash).
- A Sentry project configured for Python.

The application was initially tested on both native Windows (PowerShell) and Linux (WSL), using Python 3.12.

Following the introduction of application-level encryption, the complete automated test suite and authentication workflow were successfully validated under WSL.

If Git is installed, clone the GitHub repository and move into the project directory:

```bash
git clone https://github.com/Armand310888/project_12_epic_events.git
cd project_12_epic_events
```

Alternatively, download and extract the repository as a ZIP archive, then open a terminal in the extracted project root.

Create and activate a virtual environment using the commands for your operating system.

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If `py` is not available, use `python -m venv .venv` after checking that `python --version` reports Python 3.12. If PowerShell blocks activation, consult the [Python virtual environment documentation](https://docs.python.org/3.12/library/venv.html).

**Linux / WSL (Bash):**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

On either platform, install the dependencies:

```bash
python -m pip install -r requirements.txt
```

The remaining instructions use `python` from the activated virtual environment. Run all terminal commands from the project root, and reactivate the virtual environment when opening a new terminal.

### 2. Configure environment variables

A configuration template (`.env.example`) is provided at the root of
the repository.

If you do not already have a `.env` file, create one by copying the template:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**Linux / WSL (Bash):**

```bash
cp .env.example .env
```

Open the `.env` file and fill in the required configuration values
for your environment.

The `.env` file contains sensitive information and must never be
committed to Git. Only the configuration template (`.env.example`),
without actual credentials or secrets, should be tracked.

| Variable                       | Description                      |
| ------------------------------ | -------------------------------- |
| `EPIC_EVENTS_DB_HOST`          | MySQL hostname or IP address     |
| `EPIC_EVENTS_DB_PORT`          | MySQL TCP port (usually 3306)    |
| `EPIC_EVENTS_DB_NAME`          | Application database name        |
| `EPIC_EVENTS_DB_USERNAME`      | Application database account     |
| `EPIC_EVENTS_DB_PASSWORD`      | Application database password    |
| `EPIC_EVENTS_TEST_DB_NAME`     | Test database name               |
| `EPIC_EVENTS_TEST_DB_USERNAME` | Test database account            |
| `EPIC_EVENTS_TEST_DB_PASSWORD` | Test database password           |
| `EPIC_EVENTS_JWT_SECRET_KEY`   | Secret key used to sign JWTs     |
| `SENTRY_DSN`                   | DSN of the Sentry Python project |
| `EPIC_EVENTS_ENCRYPTION_KEY`  | Fernet key used to encrypt sensitive data |
| `EPIC_EVENTS_EMAIL_INDEX_KEY` | HMAC-SHA256 key used for email blind indexing |

#### MySQL host and port

Open MySQL Workbench and check the connection settings of your
MySQL server. The Hostname and Port fields indicate the server
address and TCP port.

The default MySQL port is `3306`. You can confirm the configured
port by executing the following SQL statement in MySQL Workbench:

```sql
SHOW VARIABLES LIKE 'port';
```

The database host depends on your environment:

- If MySQL Server and the application run on the same operating system
  (Windows or Linux), use `127.0.0.1`.
- If MySQL Server runs on Windows and the application runs in WSL2
  with NAT networking, retrieve the Windows host IP address by
  running the following command from your WSL terminal:

  ```bash
  ip route show default | awk '{print $3}'
  ```

- If MySQL Server runs on Windows and WSL2 uses mirrored networking,
  use `127.0.0.1`.
- If MySQL Server runs on a remote machine, use its hostname
  or IP address.

Ensure that MySQL is running and accessible from the environment
where the application runs. If necessary, consult the official
[MySQL connection troubleshooting guide](https://dev.mysql.com/doc/refman/8.4/en/problems-connecting.html)
or [WSL networking documentation](https://learn.microsoft.com/en-us/windows/wsl/networking).

Example configuration for a local MySQL server:

```dotenv
EPIC_EVENTS_DB_HOST=127.0.0.1
EPIC_EVENTS_DB_PORT=3306
```

Both the application and test databases use the same MySQL host
and port.

#### Database names and credentials

Choose the database names, MySQL usernames and passwords before
proceeding to the database setup section.

The recommended configuration is:

```dotenv
EPIC_EVENTS_DB_NAME=epic_events
EPIC_EVENTS_DB_USERNAME=epic_events_app
EPIC_EVENTS_DB_PASSWORD=<your_application_database_password>

EPIC_EVENTS_TEST_DB_NAME=epic_events_test
EPIC_EVENTS_TEST_DB_USERNAME=epic_events_test_app
EPIC_EVENTS_TEST_DB_PASSWORD=<your_test_database_password>
```

Database names and MySQL usernames can be freely chosen, provided
they are valid MySQL identifiers or account names and match the values
used during database setup. For simplicity, use lowercase letters,
digits and underscores for these names. Replace all password placeholders
with actual passwords, and do not include the angle brackets.

The following rules must be respected:

- Use distinct names for the application and test databases.
- Use dedicated MySQL accounts for each database.
- Choose strong, distinct passwords for both accounts.
- Never use the MySQL root account to run the application or tests.

The databases, accounts and associated privileges will be created
in the next section.

#### JWT secret key

Generate a cryptographically secure secret key by running:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into the `.env` file:

```dotenv
EPIC_EVENTS_JWT_SECRET_KEY=<generated_secret_key>
```

Keep this key confidential. Changing it invalidates previously
issued authentication tokens.

#### Data encryption and email blind indexing keys

Generate a Fernet encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Generate a separate 32-byte key for HMAC-SHA256 email blind indexing:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated values into the `.env` file:

```dotenv
EPIC_EVENTS_ENCRYPTION_KEY=<generated_fernet_key>
EPIC_EVENTS_EMAIL_INDEX_KEY=<generated_hmac_key>
```

These keys must be generated independently and must not be reused
as JWT signing keys.

Keep both keys confidential and retain secure backups separately
from database backups.

Losing the encryption key prevents existing encrypted data from
being decrypted. Changing the email index key without rebuilding
the existing blind indexes prevents reliable email lookups and
uniqueness checks.

All application instances accessing the same database must use
the same encryption and email index keys.

#### Sentry configuration

1. Create an account on https://sentry.io/.
2. Create a project using the Python platform.
3. Enable error monitoring and logging.
4. Open the project settings.
5. Navigate to Client Keys (DSN).
6. Copy the project's DSN into the `.env` file:

   ```dotenv
   SENTRY_DSN=<your_project_dsn>
   ```

The DSN identifies the Sentry project to which the application
sends its errors and logs.

### 3. Generate the schema and configure the databases

#### Generate the SQL schema

With the virtual environment activated and `.env` configured, generate the MySQL schema from the SQLAlchemy ORM models:

```bash
python -m scripts.generate_schema
```

This command creates or overwrites `scripts/schema.sql`. The ORM models are the source of truth. The generated SQL file is provided in the repository and must be regenerated whenever the models change.

The generator does not connect to MySQL or modify existing tables.

#### Create the databases

Connect to MySQL with an administrator account using MySQL Workbench,
and open a new SQL query tab.

Create two separate databases using the names previously defined in
`EPIC_EVENTS_DB_NAME` and `EPIC_EVENTS_TEST_DB_NAME`.

For example, using the recommended database names:

```sql
CREATE DATABASE epic_events CHARACTER SET utf8mb4;
CREATE DATABASE epic_events_test CHARACTER SET utf8mb4;
```

If you have chosen different database names, replace `epic_events`
and `epic_events_test` accordingly in all subsequent SQL statements.

The schema uses the server's default storage engine. To confirm that
InnoDB is the default, execute:

```sql
SHOW VARIABLES LIKE 'default_storage_engine';
```

#### Import the SQL schema

Import the generated SQL schema into both empty databases using MySQL Workbench:

1. Connect to MySQL with an administrator account.
2. Open `scripts/schema.sql` using File > Open SQL Script.
3. In the Schemas panel, select the application database as the default schema.
4. Execute the entire SQL script.
5. Select the test database as the default schema and execute the same script again.

Both databases must have an identical structure.
The generated SQL file does not specify a target database,
allowing it to be reused for both environments. This procedure is intended
for fresh databases; the generator does not provide schema migrations
for existing installations.

#### Create MySQL accounts and grant privileges

Create two dedicated MySQL accounts: one for the application and
one for the integration tests.

Using MySQL Workbench, connect with an administrator account,
open a new SQL query tab and execute the following statements.

Replace the example database names, usernames and passwords with
the values previously defined in your `.env` file.

The following example assumes that the application and MySQL Server
run on the same operating system. In MySQL account names, `localhost`
identifies the authorized client host, not the database server address.
If necessary, replace it in every account and grant statement with
the appropriate client host, particularly when using WSL or a remote
MySQL server.

```sql
CREATE USER 'epic_events_app'@'localhost'
IDENTIFIED BY 'REPLACE_APP_PASSWORD';

CREATE USER 'epic_events_test_app'@'localhost'
IDENTIFIED BY 'REPLACE_TEST_PASSWORD';

GRANT SELECT ON epic_events.`role`
TO 'epic_events_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE ON epic_events.employee
TO 'epic_events_app'@'localhost';

GRANT SELECT, INSERT, UPDATE ON epic_events.customer
TO 'epic_events_app'@'localhost';

GRANT SELECT, INSERT, UPDATE ON epic_events.contract
TO 'epic_events_app'@'localhost';

GRANT SELECT, INSERT, UPDATE ON epic_events.event
TO 'epic_events_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE ON epic_events_test.*
TO 'epic_events_test_app'@'localhost';
```

These permissions follow the principle of least privilege:
each account is granted only the database access required
for its intended purpose.

Do not use the MySQL administrator account to run the application
or its tests.

Keep the test database tables empty, as the test fixtures create their
own data, including roles.

#### Verify application database connectivity

From the project root, with the virtual environment activated,
run:

```bash
python -m epic_events.database
```

If the application successfully connects to MySQL, the following
message is displayed:

```text
Connection successful!
```

This check verifies the application database connection, not every
account privilege. Test database connectivity is checked when running
the integration tests.

### 4. Initialize the application

#### Initialize roles

Using the MySQL administrator account in MySQL Workbench, insert the
three roles into the application database only. Replace `epic_events`
with the name configured in `EPIC_EVENTS_DB_NAME` if necessary:

```sql
USE epic_events;
INSERT INTO `role` (name) VALUES ('management'), ('sales'), ('support');
```

#### Create the initial management employee

The first management employee must be created using the
initialization script, since employee creation through the CLI
requires management permissions.

From the project root, with the virtual environment activated
and the application database configured, run:

```bash
python -m scripts.create_initial_manager
```

The script prompts for the employee's full name, email address,
password and password confirmation.

Passwords must contain 10–128 characters, including an uppercase
letter, a lowercase letter, a digit and a special character.

Password input is hidden. Employee information is validated
before being stored in the database.

The password is hashed using Argon2id, personal information is
automatically encrypted using Fernet, and the email blind index
is generated using HMAC-SHA256.

The script refuses to create an employee if a management employee
already exists.

The initial management employee can now log in and create
the remaining employees through the CLI.

This script is intended for trusted administrators during
application setup only.

Do not repeat this initialization in the test database.

## Usage

Run the CLI from the repository root with the virtual environment activated:

```bash
python -m epic_events.cli.main --help
```

For convenience, define a temporary command shortcut for the
current terminal session (optional).

**Windows (PowerShell):**

```powershell
function epic {
    python -m epic_events.cli.main @args
}
```

**Linux / WSL (Bash):**

```bash
alias epic='python -m epic_events.cli.main'
```

The examples below use this shortcut. If you choose not to define it,
replace `epic` with `python -m epic_events.cli.main` in each command:

```bash
epic auth login
epic auth whoami
```

The shortcut is only available during the current terminal session
and must be redefined when opening a new terminal.

Make sure you are in the project root directory and that the
virtual environment is activated.

Login prompts for an email address and a password. The JWT is stored locally in a user-specific application data directory determined by platformdirs and expires eight hours after issuance. On POSIX systems, directory and file permissions are restricted to the owner (700 and 600 respectively). See the token storage limitations below. Use `epic auth logout` to end the local session before switching employees.

### Command reference

| Command                                     | Arguments / available options                                                                                 |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `auth login`                                | Interactive                                                                                                   |
| `auth logout`                               | —                                                                                                             |
| `auth whoami`                               | —                                                                                                             |
| `employees create`                          | Interactive                                                                                                   |
| `employees list`                            | `--name`, `--role`                                                                                            |
| `employees update EMPLOYEE_ID`              | `--name`, `--email`, `--role`, `--change-password`, `--active` / `--inactive`                                 |
| `employees delete EMPLOYEE_ID`              | Confirmation required                                                                                         |
| `customers create`                          | Interactive                                                                                                   |
| `customers list`                            | `--name`, `--id`                                                                                              |
| `customers update CUSTOMER_ID`              | `--name`, `--email`, `--phone-number`, `--company`, `--clear-company`, `--active` / `--inactive`              |
| `contracts create`                          | Interactive                                                                                                   |
| `contracts list`                            | `--customer`, `--company`, `--unsigned`, `--unpaid`                                                           |
| `contracts update CONTRACT_ID`              | `--total-amount`, `--outstanding-balance`, `--signed` / `--unsigned`, `--customer-id`                         |
| `events create`                             | Interactive                                                                                                   |
| `events list`                               | `--unassigned`, `--mine`, `--upcoming`, `--past`, `--contract-id`, `--customer`, `--support-employee`         |
| `events update EVENT_ID`                    | `--name`, `--start-datetime`, `--end-datetime`, `--location`, `--attendees-count`, `--notes`, `--clear-notes` |
| `events assign-support EVENT_ID SUPPORT_ID` | Event and support employee IDs                                                                                |

Use `epic <group> <command> --help` for detailed syntax, or run `epic --help` to list the available command groups. Update commands require at least one update option. Enter monetary amounts with a decimal point (e.g. `1500.50`) and event dates in `YYYY-MM-DD HH:MM` format.

### Example workflow

1. Management creates sales and support employees.
2. Sales creates a customer (`epic customers create`).
3. Management creates a contract for that customer (`epic contracts create`).
4. Management or the responsible sales employee marks it as signed (`epic contracts update 1 --signed`).
5. The responsible sales employee creates an event (`epic events create`).
6. Management lists unassigned events and assigns support (`epic events list --unassigned`, `epic events assign-support 1 3`).
7. Support lists and updates assigned events (`epic events list --mine`, `epic events update 1 --notes "Venue confirmed"`).

Log out and log in as the appropriate employee at each role change. Replace the example IDs with actual database IDs.

## Tests and coverage

From the project root, with the virtual environment activated, both databases configured as described above and the JWT, encryption and email index keys configured in `.env`, run:

```bash
python -m pytest
```

Integration tests use a separate MySQL database, configured through the `EPIC_EVENTS_TEST_DB_NAME` environment variable, and roll back
test transactions.

Dedicated encryption tests verify cryptographic operations, encrypted storage in MySQL, transparent ORM decryption, blind index synchronization, email uniqueness constraints and preservation of nullable attributes.

Keep its tables empty before running the test suite. The test database must be different from the application database to prevent accidental modification or deletion of application data.

To run the tests and collect coverage data:

```bash
coverage run -m pytest
```

Use the collected data to display reports for different scopes and generate the HTML report:

```bash
coverage report -m
coverage report --omit="*/cli/*"
coverage report --include="*/services/*"
coverage html
```

The three text reports cover the entire application, the application excluding the CLI, and the services package (including validators),
respectively. They do not rerun the tests.

Open `htmlcov/index.html` in a web browser for the detailed report. Coverage.py is configured to measure only the `epic_events` package.

Last recorded statement coverage: **61.44% overall, 97.49% excluding the CLI package and 98.86% for services
and validators**.

The custom SQLAlchemy encryption types achieve 100% statement coverage, while the cryptographic utilities achieve 94.12%.

Automated tests focus on business logic, security, database integrity, encrypted data storage and input conversion.
The CLI is primarily tested manually.

## Logging and monitoring

The Sentry SDK is initialized at CLI startup in the `development` environment. Unhandled runtime exceptions are captured automatically. Successful employee creation, update and deletion, as well as contract signatures, are logged after the corresponding database transaction commits.

Business logs use structured attributes, including the action, actor ID and affected resource ID. Employee update logs include the names of requested fields, not their values. Pending logs are flushed on CLI exit. The configuration restricts collection of user information, local variables and SQL query data.

## Sensitive data protection

Sensitive personal and event-related information is encrypted at the application level before being stored in MySQL.

The implementation uses Fernet authenticated symmetric encryption through the Cryptography library.

### Encrypted attributes

| Model | Encrypted attributes |
| ----- | -------------------- |
| Employee | Full name, email |
| Customer | Full name, email, phone number, company |
| Event | Name, location, notes |

Encryption and decryption are handled transparently by custom SQLAlchemy types (`EncryptedString` and `EncryptedText`), using the `TypeDecorator` mechanism.

Encrypted values are stored in binary columns (`BLOB` or `MEDIUMBLOB`) rather than plaintext character columns.

### Email blind indexing

Fernet encryption is non-deterministic: encrypting the same plaintext multiple times produces different ciphertexts.

To preserve email lookups and uniqueness constraints, employee and customer email addresses are associated with deterministic blind indexes computed using HMAC-SHA256.

Email addresses are normalized using `strip()` and `casefold()` before index computation, ensuring case-insensitive email lookups and uniqueness checks.
Blind indexes are stored in `BINARY(32)` columns protected by database-level `UNIQUE` constraints.

SQLAlchemy attribute validators automatically synchronize blind indexes whenever email addresses are assigned or updated through the ORM.

### Search functionality

Exact email lookups are performed directly in MySQL using blind indexes.

Partial text searches on encrypted attributes are performed in Python after automatic decryption by SQLAlchemy.

Filters involving unencrypted attributes are still applied at the database level before retrieving the results.

### Encryption scope

Encryption is selectively applied according to data sensitivity, disclosure risks and the operational requirements of the application.

Directly identifying personal information and potentially confidential event-related information are encrypted.

Identifiers, relationships, timestamps, status fields and financial amounts remain unencrypted to preserve relational integrity, filtering, numerical comparisons and SQL constraints.

Creation and modification timestamps remain unencrypted because their sensitivity primarily arises from their association with identifiable individuals. Encrypting these fields would introduce additional technical constraints for a limited security benefit within the scope of this application.

Unencrypted contextual and financial information may nevertheless remain confidential and is protected through database access restrictions and application-level authorization.

Passwords remain protected by Argon2id hashing rather than reversible encryption.

### Verify encrypted storage

To inspect encrypted data directly in MySQL Workbench, execute the following query after creating the initial
management employee:

```sql
SELECT
    id_employee,
    CAST(full_name AS CHAR) AS encrypted_full_name,
    CAST(email AS CHAR) AS encrypted_email,
    HEX(email_index) AS email_index
FROM employee;
```

The full name and email address are stored as Fernet tokens, while the email blind index is represented as a 64-character
hexadecimal value.

The original personal information is not stored in plaintext.

To run the dedicated encryption integration tests:

```bash
python -m pytest tests/integration/test_encrypted_models.py -v
```

These tests verify encrypted storage, transparent ORM decryption, blind index synchronization, database-level email uniqueness and preservation of nullable attributes.

## Known limitations and future improvements

This educational project uses a local CLI rather than a trusted client-server architecture. The following limitations are acknowledged:

- Local JWT storage provides basic protection through a user-specific directory and restrictive file permissions on POSIX systems. Further security improvements are needed, particularly to ensure consistent protection across operating systems.

- Users with access to local JWT secrets or database credentials can bypass application-level authorization. Centralized authentication and database access would provide a stronger security boundary; token revocation and login rate limiting are not implemented.

- Some unexpected `ValueError` or `TypeError` exceptions may be treated as user errors. A dedicated application exception hierarchy would improve monitoring. Startup imports are not monitored, and Sentry may still receive sensitive data in exception messages or CLI arguments.

- Contract signatures can be revoked without a dedicated audit log. Reassigning contracts, changing employee roles or disabling assigned employees can create business inconsistencies. Protection against removing the last active manager is not implemented.

- Business logs are emitted by the CLI after commit and are not transactional with database writes. Concurrent local sessions can affect audit attribution.

- Rich may interpret markup in user-supplied text; automated end-to-end CLI testing and literal rendering of business data are future improvements.

- Application-level encryption protects sensitive fields against database disclosure when the cryptographic keys remain secret. Users with access to both the database and local encryption keys can decrypt stored information.

- Cryptographic keys are stored in local environment variables. Centralized secret management and automated key rotation are not implemented.

- Blind indexes reveal equality between normalized email addresses computed using the same key. They do not support partial text searches.

- Partial searches on encrypted attributes require application-side filtering, which increases memory usage and may introduce additional database queries. Python case-insensitive matching does not exactly reproduce MySQL collation rules.

- Direct SQL writes bypass automatic encryption and blind index synchronization. Bulk ORM operations may also bypass attribute validators. Writes to encrypted attributes should therefore use standard ORM instance assignments.

- The schema generator does not provide migrations for existing databases. Migrating an existing plaintext database requires a dedicated data encryption and schema migration procedure.

These trade-offs keep the implementation within the educational scope. Use fictional data for demonstrations, and do not deploy the application as a production CRM without addressing its security and operational limitations.
