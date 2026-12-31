# Delivery Management System

Delivery Management System is a RESTful delivery operations API built with FastAPI. It manages users, senders, recipients, couriers, delivery zones, parcels, delivery proofs, and parcel tracking history.

The API uses JWT authentication, role-based access control, SQLAlchemy, Pydantic, PostgreSQL, and Alembic migrations. It exposes interactive Swagger and ReDoc documentation and includes an in-memory SQLite test environment.

## UML Class Diagram

```mermaid
classDiagram
 direction TB

 class Person {
  <<abstract>>
  -UUID id
  -String lastName
  -String firstName
  -String phoneNumber
  +updateIdentity(lastName: String, firstName: String) void
  +updatePhoneNumber(phoneNumber: String) void
 }

 class Sender {
  -String email
  -String address
  +createDeliveryRequest(recipient: Recipient, description: String, weight: Decimal, destinationCity: String, zone: DeliveryZone, priority: ParcelPriority) Parcel
  +getParcels() List~Parcel~
  +trackParcel(trackingNumber: String) Parcel
 }

 class Recipient {
  -String email
  -String address
  +getParcelStatus(trackingNumber: String) ParcelStatus
  +getTrackingHistory(trackingNumber: String) List~DeliveryHistory~
 }

 class Courier {
  -String vehicle
  +getAssignedParcels() List~Parcel~
  +updateParcelStatus(parcel: Parcel, newStatus: ParcelStatus, comment: String) void
  +belongsTo(zone: DeliveryZone) Boolean
 }

 class LogisticsManager {
  +getDeliveryRequests() List~Parcel~
  +assignParcel(parcel: Parcel, courier: Courier) void
  +addParcel(parcel: Parcel) void
  +updateParcel(parcel: Parcel) void
  +deleteParcel(parcel: Parcel) void
  +addSender(sender: Sender) void
  +updateSender(sender: Sender) void
  +deleteSender(sender: Sender) void
  +manageCouriers() void
  +manageDeliveryZones() void
  +getDeliveryHistory(parcel: Parcel) List~DeliveryHistory~
 }

 class DeliveryZone {
  -UUID id
  -String name
  -String postalCode
  +addCourier(courier: Courier) void
  +removeCourier(courier: Courier) void
  +containsCourier(courier: Courier) Boolean
 }

 class Parcel {
  -UUID id
  -String trackingNumber
  -String description
  -Decimal weight
  -ParcelStatus status
  -ParcelPriority priority
  -String destinationCity
  -String deliveryProofPath
  -DateTime createdAt
  +assignCourier(courier: Courier) void
  +changeStatus(newStatus: ParcelStatus, comment: String) void
  +addDeliveryProof(path: String) void
  +isCourierInDeliveryZone(courier: Courier) Boolean
  +getHistory() List~DeliveryHistory~
 }

 class DeliveryHistory {
  -UUID id
  -ParcelStatus status
  -DateTime changedAt
  -String comment
  +getEventDescription() String
 }

 class ParcelStatus {
  <<enumeration>>
  CREATED
  COLLECTED
  STORED
  IN_TRANSIT
  OUT_FOR_DELIVERY
  DELIVERED
 }

 class ParcelPriority {
  <<enumeration>>
  LOW
  NORMAL
  HIGH
  URGENT
 }

 class SortDirection {
  <<enumeration>>
  ASCENDING
  DESCENDING
 }

 class ParcelSearchCriteria {
  -String keyword
  -ParcelStatus status
  -String zoneName
  -String destinationCity
  -ParcelPriority priority
  -String sortField
  -SortDirection sortDirection
  -Integer page
  -Integer pageSize
  +validate() Boolean
 }

 class ParcelPage {
  -List~Parcel~ items
  -Integer page
  -Integer pageSize
  -Long totalItems
  -Integer totalPages
  +isEmpty() Boolean
  +hasNextPage() Boolean
 }

 class DeliveryManagementService {
  <<service>>
  +createParcel(sender: Sender, recipient: Recipient, zone: DeliveryZone, description: String, weight: Decimal, destinationCity: String, priority: ParcelPriority) Parcel
  +assignCourier(parcel: Parcel, courier: Courier) void
  +changeParcelStatus(parcel: Parcel, status: ParcelStatus, comment: String) void
  +recordDeliveryProof(parcel: Parcel, path: String) void
 }

 class SearchService {
  <<service>>
  +searchParcels(keyword: String) List~Parcel~
  +searchSenders(keyword: String) List~Sender~
  +searchCouriers(keyword: String) List~Courier~
  +filterParcels(criteria: ParcelSearchCriteria) ParcelPage
  +sortParcels(criteria: ParcelSearchCriteria) List~Parcel~
  +paginateParcels(criteria: ParcelSearchCriteria) ParcelPage
 }

 class SupportChatbot {
  <<service>>
  +answer(question: String) String
  +answerTrackingQuestion(question: String, trackingNumber: String) String
  +getParcelStatus(trackingNumber: String) ParcelStatus
  +getTrackingHistory(trackingNumber: String) List~DeliveryHistory~
 }

 Person <|-- Sender
 Person <|-- Recipient
 Person <|-- Courier
 Person <|-- LogisticsManager

 Sender "1" --> "0..*" Parcel : sends
 Recipient "1" --> "0..*" Parcel : receives
 DeliveryZone "1" --> "0..*" Courier : assigned to
 DeliveryZone "1" --> "0..*" Parcel : delivery zone
 Courier "0..1" --> "0..*" Parcel : handles
 Parcel "1" *-- "1..*" DeliveryHistory : history

 Parcel ..> ParcelStatus : uses
 Parcel ..> ParcelPriority : uses
 DeliveryHistory ..> ParcelStatus : records
 ParcelSearchCriteria ..> ParcelStatus : filters by
 ParcelSearchCriteria ..> ParcelPriority : filters by
 ParcelSearchCriteria ..> SortDirection : uses
 DeliveryManagementService ..> Parcel : manages
 DeliveryManagementService ..> DeliveryZone : validates zone
 DeliveryManagementService ..> Courier : assigns
 SearchService ..> Parcel : searches
 SearchService ..> Sender : searches
 SearchService ..> Courier : searches
 SearchService ..> ParcelSearchCriteria : uses
 SearchService ..> ParcelPage : returns
 SupportChatbot ..> Parcel : retrieves tracking information
 SupportChatbot ..> DeliveryHistory : retrieves history
 Sender ..> SupportChatbot : interacts with
 Recipient ..> SupportChatbot : interacts with
 LogisticsManager ..> DeliveryManagementService : uses
 LogisticsManager ..> SearchService : uses
 Courier ..> DeliveryManagementService : updates parcel status through
```

## Features

- User registration and login with JWT bearer tokens
- Three roles:
  - `GESTIONNAIRE` - logistics manager
  - `LIVREUR` - courier
  - `CLIENT_EXPEDITEUR` - sender/client
- Client, recipient, courier, and delivery-zone CRUD operations
- Parcel creation with automatic tracking numbers
- Parcel filtering, searching, sorting, and pagination
- Zone-aware courier assignment
- Controlled parcel status transitions
- Delivery proof uploads for JPEG, PNG, and PDF files
- Per-parcel tracking history
- Public, unauthenticated parcel status lookup
- Password hashing and account activation checks
- Database constraints and Alembic schema migrations

## Technology Stack

| Area | Technology |
|---|---|
| Web framework | FastAPI |
| ASGI server | Uvicorn |
| Database ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| Test database | SQLite in memory |
| Validation | Pydantic 2.x and Pydantic Settings |
| Migrations | Alembic |
| Authentication | JWT with PyJWT |
| Password hashing | pwdlib |
| Testing | pytest, FastAPI TestClient |
| API documentation | Swagger UI and ReDoc |

## Architecture

The project uses a modular, repository-service-router structure:

- **Routers** define HTTP endpoints and role dependencies.
- **Services** implement business rules and coordinate database operations.
- **Repositories** perform reusable SQLAlchemy queries.
- **Models** define database entities and relationships.
- **Schemas** validate request data and format response data.
- **Core modules** provide configuration, security, exceptions, and shared dependencies.

```text
app/
├── api/v1/             API router composition
├── common/             Shared repositories, schemas, pagination, dependencies
├── core/               Settings, security, and application exceptions
├── db/                 SQLAlchemy base, models, sessions, and initialization
├── modules/
│   ├── auth/           User accounts and authentication
│   ├── clients/        Sending-client profiles
│   ├── recipients/     Parcel recipients
│   ├── couriers/       Courier profiles and accounts
│   ├── zones/          Delivery zones
│   ├── parcels/        Parcel lifecycle and delivery proofs
│   ├── tracking/       Tracking-event history
│   ├── public/         Public parcel status lookup
│   └── chatbot/        Placeholder module
└── main.py             FastAPI application entry point
```

A domain class diagram is available in [docs/class-diagram.md](docs/class-diagram.md).

## Data Model

The database contains the following main entities:

- `User` - login credentials, role, and active status
- `Client` - sender profile linked to a client user
- `Recipient` - destination person or organization
- `Courier` - courier profile, assigned zone, and linked user
- `Zone` - geographic/delivery zone
- `Parcel` - shipment, sender, recipient, zone, courier, status, priority, and proof
- `TrackingEvent` - an immutable history entry for parcel status changes

Important relationships and constraints:

- A client or courier can have at most one linked user account.
- A parcel must have a sender, recipient, and delivery zone.
- A parcel can be assigned to at most one courier.
- A courier must belong to the same zone as the parcel.
- A positive parcel weight is enforced.
- Delivered parcels must have a delivery proof path.
- Parcel deletion cascades to tracking events.
- Foreign-key deletion rules protect sender, recipient, zone, and courier relationships.

The database schema is managed with the migrations in [alembic/versions/](alembic/versions/).

## Roles and Permissions

| Capability | Manager | Courier | Sending client |
|---|:---:|:---:|:---:|
| Register a new account | - | - | yes |
| Log in and view own account | yes | yes | yes |
| Manage clients | yes | no | no |
| Create recipients | yes | no | yes |
| Manage recipients | yes | no | no |
| Manage couriers and zones | yes | no | no |
| Create parcels | yes | no | yes |
| View parcels outside own scope | yes | no | no |
| View an assigned parcel | yes | yes | no |
| View own sent parcels | yes | no | yes |
| Assign or reassign couriers | yes | no | no |
| Update parcel status | yes | assigned parcels only | no |
| Upload delivery proof | yes | assigned parcels only | no |
| View tracking history | role/parcel scope | assigned parcels only | own parcels only |
| Public parcel status lookup | yes | yes | yes |

Sending clients are registered as `CLIENT_EXPEDITEUR` accounts. Public registration does not accept a role, so users cannot escalate their own privileges.

## Parcel Lifecycle

Every parcel starts with the `created` status and follows the allowed transitions below:

```text
created
  -> collected
       -> in_storage
            -> in_transit
                 -> out_for_delivery
                      -> delivered
                 <- in_storage
       <- in_transit
  ...
```

Additional lifecycle rules:

- `collected`, `out_for_delivery`, and `delivered` require a courier assignment.
- A courier can move only parcels assigned to them.
- Managers can update statuses for all parcels.
- Delivery proof must be uploaded while the parcel is `out_for_delivery`.
- A delivered parcel cannot be reassigned or moved back to another status.

Supported statuses:

`created`, `collected`, `in_storage`, `in_transit`, `out_for_delivery`, `delivered`

Supported priorities:

`low`, `medium`, `high`, `urgent`

## API Overview

All protected endpoints use the prefix `/api/v1` and a bearer token:

```http
Authorization: Bearer <access_token>
```

### Authentication

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | Public | Register a sending-client account |
| `POST` | `/api/v1/auth/login` | Public | Obtain a JWT access token |
| `GET` | `/api/v1/auth/me` | Authenticated | Get the current user |

Login uses form fields `username` and `password`; `username` is the user's email.

### Clients

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/clients` | Create a client |
| `GET` | `/api/v1/clients` | List/search clients |
| `GET` | `/api/v1/clients/{client_id}` | Get a client |
| `PATCH` | `/api/v1/clients/{client_id}` | Update a client |
| `DELETE` | `/api/v1/clients/{client_id}` | Delete a client |

### Recipients

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/recipients` | Create a recipient |
| `GET` | `/api/v1/recipients` | List/search recipients |
| `GET` | `/api/v1/recipients/{recipient_id}` | Get a recipient |
| `PATCH` | `/api/v1/recipients/{recipient_id}` | Update a recipient |
| `DELETE` | `/api/v1/recipients/{recipient_id}` | Delete a recipient |

Recipient creation is available to managers and sending clients.

### Couriers

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/couriers` | Create a courier and courier login |
| `GET` | `/api/v1/couriers` | List/search couriers |
| `GET` | `/api/v1/couriers/{courier_id}` | Get a courier |
| `PATCH` | `/api/v1/couriers/{courier_id}` | Update a courier |
| `DELETE` | `/api/v1/couriers/{courier_id}` | Delete a courier |

Courier management is restricted to managers.

### Zones

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/zones` | Create a zone |
| `GET` | `/api/v1/zones` | List/search zones |
| `GET` | `/api/v1/zones/{zone_id}` | Get a zone |
| `PATCH` | `/api/v1/zones/{zone_id}` | Update a zone |
| `DELETE` | `/api/v1/zones/{zone_id}` | Delete a zone |

Zone management is restricted to managers.

### Parcels

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/parcels` | Create a parcel |
| `GET` | `/api/v1/parcels` | List/filter/sort/paginate parcels |
| `GET` | `/api/v1/parcels/{parcel_id}` | Get one parcel |
| `GET` | `/api/v1/parcels/by-tracking/{tracking_number}` | Get by tracking number |
| `PATCH` | `/api/v1/parcels/{parcel_id}` | Update parcel details |
| `PATCH` | `/api/v1/parcels/{parcel_id}/assign-courier` | Assign a courier |
| `PATCH` | `/api/v1/parcels/{parcel_id}/status` | Change parcel status |
| `POST` | `/api/v1/parcels/{parcel_id}/proof` | Upload a delivery proof |

Parcel listing supports these query parameters:

- `skip` - number of items to skip; default `0`
- `limit` - page size; default `20`, maximum `100`
- `keyword` - matches tracking number, description, or destination city
- `status`
- `zone_id`
- `destination_city`
- `priority`
- `sort_by` - `created_at`, `tracking_number`, `weight`, `status`, `destination_city`, or `priority`
- `sort_order` - `asc` or `desc`

Delivery proof uploads accept:

- `image/jpeg` - saved as `.jpg`
- `image/png` - saved as `.png`
- `application/pdf` - saved as `.pdf`

Uploads are limited to 5 MB and are stored under `storage/delivery_proofs/`.

### Tracking

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/tracking/{tracking_number}` | Get history by tracking number |
| `GET` | `/api/v1/tracking/parcel/{parcel_id}` | Get history by parcel ID |

### Public Tracking

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/public/colis/{parcel_id}/statut` | Return a limited public parcel status |

The public response contains only status, last update time, and destination city. It does not expose sender, recipient, courier, or tracking-event history.

## Configuration

Create a `.env` file in the repository root:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:your-password@localhost:5432/delivery_management
JWT_SECRET_KEY=replace-with-a-long-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
```

Configuration is loaded through Pydantic Settings. `DATABASE_URL`, `JWT_SECRET_KEY`, and `JWT_ALGORITHM` are required; `ACCESS_TOKEN_EXPIRE_MINUTES` defaults to `15`.

Never commit `.env`, database credentials, or generated secrets. The repository ignores `.env` and database files.

## Installation

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

This repository does not currently include `requirements.txt` or a dependency manifest. Install the packages used by the application:

```powershell
python -m pip install --upgrade pip
python -m pip install fastapi "uvicorn[standard]" sqlalchemy "psycopg[binary]" pydantic pydantic-settings "pydantic[email]" PyJWT pwdlib alembic python-multipart pytest httpx
```

### 3. Create the PostgreSQL database

Create a PostgreSQL database named `delivery_management`, then set `DATABASE_URL` in `.env`.

### 4. Apply migrations

```powershell
alembic upgrade head
```

To generate a migration after model changes:

```powershell
alembic revision --autogenerate -m "describe the change"
```

### 5. Start the API

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Health/root: `http://127.0.0.1:8000/`

The root endpoint requires authentication.

## Create a Manager Account

The registration endpoint creates client accounts only. Create an initial manager account with:

```powershell
python scripts/create_manager.py
```

The script prompts for an email and password, requires at least eight password characters, and refuses duplicate email addresses.

Courier accounts are created by managers through `POST /api/v1/couriers`; the courier creation payload includes an initial password.

## Example Workflow

1. Start PostgreSQL and apply Alembic migrations.
2. Create a manager account with `scripts/create_manager.py`.
3. Log in as the manager to receive a JWT.
4. Create a delivery zone.
5. Create a courier in that zone.
6. Register a sender account or create client data.
7. Create a recipient.
8. Create a parcel and assign the sender automatically for client accounts.
9. Assign a courier from the parcel's zone.
10. Move the parcel through valid status transitions.
11. Upload the delivery proof while it is out for delivery.
12. Mark the parcel delivered.
13. Use the public endpoint or tracking endpoints to view status and history.

## Running Tests

The test suite uses an SQLite in-memory database and replaces the application database dependency for each test client.

```powershell
pytest
```

For verbose output:

```powershell
pytest -v
```

The tests cover:

- Public registration and role escalation prevention
- Login, password validation, inactive accounts, and duplicate email
- JWT authentication
- Manager-only endpoint access
- Client and courier parcel ownership
- Parcel visibility and status updates
- Public tracking response data

## Error Responses

Application errors are returned as JSON:

```json
{
  "detail": "Error message"
}
```

Common status codes:

| Status | Meaning |
|---|---|
| `400` | General application error |
| `401` | Missing, invalid, expired, or inactive authentication |
| `403` | Authenticated but not authorized |
| `404` | Resource not found |
| `409` | Conflict, such as duplicate email |
| `422` | Validation or business-rule violation |

## Production Notes

- Replace the example JWT secret with a cryptographically secure random value.
- Use HTTPS and appropriate CORS/origin configuration before exposing the API publicly.
- Configure PostgreSQL credentials securely and do not commit them.
- Back up PostgreSQL and the `storage/delivery_proofs/` directory.
- Use persistent object storage for delivery proofs in distributed deployments.
- Add rate limiting and login throttling for public-facing authentication.
- Run migrations before starting a new application deployment.
- Keep test secrets separate from production settings.

## Known Project State

The `app/modules/chatbot/` directory currently contains placeholder module files and is not included in the API router.
