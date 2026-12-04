"""
Regenerate sql/seed.sql from db/demo_data.py so the MySQL and JSON backends load identical demo data.

    python tools/build_seed_sql.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from db.demo_data import DEMO_USERS, DEMO_TRAINERS, DEMO_PACKAGES, DEMO_MEMBERS, DEMO_SUBSCRIPTIONS  # noqa: E402
from core.common import OLD_DEMO_NAMES  # noqa: E402


def q(value):
    if value is None or value == "":
        return "NULL"
    if isinstance(value, (int, float)):
        return f"{value:.2f}" if isinstance(value, float) else str(value)
    return "'" + str(value).replace("'", "''") + "'"


def day(offset):
    if offset == 0:
        return "CURDATE()"
    return f"DATE_{'ADD' if offset > 0 else 'SUB'}(CURDATE(), INTERVAL {abs(offset)} DAY)"


def rows(values):
    return ",\n".join("(" + ", ".join(v) + ")" for v in values) + ";"


def build():
    durations = {p[0]: p[2] for p in DEMO_PACKAGES}
    rule = "-- " + "-" * 69
    out = [
        "-- =====================================================================",
        "-- IronPulse Fitness Club — demo seed data (a gym in Bangladesh)",
        "-- GENERATED from db/demo_data.py by tools/build_seed_sql.py: edit that file, not this one.",
        "-- Dates are relative to CURDATE() so the demo always shows a mix of",
        "-- Active, Expiring Soon and Expired subscriptions.",
        "-- Used by the \"Reset Demo Data\" button and on first start.",
        "-- =====================================================================",
        "",
        "-- Child tables first because of the foreign keys",
        "DELETE FROM subscriptions;",
        "DELETE FROM members;",
        "DELETE FROM packages;",
        "DELETE FROM trainers;",
        "-- users are kept: accounts created on the Users page survive a demo reset",
        "",
        rule,
        "-- Staff accounts (password = SHA2(plain, 256)); INSERT IGNORE only re-adds missing ones",
        rule,
        "INSERT IGNORE INTO users (user_id, username, password_hash, role, full_name) VALUES",
        rows([str(uid), q(u), f"SHA2({q(pw)}, 256)", q(r), q(n)] for uid, u, pw, r, n in DEMO_USERS),
        "",
        "-- Older versions used English placeholder names for the built-in accounts",
    ]
    for old, new in OLD_DEMO_NAMES.items():
        out.append(f"UPDATE users SET full_name = {q(new)} WHERE full_name = {q(old)};")
    out += [
        "",
        rule,
        "-- Trainers (monthly salary in BDT)",
        rule,
        "INSERT INTO trainers (trainer_id, full_name, phone, specialization, monthly_salary, hire_date) VALUES",
        rows([str(t), q(n), q(p), q(s), q(float(sal)), q(h)] for t, n, p, s, sal, h in DEMO_TRAINERS),
        "",
        rule,
        "-- Packages (fees in Bangladeshi Taka, BDT)",
        rule,
        "INSERT INTO packages (package_id, package_name, duration_days, fee, description) VALUES",
        rows([str(i), q(n), str(d), q(float(f)), q(desc)] for i, n, d, f, desc in DEMO_PACKAGES),
        "",
        rule,
        "-- Members",
        rule,
        "INSERT INTO members (member_id, full_name, phone, email, gender, join_date,",
        "                     emergency_contact_name, emergency_contact_phone, trainer_id) VALUES",
        rows([str(m[0])] + [q(v) for v in m[1:]] for m in DEMO_MEMBERS),
        "",
        rule,
        "-- Subscriptions (payment ledger); end_date = start_date + the package's duration",
        rule,
        "INSERT INTO subscriptions (sub_id, member_id, package_id, payment_date, start_date, end_date, amount_paid, payment_method) VALUES",
        rows([str(sid), str(mid), str(pid), day(start), day(start), day(start + durations[pid]),
              q(float(amt)), q(meth)] for sid, mid, pid, start, amt, meth in DEMO_SUBSCRIPTIONS),
        "",
        rule,
        "-- The inserts above fired the audit triggers; start the demo with a clean log",
        rule,
        "DELETE FROM audit_log;",
        "INSERT INTO audit_log (app_user, action, table_name, record_id, details)",
        "VALUES ('system', 'DEMO_RESET', 'all', NULL, 'Demo data loaded');",
        "",
    ]
    return "\n".join(out)


if __name__ == "__main__":
    path = os.path.join(ROOT, "sql", "seed.sql")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build())
    print(f"Wrote {path}")
