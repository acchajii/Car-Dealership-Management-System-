# DriveHub — Car Dealership Management System

A student-friendly full-stack dealership website built with **Python Flask, MySQL, HTML, CSS and JavaScript**.

## Features
- Customer registration and login; role-based Admin and Staff login
- Responsive home page, car catalogue, search and category filter
- Vehicle detail pages with specifications and image
- Test-drive requests before purchase; customers can see their requests
- Checkout with **NetBanking** or **Card** selection and printable receipt
- Admin/staff dashboard: total cars sold, revenue, estimated gross profit, available inventory, recent orders and day-wise sales
- Admin-only add-car and inventory status management
- Admin/staff test-drive request management

> **Important payment note:** Payment is simulated for an academic project. No bank is contacted and no real card/bank details are collected. For real payments, integrate a PCI-compliant payment gateway (for example, Razorpay/Stripe) on a server and never store card numbers or CVVs.

## Requirements
- Python 3.10+
- MySQL Server 8+
- A web browser

## Setup (Windows / macOS / Linux)

1. Unzip the project and open a terminal in the `drivehub_dealership` folder.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate
   # macOS/Linux: source venv/bin/activate
   ```
3. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Start MySQL. Create the database and tables by running `schema.sql` in MySQL Workbench or:
   ```bash
   mysql -u root -p < schema.sql
   ```
5. Copy `.env.example` to `.env`, then update your MySQL username/password. Load environment variables before starting Flask:
   - Windows PowerShell: `Get-Content .env | ForEach-Object { if ($_ -match '^([^#][^=]+)=(.*)$') { [System.Environment]::SetEnvironmentVariable($matches[1],$matches[2],'Process') } }`
   - macOS/Linux: `set -a; source .env; set +a`
6. Insert demo users and sample cars:
   ```bash
   python seed.py
   ```
7. Run:
   ```bash
   python app.py
   ```
8. Visit **http://127.0.0.1:5000**

## Demo login credentials

| Role | Email | Password |
|---|---|---|
| Admin | `admin@drivehub.com` | `Admin@123` |
| Staff | `staff@drivehub.com` | `Staff@123` |
| Customer | `customer@drivehub.com` | `Customer@123` |

Change demo passwords before any public deployment. Register another customer from the website.

## Suggested presentation flow
1. Open the catalogue and show search/filter and vehicle details.
2. Sign in as the demo customer and request a test drive.
3. Show **My Activity** to see the test-drive request.
4. Select a car and proceed to checkout; choose NetBanking or Card (demo simulation).
5. Open the generated receipt.
6. Sign in as Admin or Staff and show the dashboard and daily sales table.
7. As Admin, add a vehicle or update inventory status; as Staff, manage test-drive requests.

## Notes
- Revenue is the sum of recorded order amounts.
- Profit is estimated as `sale amount - car cost_price`, so seed data includes a sample cost price. It is gross vehicle margin, not net business profit (expenses/tax are not included).
- Sample car images are loaded from Unsplash over the internet; an internet connection is required for those images.
- This is a learning/demo project. Before production use, add CSRF protection, rate limiting, secure deployment settings, audit logging, stronger validation, database migrations and a real payment provider.
