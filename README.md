# Stagepass - Event Booking & Management System

[![Launch Live Application](https://img.shields.io/badge/LAUNCH_LIVE_APPLICATION-2563EB?style=for-the-badge&logo=vercel&logoColor=white)](https://stagepass-byshweta.vercel.app/)
[![GitHub](https://img.shields.io/badge/GitHub-Source_Code-black?style=for-the-badge)](https://github.com/shweta-1512/Stagepass)

## Technology Stack

- Frontend: React.js, JavaScript, Vite, CSS
- Backend: Python, Django, Django REST Framework
- Database: PostgreSQL, Neon
- Authentication: JWT, Email Verification
- Payments: Simulated Payments, Razorpay Test Mode
- API Documentation: Swagger, OpenAPI, Postman
- Deployment: Vercel
- Version Control: Git and GitHub

## Key Features

- User registration and email verification
- Secure login and password reset
- Event discovery, search and filters
- Saved events
- Ticket booking and cancellation
- PDF tickets with QR verification
- Booking and payment history
- Admin dashboard
- Event and user management
- Organizer management
- Customer support inbox
- Automated email notifications
- Simulated and test-mode payments


A React single-page application served by Django REST Framework and backed by PostgreSQL. The sample catalogue contains fictional Bengaluru events. Prices use INR and dates use India Standard Time.

![Event catalogue](screenshots/home.jpg)

## Run locally

Install Python 3.13, Node.js 24 with npm and PostgreSQL. Start PostgreSQL. From this directory in PowerShell, use a local PostgreSQL account that can create a database. If a DBA already created stagepass, skip createdb and use the database owner's username.

```powershell
$env:PGHOST = "127.0.0.1"
$env:PGPORT = "5432"
$env:PGUSER = "postgres"
$env:PGDATABASE = "stagepass"
$env:PGPASSWORD = Read-Host "Local PostgreSQL password" -MaskInput
createdb stagepass
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
npm ci
npm run build
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py shell -c "exec(open('seed.py').read())"
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver
```

Use PowerShell 7 for -MaskInput. On macOS or Linux, export the same PG variables and use .venv/bin/python. Run npm run build after JSX changes. The seed script leaves matching event titles unchanged. Change expired dates in Manage events.

Open [Stagepass](http://127.0.0.1:8000/). Register using a unique email and the code from the newest local .mail file, select an event and confirm the quantity. Check My bookings, cancel before the start and open Booking history. Log out and sign in using the superuser account to view staff links. Create a category before creating the first event in an empty database. Deactivate an event by clearing Active. This stops new sales and preserves existing reservations.

## Implementation

- frontend/main.jsx handles hash routes and uses Fetch against the same origin. Search and filters run on the loaded catalogue. The API also accepts search, category ID and date query parameters.
- core/urls.py defines the serializers, permissions, viewsets and routes. core/models.py defines the database constraints. See [ER diagram](ER.md), [PostgreSQL application tables](schema.sql) and core/migrations. Django migrations also create auth_user and the permission tables.
- JWT login returns an access and refresh pair. Only the 30-minute access token is kept in sessionStorage. Logout clears the local token. Expiry requires a new login. A copied access token can remain valid until expiry. The app exposes no refresh route.
- Only staff can manage categories or view all customers and bookings. Staff use GET /api/bookings/?all=1. Customers can retrieve only their own bookings.
- Booking locks the event row inside a transaction before checking availability and calculating the decimal total. Event edits and cancellation use the same lock. Availability equals capacity minus the sum of confirmed quantities. Booking totals stay fixed after price changes. Event details show the current schedule.
- Sample photos load from images.unsplash.com. Favourites stay on the device.

## Contact, payments and organizers

Contact submits a message to the staff Support inbox. Staff can mark a message resolved or click its email address to open a mail client. No automatic email goes out.

At checkout choose simulated Success or Failure, or Razorpay test checkout when configured. Success creates a booking and a simulated receipt in one transaction. Failure records a reference without reserving tickets. Payments shows personal transaction history. Cancelling changes a successful payment to refunded. Older bookings have no payment record. No real funds or card information are involved.

Register a second account. As admin open Users and select Make organizer. Use Manage events and Edit to assign an event. Sign in as that member to use Organizer events and Event bookings. New organizer events belong to their creator. Organizers can manage assigned events and see their reservations without access to the staff inbox, other events' private bookings or the user directory. Removing the role unassigns the events.

For upgrades run python manage.py migrate and npm run build, restart Django and refresh the browser.

## API and tests

Open [Swagger UI](http://127.0.0.1:8000/docs/) or [OpenAPI](openapi.yaml). POST username and password to /api/login/ and paste access into Swagger's Bearer authorization field. All API paths end with a slash.

Run these against a development database. Django tests need permission to create a temporary database. The Postman collection creates a new account and a cancelled booking on the first upcoming event, which must have at least one seat.

```powershell
.\.venv\Scripts\python manage.py test
.\.venv\Scripts\python manage.py spectacular --validate --file openapi.yaml

```

Import [the collection](Stagepass.postman_collection.json) into Postman, set base to your API URL without a trailing slash and set email to a new address. First send Request email code individually. Set code to the received six digits, then run Upcoming events through Repeat cancellation within ten minutes. See [browser captures](screenshots/).

## Deployment and version control

This local setup uses DEBUG=1 and generates a development signing key. For deployment set DEBUG=0, SECRET_KEY to a private random value and HOSTS to a comma-separated allowlist. Use a restricted database role, HTTPS, a production application server and a static file service after collectstatic. Configure rate limiting and logging before exposing authentication publicly. Keep credentials outside Git.

The source code is maintained in an independent public GitHub repository. Keep all production credentials outside version control.

## Email, tickets and test payments

- For existing checkouts install requirements.txt again, run migrations and rebuild the UI. Local settings can be placed in .env using .env.example. Restart after configuration changes.
- With DEBUG=1 and no email credentials, open the newest .log file in .mail privately. It contains the code. Never publish this folder. Verification codes expire after ten minutes and allow five attempts. Wait one minute before requesting a replacement. Registration requires a unique address. Forgot password uses a separate code for an existing account.
- For delivery set RESEND_API_KEY and DEFAULT_FROM_EMAIL with a verified sender, or configure EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL for SMTP. Production disables local email files. Without a provider the code endpoint returns 503. Registration, reset, booking and cancellation notifications run synchronously without retries.
- My bookings opens each active ticket. Download PDF ticket includes a signed QR link. Scanning reveals the event, date, ticket count and status without personal data. The QR verifies status and does not enforce one-time entry. A localhost link works on the host machine only. Use PUBLIC_URL with the public HTTPS domain for phone scans.
- Razorpay requires RAZORPAY_KEY_ID starting with rzp_test_ and RAZORPAY_KEY_SECRET. Use automatic capture in the test account. Orders use integer paise. Verification checks the signature and captured payment before booking. Cancellation requests a test refund. Reconcile interrupted checkout and pending refunds in the test dashboard. No webhooks or live charges are enabled. The service remains a demo with simulated booking enabled.


## Live Deployment

Stagepass is deployed using Vercel with a Neon PostgreSQL database.

- Hosting: Vercel
- Database: Neon PostgreSQL
- Production configuration: Environment variables
- Payments: Demo and test mode only

Live Application: https://stagepass-byshweta.vercel.app/

## Application Screenshots

<details>
<summary><b>Public Pages</b></summary>

| Explore Events | Saved Events |
|---|---|
| ![Events](screenshots/live/events.png) | ![Saved](screenshots/live/saved-events.png) |

| About Stagepass | Contact Us |
|---|---|
| ![About](screenshots/live/about.png) | ![Contact](screenshots/live/contact.png) |

</details>

<details>
<summary><b>Authentication</b></summary>

![Login](screenshots/live/login.png)

</details>

<details>
<summary><b>User Account & Booking</b></summary>

| Account Overview | My Bookings |
|---|---|
| ![Account](screenshots/live/account-overview.png) | ![Bookings](screenshots/live/my-bookings.png) |

| Booking History | Test Payments |
|---|---|
| ![History](screenshots/live/booking-history.png) | ![Payments](screenshots/live/payments.png) |

</details>

<details>
<summary><b>Admin Management</b></summary>

![Admin Dashboard](screenshots/live/admin-dashboard.png)

| Manage Events | All Bookings |
|---|---|
| ![Events](screenshots/live/admin-events.png) | ![Bookings](screenshots/live/admin-bookings.png) |

| Registered Users | Support Inbox |
|---|---|
| ![Users](screenshots/live/admin-users.png) | ![Support](screenshots/live/admin-support.png) |

</details>

<details>
<summary><b>Automated Email Notifications</b></summary>

| Welcome Email | Password Reset Code | Reset Successful |
|---|---|---|
| <img src="screenshots/live/email-welcome.png" width="240"> | <img src="screenshots/live/email-reset-code.png" width="240"> | <img src="screenshots/live/email-reset-success.png" width="240"> |

</details>

---

## Developer

**Shweta Mulage**

Associate Software Engineer | Full Stack Developer

GitHub: https://github.com/shweta-1512

