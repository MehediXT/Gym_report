# IronPulse Fitness Club — Member & Subscription Management System

A desktop application (Python + CustomTkinter) backed by a **3NF MySQL / MariaDB database**, built for the
*Gym & Fitness Club Member & Subscription Management System* project proposal. It is set up for a gym in
**Bangladesh**: money in Taka (৳), Bangladeshi mobile numbers, and bKash / Nagad / Rocket payments.

> 🪟 **On Windows?** Jump to [Run on Windows (step by step)](#-run-on-windows-step-by-step).
>
> 📘 **Want to understand the code?** Read [docs/CODEBASE_GUIDE.md](docs/CODEBASE_GUIDE.md) — architecture, how the
> database connection works, every table/view/trigger, and step-by-step walkthroughs of each feature.

---

## 🚀 Key Highlights

- **Real relational database**: a MySQL 8.0 / MariaDB schema (`sql/schema.sql`) with primary keys, foreign keys,
  UNIQUE, CHECK and ENUM constraints, B-Tree indexes and reporting views. Every query in `db/mysql_backend.py`
  is parameterized (`%s` placeholders), so user input is never pasted into the SQL text.
- **Referential integrity enforced by InnoDB**:
  - `ON DELETE SET NULL`: deleting a trainer leaves their members unassigned.
  - `ON DELETE CASCADE`: deleting a member removes their subscription records.
  - `ON DELETE RESTRICT`: a package used by any subscription cannot be deleted.
- **Subscription lifecycle in SQL**: `end_date = DATE_ADD(start_date, INTERVAL duration_days DAY)`,
  remaining days via `DATEDIFF(end_date, CURDATE())`:
  - 🟢 **Active**: more than 7 days left
  - ⚠️ **Expiring Soon**: 0–7 days left (shown in the dashboard Action Center)
  - ❌ **Expired**: end date has passed
  - ➖ **No Plan**: member has never subscribed
- **Analytics**: total revenue, revenue by payment method, **monthly revenue for the last 6 months**,
  and trainer workload (active vs. total trainees).
- **Currency: Bangladeshi Taka (BDT, ৳)**. Every fee, payment, salary and report is shown as Taka with
  Bangladeshi digit grouping (`৳1,25,000.00`). Amount fields also accept `2,500`, `৳ 2500` or `Tk 2500`.
  The symbol is one constant (`CURRENCY_SYMBOL` in `core/common.py`).
- **Bangladeshi payment methods**: Cash, bKash, Nagad, Rocket, Card and Bank Transfer.
- **Individual sign-in**: no shortcut buttons on the login page; every person signs in with their own
  username and password.
- **Role-based access control** (Admin / Manager / Staff); see the table below. Checked twice: the UI
  hides or disables what a role may not do, and the data layer refuses it (`PermissionDenied`).
- **Staff accounts**: Admins create, edit, re-role, reset passwords for and delete accounts on the
  **Users & Roles** page. Every user can change their own password from the sidebar.
- **Member search**: search by member ID, name, phone (digits only also works), email, trainer or plan;
  several words must all match. `Ctrl+F` focuses the search box, `Esc` or ✕ clears it, `Enter` opens the
  profile when exactly one member matches. The *Record payment* dialog has its own member search too.
- **Input validation**: phone format (7–15 digits), email format, dates, salary > 0, fee ≥ 0.
  Phone numbers are saved in one form (`01877-012819` and `+880 1877-012819` both become `01877012819`),
  so the same number can't be registered twice by typing it differently.
- **Emergency contacts** stored for each member.
- **Member profile & history**: double-click a member to see their status, lifetime spend, days purchased,
  contact / trainer / emergency details and full payment history, with shortcuts to edit or renew.
- **Audit log (database triggers)**: `sql/triggers.sql` records every payment, void, member change,
  price change and trainer removal in `audit_log`, including *which staff user* did it (the app sets the
  `@app_user` session variable before each write). Shown on the **Activity Log** page (Admin / Manager).
- **CSV export**: members, trainers, payments, the activity log and a full dashboard report export to
  `exports/` (Excel-friendly UTF-8; exports respect the current search and filters).
- **Fits any screen**: the window and every form shrink to fit small laptop screens and Windows display
  scaling (125% / 150%), and the sidebar's *Sign out* button always stays visible.
- **Light mode by default**, with a Light / Dark switch in the sidebar (change the default in
  `main.py`: `ctk.set_appearance_mode("Light")`).
- **Offline fallback**: if MySQL is not reachable, the app runs on a local JSON file (`data/gym_data.json`)
  with the same rules imitated in Python, and shows which storage is in use in the sidebar.

---

## 🐧 Run on Linux

### 1. Install system packages (Arch Linux)

```bash
sudo pacman -S tk mariadb          # Tk is required by tkinter / CustomTkinter
```

(Ubuntu/Debian: `sudo apt install python3-tk python3-venv mariadb-server`)

### 2. Python environment

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 3. Create the database and application user (one time)

```bash
sudo mariadb < sql/setup_mysql.sql        # or: mysql -u root -p < sql/setup_mysql.sql
```

This creates the database `gym_db` and the user `gym_app` / `gym_pass`. Tables, views and demo data are
created automatically the first time the app starts. To do it by hand instead:

```bash
mysql -u gym_app -p gym_db < sql/schema.sql
mysql -u gym_app -p gym_db < sql/triggers.sql
mysql -u gym_app -p gym_db < sql/seed.sql
```

### 4. Run

```bash
./run.sh            # uses .venv automatically if present
# or
.venv/bin/python main.py
```

### Configuration (optional)

Copy `db_config.example.json` to `db_config.json` to change the connection settings, or use environment variables:

| Setting | `db_config.json` key | Environment variable | Default |
| :--- | :--- | :--- | :--- |
| Backend | `backend` | `GYM_DB_BACKEND` | `auto` (MySQL, falls back to JSON) |
| Host / port | `host`, `port` | `GYM_DB_HOST`, `GYM_DB_PORT` | `localhost`, `3306` |
| User / password | `user`, `password` | `GYM_DB_USER`, `GYM_DB_PASSWORD` | `gym_app`, `gym_pass` |
| Database | `db.json_backend` | `GYM_DB_NAME` | `gym_db` |
| Unix socket | `unix_socket` | `GYM_DB_SOCKET` | none |

Use `backend: "mysql"` to make startup fail loudly instead of falling back, or `"json"` to skip MySQL entirely.

---

## 🪟 Run on Windows (step by step)

Works on any Windows 10/11 PC. You install **Python** and, optionally, **MySQL 8 or XAMPP** (without
MySQL the app runs on the local `data/gym_data.json` file).

> ⚠️ **Folder name:** if you copy the project from Linux, make sure the folder is called `Gym` (no trailing
> space). Windows Explorer cannot open or copy folders whose name ends in a space.


**Step 1. Get the project**

```bat
git clone <repository-url> Gym
cd Gym
```

…or download the ZIP from GitHub, extract it, and open the extracted folder.

**Step 2. Install Python**

1. Download **Python 3.12** from <https://www.python.org/downloads/windows/>.
2. In the installer, tick **“Add python.exe to PATH”** (bottom of the first screen), then click *Install Now*.
   The default install includes *tcl/tk*, which the GUI needs — don't untick it if you choose *Customize*.
3. Check it in a new **Command Prompt**: `python --version` → `Python 3.12.x`.

**Step 3. Install a MySQL server** (choose one)

- **XAMPP** (easiest): install from <https://www.apachefriends.org/>, open the *XAMPP Control Panel* and
  click **Start** next to **MySQL**. The `mysql` client is at `C:\xampp\mysql\bin\mysql.exe`, and the root
  user has **no password** by default.
- **MySQL 8 Community Server**: install from <https://dev.mysql.com/downloads/installer/> (choose
  *Server only*), set a root password, and keep the default port **3306**. The client is at
  `C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe`.

> Skip this step if you just want to try the app: without MySQL it automatically runs on the
> local `data/gym_data.json` file (the sidebar shows which storage is in use).

**Step 4. Create the database and app user (one time)**

Open **Command Prompt** (not PowerShell — `<` doesn't work there) inside the project folder and run:

```bat
:: XAMPP (root has no password)
C:\xampp\mysql\bin\mysql.exe -u root < sql\setup_mysql.sql

:: MySQL 8 (asks for the root password)
"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < sql\setup_mysql.sql
```

This creates the database `gym_db` and the user `gym_app` / `gym_pass`. Tables, views, triggers and demo data
are created automatically when the app starts for the first time.

<details>
<summary>Using PowerShell, phpMyAdmin or MySQL Workbench instead?</summary>

- **PowerShell:** `Get-Content sql\setup_mysql.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root`
- **phpMyAdmin** (XAMPP → MySQL → *Admin*): open the *SQL* tab, paste the contents of `sql\setup_mysql.sql`, click *Go*.
- **MySQL Workbench:** *File → Open SQL Script* → `sql\setup_mysql.sql` → run (⚡).
</details>

**Step 5. Run the app**

Double-click **`run.bat`** in the project folder (or run `run.bat` in Command Prompt).

- The **first run** creates a `.venv` folder and installs the requirements — this needs internet and takes a minute.
- Later runs start immediately.

Manual alternative:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

**Step 6. Log in** with `admin` / `admin123` (see
[Login Credentials](#-login-credentials--permissions) for the other accounts).

### Windows troubleshooting

| Problem | Fix |
| :--- | :--- |
| `'python' is not recognized` / `Python 3 was not found` | Reinstall Python with **Add python.exe to PATH** ticked, then open a *new* Command Prompt. |
| `run.bat` installed packages but the app still fails with `ModuleNotFoundError` | Delete the `.venv` folder and run `run.bat` again (the install step only runs when `.venv` is missing). |
| `No module named 'tkinter'` | Re-run the Python installer → *Modify* → make sure **tcl/tk and IDLE** is ticked. |
| Sidebar says **JSON** / warning *“Could not connect to MySQL”* | Start MySQL (XAMPP Control Panel or *Services → MySQL80*), check Step 4 was run, and that the port is 3306. |
| `'mysql' is not recognized` | Use the full path shown in Step 4, or add the `bin` folder to PATH. |
| Window or forms bigger than the screen | Already handled: the app shrinks to fit at any display scaling. If something still looks cut off, set *Settings → Display → Scale* to 125% or lower. |
| `৳` shows as a small box | Windows 10/11 include a font with the Taka sign (Nirmala UI). On an older PC, set `CURRENCY_SYMBOL = "Tk "` in `core/common.py`. |
| `Access denied for user 'gym_app'@'localhost'` | Run Step 4 again. If you changed the password, put the same one in `db_config.json` (copy from `db_config.example.json`). |
| MySQL runs on another port (e.g. 3307) | Create `db_config.json` from `db_config.example.json` and set `"port": 3307`. |

---

## 🔑 Login Credentials & Permissions

Passwords are stored as SHA-256 hashes (`SHA2(pwd, 256)` in the seed script). There are no shortcut
buttons on the login screen: every person signs in with their own username and password. An Admin
creates one account per team member on the **Users & Roles** page.

| Role | Username | Password | Name |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` | Tanvir Ahmed |
| **Manager** | `manager` | `manager123` | Rakibul Hasan |
| **Staff** | `staff` | `staff123` | Sumaiya Akter |

The demo data is Bangladeshi: 30 members and 5 trainers with Bangladeshi names, 11-digit mobile
numbers such as `01877012819`, and payment methods **Cash, bKash, Nagad, Rocket, Card and Bank Transfer**.
It lives in `db/demo_data.py`; after editing it, run `python tools/build_seed_sql.py` to regenerate
`sql/seed.sql` (a test fails if the two drift apart), then click **Reset demo data** as Admin.
Databases from older versions are converted on start-up (Credit/Debit Card → Card, UPI → bKash, old
English staff names → Bangladeshi names); old members and prices stay until you reset the demo data.

| Action | Admin | Manager | Staff |
| :--- | :---: | :---: | :---: |
| Register / edit members | ✅ | ✅ | ✅ |
| Record payments & renewals | ✅ | ✅ | ✅ |
| View member profiles | ✅ | ✅ | ✅ |
| Change own password | ✅ | ✅ | ✅ |
| Delete members | ✅ | ✅ | ❌ |
| Add / edit / delete trainers & packages | ✅ | ✅ | ❌ |
| See trainer salaries & payroll | ✅ | ✅ | ❌ |
| See revenue (dashboard KPIs, by method, monthly chart) | ✅ | ✅ | ❌ |
| Void ledger transactions | ✅ | ✅ | ❌ |
| Activity log & CSV export | ✅ | ✅ | ❌ |
| Manage staff accounts (Users & Roles page) | ✅ | ❌ | ❌ |
| Reset demo data | ✅ | ❌ | ❌ |

Permissions are defined in one place: `ROLE_PERMISSIONS` in `core/common.py`. The data layer enforces them
as well (`_require()` in `db/json_backend.py` / `db/mysql_backend.py`), so a hidden button is not the only guard.
Safety rules: you cannot delete your own account or change your own role, and the last Admin cannot be
deleted or demoted. Accounts you create survive *Reset demo data*.

### Running the tests

```bash
xvfb-run -a .venv/bin/python -m unittest discover -s tests -v   # Linux (or without xvfb-run on a desktop)
.venv\Scripts\python.exe -m unittest discover -s tests -v        # Windows
```

37 tests cover Taka formatting, the role matrix, permission checks and account management on both the
JSON and MySQL backends (MySQL tests use a separate `test_gym_ironpulse` database and are skipped when
MySQL isn't running), the Bangladeshi demo data and `seed.sql` staying in sync with it, duplicate phone
spellings, the login page, member search, and signing out and back in with every role.

---

## 🗄️ Database Schema (3NF)

| Table | PK | Main attributes | Key constraints |
| :--- | :--- | :--- | :--- |
| `users` | `user_id` | username, password_hash, role, full_name | username UNIQUE, role ENUM |
| `trainers` | `trainer_id` | full_name, phone, specialization, monthly_salary, hire_date | phone UNIQUE, salary > 0 |
| `packages` | `package_id` | package_name, duration_days, fee, description | name UNIQUE, duration > 0, fee ≥ 0 |
| `members` | `member_id` | full_name, phone, email, gender, join_date, emergency_contact_name, emergency_contact_phone, trainer_id | phone UNIQUE, gender ENUM, FK → trainers (SET NULL) |
| `audit_log` | `log_id` | event_time, app_user, action, table_name, record_id, details | no FKs on purpose (history survives deletes) |
| `subscriptions` | `sub_id` | member_id, package_id, payment_date, start_date, end_date, amount_paid, payment_method | FK → members (CASCADE), FK → packages (RESTRICT), amount ≥ 0, end > start, method ENUM (Cash, bKash, Nagad, Rocket, Card, Bank Transfer) |

**Views**
- `v_latest_subscription`: each member's most recent plan (`ROW_NUMBER() OVER (PARTITION BY member_id ...)`).
- `v_member_overview`: member + trainer + latest package with computed status (LEFT JOINs, `CASE`, `DATEDIFF`).

**Triggers** (`sql/triggers.sql`): `AFTER INSERT/DELETE ON subscriptions`, `AFTER INSERT/UPDATE/DELETE ON members`,
`AFTER UPDATE ON packages` (only when the fee changes, via `INSERT ... SELECT ... WHERE OLD.fee <> NEW.fee`),
`AFTER DELETE ON trainers`. Rows removed by `ON DELETE CASCADE` don't fire triggers in MySQL, so a member
deletion is logged once by the member trigger.

**Indexes**: `members.full_name`, `members.phone` (UNIQUE), `subscriptions.end_date`, `subscriptions.payment_date`.

### Where each DBMS concept is used

| Concept | Where |
| :--- | :--- |
| INNER / LEFT JOIN | `v_member_overview`, `get_all_subscriptions_detailed()`, `get_all_trainers()` |
| `DATE_ADD`, `DATE_SUB`, `DATEDIFF`, `CURDATE` | `add_subscription()`, views, `seed.sql` |
| `COUNT`, `SUM`, `GROUP BY`, `HAVING`, `GROUP_CONCAT` | `get_dashboard_metrics()`, `get_monthly_revenue()`, `get_all_trainers()`, `get_all_packages()` |
| `INSERT ... SELECT` | `add_subscription()` (end date calculated by the DB from the package duration) |
| `GREATEST` / `COALESCE` | `get_renewal_start_date()` (renewal continues from the current plan's end date) |
| Window function | `v_latest_subscription` |
| Triggers + session variables | `sql/triggers.sql`, `@app_user` set in `_execute()` |
| Constraint errors → friendly messages | `_friendly_error()` in `db/mysql_backend.py` |

---

## 📂 Project Structure

```
Gym/
├── main.py                 # Entry point: app window, sidebar navigation, theme, role checks
├── run.sh                  # Linux launcher (uses .venv if present)
├── run.bat                 # Windows launcher (creates .venv on first run)
├── requirements.txt
├── db_config.example.json  # Connection settings template (copy to db_config.json)
├── README.md
│
├── core/                   # Shared code used by every layer
│   ├── bootstrap.py        # Optional loader for user-space Tk libraries
│   └── common.py           # Validation, Taka formatting, phone normalizing, status/date helpers, roles
│
├── db/                     # Data layer
│   ├── factory.py          # Picks the MySQL or JSON backend from config/env
│   ├── mysql_backend.py    # MySQL/MariaDB data layer (parameterized SQL)
│   ├── json_backend.py     # JSON fallback data layer (same interface)
│   └── demo_data.py        # Bangladeshi demo data (one source for both backends)
│
├── sql/
│   ├── setup_mysql.sql     # CREATE DATABASE + application user (run once as admin)
│   ├── schema.sql          # Tables, constraints, indexes, views
│   ├── triggers.sql        # Audit triggers -> audit_log
│   └── seed.sql            # Demo data, generated from db/demo_data.py (dates relative to CURDATE())
│
├── ui/
│   ├── theme.py            # Colors, table styling, fit_geometry (windows fit the screen)
│   ├── dialogs.py          # Member / Trainer / Package / Payment / account / password forms, confirm & message boxes
│   ├── export.py           # CSV writing to exports/
│   └── views/
│       ├── login_view.py
│       ├── dashboard_view.py   # KPIs, expiring alerts, revenue by method & month, trainer workload
│       ├── members_view.py     # Member CRUD, search, status/trainer filters
│       ├── trainers_view.py    # Trainer CRUD, payroll, active/total trainees
│       ├── packages_view.py    # Package CRUD (ON DELETE RESTRICT)
│       ├── billing_view.py     # Payment ledger, renewals, void entries
│       ├── activity_view.py    # Audit log (trigger output), filters, export
│       └── users_view.py       # Staff accounts & role permission matrix (Admin only)
│
├── data/
│   └── gym_data.json       # JSON fallback data file
├── docs/
│   ├── CODEBASE_GUIDE.md   # How the code works, explained simply
│   └── Project Proposal.pdf
├── tools/
│   └── build_seed_sql.py   # Regenerates sql/seed.sql from db/demo_data.py
├── tests/
│   └── test_app.py         # 37 tests: currency, roles, accounts, demo data, phones, search, sign-out
├── exports/                # CSV exports land here
└── backups/                # Database copies saved before big changes
```
