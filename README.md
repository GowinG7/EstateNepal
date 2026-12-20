# Estate Nepal

> A property marketplace and management system for customers, property owners and agents, and administrators in Nepal.

Estate Nepal is built with Django. It provides two separately runnable web portals that share the same domain applications, database, and media files:

- **Public site** for customers and property owners/agents.
- **Admin portal** for administrator sign-in, listing review, and payment verification.

This separation gives each audience its own routes, templates, static assets, settings, and session cookies without duplicating core business data or workflows.

## Contents

- [Project at a glance](#project-at-a-glance)
- [Architecture](#architecture)
- [User roles and main workflows](#user-roles-and-main-workflows)
- [Project structure](#project-structure)
- [Domain application guide](#domain-application-guide)
- [Requirements](#requirements)
- [Local setup](#local-setup)
- [Environment configuration](#environment-configuration)
- [Database setup](#database-setup)
- [Integrations and important limitations](#integrations-and-important-limitations)
- [Tests and quality checks](#tests-and-quality-checks)
- [Production deployment notes](#production-deployment-notes)
- [Project documentation](#project-documentation)

## Project at a glance

| Area | Details |
|---|---|
| Application | Django real-estate marketplace and management system |
| User roles | Customer, owner, agent, administrator |
| Public entry point | `public_site/` |
| Administrator entry point | `admin_portal/` |
| Shared backend | Django domain apps in `apps/` |
| Shared configuration | `config/` |
| Local database | SQLite when `USE_SQLITE=True` |
| Production database | MySQL with `utf8mb4` |
| Public map | Leaflet with OpenStreetMap tiles |
| Payment integration | eSewa Epay; signed callback and server-side status verification |
| Price estimator | Scikit-learn demonstration model trained on synthetic data |
| Detailed requirements | [`docs/SRS.md`](docs/SRS.md) |

## Architecture

The public and administrator portals are separate Django entry points, not separate copies of the application. Both load the shared domain apps and must use the same database. Uploaded images and documents must also be available to both portals.

```mermaid
flowchart LR
    Customer[Customer] --> Public[Public site]
    Partner[Owner or agent] --> Public
    Administrator[Administrator] --> Admin[Admin portal]

    Public --> Domain[Shared Django domain apps]
    Admin --> Domain
    Domain --> Database[(One shared database)]
    Domain --> Media[(Shared media storage)]

    Public -. map tiles .-> OSM[OpenStreetMap]
    Domain -. payment verification .-> ESewa[eSewa Epay]
```

### Request path

1. A portal URL configuration routes the request to a shared app view.
2. The view applies authentication, role checks, validation, and workflow rules.
3. Domain models and services read or update the shared database; uploaded files use `MEDIA_ROOT`.
4. The portal renders its own templates and static assets.

The portals have distinct session and CSRF cookie names. User accounts and business records are shared, but users should expect to sign in separately to each portal.

### Application lifecycle examples

**Property listing**

```mermaid
flowchart LR
    Partner[Owner or agent] --> Submit[Submit listing]
    Submit --> Pending[Pending review]
    Pending --> Review[Administrator reviews]
    Review -->|Approve| Public[Visible on public site]
    Review -->|Reject| Rejected[Rejection reason recorded]
    Partner --> Edit[Edit listing]
    Edit --> Pending
```

Listings must be approved and available before they appear in public property search. Editing an approved listing returns it to review.

**Reservation and payment**

```mermaid
flowchart LR
    Customer --> Reserve[Create reservation]
    Reserve --> Payment[Choose payment method]
    Payment -->|eSewa| Callback[Signed callback]
    Callback --> Verify[Server checks eSewa status API]
    Payment -->|Offline| AdminReview[Administrator verifies payment]
    Verify --> Confirm[Confirm reservation]
    AdminReview --> Confirm
```

The browser redirect alone is not treated as proof of eSewa payment. The application verifies the callback signature and checks the transaction status with eSewa before confirming payment.

## User roles and main workflows

| Role | Main capabilities |
|---|---|
| Customer | Browse and filter approved properties, search by map coordinates and radius, save favorites, compare properties, contact partners, request viewings, make reservations, and view recommendations. |
| Owner | Create and manage owned listings, provide coordinates and supporting files, and respond to customer inquiries and viewing requests. |
| Agent | Use the property-partner listing and inquiry workflows for managed properties. |
| Administrator | Sign in to the separate portal, review and approve/reject listings, and verify offline payment submissions. |

Role checks are enforced in the Django views, not only by hiding links in the interface. An initial administrator can be created with `python manage.py createsuperuser`.

## Project structure

```text
Estate_Nepal/
├── admin_portal/                  # Administrator Django entry point
│   ├── accounts_urls.py           # Admin login/logout/profile routes
│   ├── settings.py                # Admin templates, assets, cookies, secret key
│   ├── urls.py                    # Admin dashboard and Django admin routes
│   ├── manage.py                  # Admin-specific management commands
│   ├── asgi.py
│   ├── wsgi.py
│   ├── static/css/admin.css
│   └── templates/admin/           # Admin login, dashboard, profile, base layout
├── public_site/                   # Customer and owner/agent Django entry point
│   ├── settings.py                # Public templates, assets, cookies, secret key
│   ├── urls.py                    # Public application routes
│   ├── manage.py                  # Public-specific management commands
│   ├── asgi.py
│   ├── wsgi.py
│   ├── static/
│   │   ├── css/site.css
│   │   └── js/coordinate-map.js
│   └── templates/site/            # Public pages grouped by feature
├── apps/                          # Shared domain logic and database models
│   ├── accounts/
│   ├── dashboards/
│   ├── featured_listings/
│   ├── inquiries/
│   ├── notifications/
│   ├── payments/
│   ├── price_prediction/
│   ├── properties/
│   ├── recommendations/
│   ├── reports/
│   ├── reservations/
│   └── search/
├── config/                        # Shared settings, WSGI/ASGI, context processors
├── docs/
│   └── SRS.md                     # Requirements, traceability, architecture, roadmap
├── ml_models/                     # Demonstration dataset, trained model, metrics
├── requirements/
│   ├── base.txt                   # Dependencies common to both portals
│   ├── admin.txt                  # Admin profile (includes base)
│   └── site.txt                   # Public profile (base + estimator packages)
├── .env.example                  # Local development configuration example
├── manage.py                      # Shared/root Django management entry point
└── requirements.txt               # Compatibility entry point for site dependencies
```

### Where to make common changes

Within most domain apps, the key files follow familiar Django conventions:

- `models.py` — persistent entities, relationships, and model-level constraints.
- `views.py` — request handling, access checks, and workflow coordination.
- `forms.py` — user input validation and form presentation, where applicable.
- `urls.py` — public feature routes, where applicable.
- `services.py` — reusable domain or integration logic, where applicable.
- `migrations/` — version-controlled database schema changes.
- `tests.py` — app-level tests.

Portal-specific presentation belongs in that portal's template and static directories. Shared behavior and data belong in `apps/` and `config/`.

## Domain application guide

| App | Responsibility |
|---|---|
| `accounts` | Custom user roles, profiles, registration, login, and account routes. |
| `dashboards` | Public home/customer/owner dashboards and administrator dashboard/review handlers. |
| `properties` | Property, amenity, image, document, favorite, and comparison data; listing forms and workflows; public search and coordinate-radius filtering. |
| `inquiries` | Property inquiries, partner responses, and viewing requests. |
| `reservations` | Customer reservation records and reservation status workflow. |
| `payments` | Payment records, eSewa signing and verification, and payment initiation/callback handling. |
| `recommendations` | Customer preferences and weighted property recommendation scoring. |
| `featured_listings` | Featured-promotion request data and weighted featured-property ranking service. |
| `price_prediction` | Demonstration estimator input validation, model inference, and model-training management command. |
| `notifications` | Notification and audit-log data models. |
| `search` | Currently a scaffold; the active public property search implementation is in `properties`. |
| `reports` | Currently a scaffold; reporting workflows are not yet implemented. |

Some domain capabilities have data models or services without a complete portal workflow. In particular, featured listing requests/ranking are not mounted as a complete public/admin route flow; notification delivery and reporting interfaces are also not implemented.

## Requirements

- Python 3.13 (the current development environment)
- pip and Python virtual-environment support
- MySQL Community Server for a MySQL-backed deployment
- Optional internet access for OpenStreetMap tiles and eSewa sandbox requests

The dependency profiles are intentionally split:

- `requirements/base.txt` — Django, environment configuration, MySQL driver, and image processing.
- `requirements/admin.txt` — common dependencies for an admin-only install.
- `requirements/site.txt` — common dependencies plus NumPy, Pandas, scikit-learn, and joblib for price estimation.
- Root `requirements.txt` — compatibility include for `requirements/site.txt`.

## Local setup

The following PowerShell commands create a combined development environment from the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements/site.txt

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}

python manage.py migrate
python manage.py train_price_model
python manage.py createsuperuser
```

The example environment selects SQLite for local development. Keep an existing `.env` when updating the project; review `.env.example` and copy only settings you need rather than overwriting local secrets.

### Run the portals

Open two terminals, activate the virtual environment in each, and run from the repository root:

```powershell
# Terminal 1: customer and owner/agent site
python -m public_site.manage runserver 127.0.0.1:8000

# Terminal 2: administrator portal
python -m admin_portal.manage runserver 127.0.0.1:8001
```

| Portal | Local URL |
|---|---|
| Public site | <http://127.0.0.1:8000/> |
| Admin sign-in | <http://127.0.0.1:8001/accounts/login/> |
| Django admin site | <http://127.0.0.1:8001/system-admin/> |

The public `/dashboard/admin/` route hands administrators off to the configured admin portal URL. Configure `PUBLIC_SITE_URL` and `ADMIN_SITE_URL` if the portals use different hostnames or ports.

## Environment configuration

The root `config/settings.py` loads `.env`. Important settings include:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Shared/default development key. Set portal-specific keys for deployment. |
| `PUBLIC_DJANGO_SECRET_KEY` | Public portal signing key; defaults to `DJANGO_SECRET_KEY`. |
| `ADMIN_DJANGO_SECRET_KEY` | Admin portal signing key; defaults to `DJANGO_SECRET_KEY`. |
| `DEBUG` | Django debug mode; must be disabled in production. |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames. |
| `USE_SQLITE` | `True` uses the local SQLite database; `False` uses MySQL settings. |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT` | MySQL connection settings. |
| `PUBLIC_SITE_URL`, `ADMIN_SITE_URL` | Portal base URLs used for handoff and links. |
| `MEDIA_ROOT` | Shared directory for uploaded property images, documents, profiles, and receipts. |
| `ESEWA_PRODUCT_CODE`, `ESEWA_SECRET_KEY`, `ESEWA_ENVIRONMENT` | eSewa product, signing secret, and sandbox/production mode. |

Never commit `.env` or production credentials. `.env` is ignored by Git; treat `.env.example` as local-development configuration, not as a production secrets template.

## Database setup

Both portals must connect to the **same database**. Apply schema migrations once per environment from the repository root:

```powershell
python manage.py migrate
```

For MySQL, create a database and configure the connection:

```sql
CREATE DATABASE estate_nepal
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
```

In `.env`, set `USE_SQLITE=False` and populate `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, and `MYSQL_PORT`. Do not run independent migrations against separate databases for the two portals.

## Integrations and important limitations

### Property maps and coordinate search

Owners and agents can set listing coordinates on the map or enter latitude/longitude. Customers can choose a search point by entering coordinates, clicking the map, or using browser location, then select a radius. Search filters eligible listings and orders nearby results by calculated distance. Browser geolocation requires the user's permission, and OpenStreetMap tiles require internet access.

### eSewa payments

The payment integration supports the eSewa Epay form and transaction-status API. Configure sandbox values in `.env`, for example:

```text
ESEWA_PRODUCT_CODE=EPAYTEST
ESEWA_SECRET_KEY=<your-sandbox-secret>
ESEWA_ENVIRONMENT=sandbox
```

Use the official merchant secret for the selected environment; do not copy credentials into source code or commit them. Payment completion requires callback signature validation and a successful server-side status check. See the [official eSewa Epay documentation](https://developer.esewa.com.np/pages/Epay).

### Price estimator

The estimator is a demonstration feature. Its training command uses a synthetic dataset, and the resulting estimate is not a real Nepalese property valuation. The application labels the model and its metrics accordingly. Retrain or generate its artifacts with:

```powershell
python manage.py train_price_model
```

## Tests and quality checks

Run the app tests and check each portal's Django configuration from the repository root:

```powershell
python manage.py test
python -m public_site.manage check
python -m admin_portal.manage check
python manage.py makemigrations --check --dry-run
```

When changing a model, create a migration and include it in the same change:

```powershell
python manage.py makemigrations
python manage.py migrate
```

## Production deployment notes

These are separate Django deployments over shared data, not independent data systems:

1. Configure distinct strong `PUBLIC_DJANGO_SECRET_KEY` and `ADMIN_DJANGO_SECRET_KEY` values.
2. Set `DEBUG=False` and configure allowed hosts, HTTPS, and Django's production security settings for the hosting environment.
3. Point both portals at the same MySQL database.
4. Ensure both deployments can read and write the same media storage. For multiple hosts, use a shared mounted volume or implement shared object storage.
5. Apply migrations once as part of the release process.
6. Collect static files separately for each portal because each has its own `STATIC_ROOT`:

   ```powershell
   python -m public_site.manage collectstatic --noinput
   python -m admin_portal.manage collectstatic --noinput
   ```

7. Keep payment secrets and database credentials in the deployment's secret manager or environment, not in the repository.

The Django development server is for local development only. Production hosting requires a production WSGI/ASGI server and appropriately configured static/media delivery.

## Project documentation

- [`docs/SRS.md`](docs/SRS.md) — proposal traceability, requirements, use cases, business rules, ER model, and implementation roadmap.
- [`requirements/`](requirements/) — dependency profiles.
- [Django deployment checklist](https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/) — production hardening guidance.
