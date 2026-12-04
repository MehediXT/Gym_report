"""
JSON-persisted fallback data store.

Used when the MySQL server is not reachable (or when GYM_DB_BACKEND=json).
It mirrors the MySQL backend's public interface and imitates the same rules
in Python: UNIQUE/CHECK validation, ON DELETE CASCADE / SET NULL / RESTRICT,
DATE_ADD-style end dates and aggregate reports.
"""

import os
import json
from datetime import date, datetime, timedelta

from core.common import (
    hash_password, validate_member_fields, validate_trainer_fields,
    validate_package_fields, validate_payment, validate_date,
    compute_subscription_status, calculate_end_date, last_n_months,
    format_taka, check_permission, validate_user_fields, validate_password, ROLES,
    LEGACY_PAYMENT_METHODS, OLD_DEMO_NAMES,
)
from db.demo_data import DEMO_USERS, DEMO_TRAINERS, DEMO_PACKAGES, DEMO_MEMBERS, DEMO_SUBSCRIPTIONS

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(ROOT_DIR, "data", "gym_data.json")


def _d(days):
    """Date string relative to today (negative = past)."""
    return (date.today() + timedelta(days=days)).strftime("%Y-%m-%d")


class GymDatabase:
    backend_name = "JSON"

    def __init__(self, filepath=DATA_FILE):
        self.filepath = filepath
        self.backend_label = f"JSON file · {os.path.basename(filepath)}"
        self.app_user = None
        self.app_role = None   # role of the signed-in user; None = internal/system call
        self.triggers_enabled = False  # the log is written by Python, not database triggers
        self.data = {"users": [], "trainers": [], "packages": [], "members": [], "subscriptions": [], "audit_log": []}
        self.load()

    compute_subscription_status = staticmethod(compute_subscription_status)
    calculate_end_date = staticmethod(calculate_end_date)

    # -------------------------------------------------------------
    # Persistence & Initialization
    # -------------------------------------------------------------
    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                self._migrate()
                return
            except Exception as e:
                print(f"Error loading {self.filepath}: {e}. Initializing seed data.")
        self.reset_to_demo_data()

    def _migrate(self):
        """Add fields introduced after older versions of gym_data.json were written."""
        changed = False
        if "audit_log" not in self.data:
            self.data["audit_log"] = []
            changed = True
        for m in self.data.get("members", []):
            for key in ("emergency_contact_name", "emergency_contact_phone"):
                if key not in m:
                    m[key] = ""
                    changed = True
        for s in self.data.get("subscriptions", []):
            if "payment_date" not in s:
                s["payment_date"] = s["start_date"]
                changed = True
            if s.get("payment_method") in LEGACY_PAYMENT_METHODS:
                s["payment_method"] = LEGACY_PAYMENT_METHODS[s["payment_method"]]
                changed = True
        for u in self.data.get("users", []):
            if u.get("full_name") in OLD_DEMO_NAMES:
                u["full_name"] = OLD_DEMO_NAMES[u["full_name"]]
                changed = True
        if changed:
            self.save()

    def save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, default=str)
        except Exception as e:
            print(f"Failed to save data: {e}")

    def reset_to_demo_data(self):
        """Same demo data as sql/seed.sql, with dates relative to today."""
        self._require("data.reset")
        users = [
            {"user_id": uid, "username": u, "password_hash": hash_password(pw), "role": r, "full_name": n}
            for uid, u, pw, r, n in DEMO_USERS
        ]
        trainers = [
            {"trainer_id": tid, "full_name": n, "phone": p, "specialization": s,
             "monthly_salary": float(sal), "hire_date": h}
            for tid, n, p, s, sal, h in DEMO_TRAINERS
        ]
        packages = [
            {"package_id": pid, "package_name": n, "duration_days": d, "fee": float(fee), "description": desc}
            for pid, n, d, fee, desc in DEMO_PACKAGES
        ]
        members = [
            {"member_id": mid, "full_name": n, "phone": p, "email": e, "gender": g, "join_date": j,
             "emergency_contact_name": ecn, "emergency_contact_phone": ecp, "trainer_id": t}
            for mid, n, p, e, g, j, ecn, ecp, t in DEMO_MEMBERS
        ]
        duration = {p["package_id"]: p["duration_days"] for p in packages}
        subscriptions = [
            {"sub_id": sid, "member_id": mid, "package_id": pid, "payment_date": _d(start),
             "start_date": _d(start), "end_date": _d(start + duration[pid]),
             "amount_paid": float(amt), "payment_method": meth}
            for sid, mid, pid, start, amt, meth in DEMO_SUBSCRIPTIONS
        ]
        # Staff accounts survive a demo reset; missing demo accounts are added back
        # (same behaviour as INSERT IGNORE in sql/seed.sql)
        existing = list(self.data.get("users") or [])
        names = {u["username"].lower() for u in existing}
        ids = {u["user_id"] for u in existing}
        users = existing + [u for u in users if u["username"] not in names and u["user_id"] not in ids]
        for u in users:
            if u["full_name"] in OLD_DEMO_NAMES:
                u["full_name"] = OLD_DEMO_NAMES[u["full_name"]]
        self.data = {"users": users, "trainers": trainers, "packages": packages,
                     "members": members, "subscriptions": subscriptions, "audit_log": []}
        self._log("DEMO_RESET", "all", None,
                  "Demo data restored with the Reset button" if self.app_user else "Demo data loaded")
        self.save()

    # -------------------------------------------------------------
    # Audit log (Python equivalent of sql/triggers.sql)
    # -------------------------------------------------------------
    def set_session_user(self, username, role=None):
        self.app_user = username
        self.app_role = role

    def _require(self, permission):
        """Server-side role check: the UI hides buttons, this stops the action itself."""
        check_permission(self.app_role, permission)

    def _log(self, action, table_name, record_id, details):
        log = self.data.setdefault("audit_log", [])
        log.append({
            "log_id": max([e["log_id"] for e in log] + [0]) + 1,
            "event_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "app_user": self.app_user or "system",
            "action": action, "table_name": table_name, "record_id": record_id, "details": details,
        })

    def get_audit_log(self, limit=500):
        self._require("audit.view")
        return sorted(self.data.get("audit_log", []), key=lambda e: e["log_id"], reverse=True)[:limit]

    # -------------------------------------------------------------
    # Authentication
    # -------------------------------------------------------------
    def authenticate(self, username, password):
        h = hash_password(password)
        for u in self.data["users"]:
            if u["username"].lower() == username.strip().lower() and u["password_hash"] == h:
                return {"user_id": u["user_id"], "username": u["username"], "role": u["role"],
                        "full_name": u.get("full_name", u["username"])}
        return None

    # -------------------------------------------------------------
    # Staff accounts (Admin only, except changing your own password)
    # -------------------------------------------------------------
    @staticmethod
    def _public_user(u):
        return {"user_id": u["user_id"], "username": u["username"], "role": u["role"],
                "full_name": u.get("full_name", u["username"])}

    def _get_user(self, user_id):
        user = next((u for u in self.data["users"] if u["user_id"] == user_id), None)
        if not user:
            raise ValueError(f"User ID {user_id} not found.")
        return user

    def _admin_count(self):
        return sum(1 for u in self.data["users"] if u["role"] == "Admin")

    def get_all_users(self):
        self._require("user.manage")
        order = {r: i for i, r in enumerate(ROLES)}
        return [self._public_user(u) for u in
                sorted(self.data["users"], key=lambda u: (order.get(u["role"], 9), u["username"].lower()))]

    def add_user(self, username, full_name, role, password):
        self._require("user.manage")
        v = validate_user_fields(username, full_name, role)
        validate_password(password)
        if any(u["username"].lower() == v["username"].lower() for u in self.data["users"]):
            raise ValueError("Constraint Violation (UNIQUE): Username already exists.")
        new_id = max([u["user_id"] for u in self.data["users"]] + [0]) + 1
        user = {"user_id": new_id, "username": v["username"], "password_hash": hash_password(password),
                "role": v["role"], "full_name": v["full_name"]}
        self.data["users"].append(user)
        self._log("USER_ADDED", "users", new_id, f"Created {v['role']} account '{v['username']}' ({v['full_name']})")
        self.save()
        return self._public_user(user)

    def update_user(self, user_id, full_name, role):
        self._require("user.manage")
        user = self._get_user(user_id)
        v = validate_user_fields(user["username"], full_name, role)
        if user["username"] == self.app_user and v["role"] != user["role"]:
            raise ValueError("You cannot change your own role. Ask another Admin to do it.")
        if user["role"] == "Admin" and v["role"] != "Admin" and self._admin_count() <= 1:
            raise ValueError("There must always be at least one Admin account.")
        details = f"Updated account '{user['username']}'"
        if v["role"] != user["role"]:
            details += f" (role {user['role']} -> {v['role']})"
        user.update(full_name=v["full_name"], role=v["role"])
        self._log("USER_UPDATED", "users", user_id, details)
        self.save()
        return self._public_user(user)

    def reset_user_password(self, user_id, new_password):
        self._require("user.manage")
        user = self._get_user(user_id)
        validate_password(new_password)
        user["password_hash"] = hash_password(new_password)
        self._log("PASSWORD_CHANGED", "users", user_id, f"Password reset for '{user['username']}'")
        self.save()
        return True

    def delete_user(self, user_id):
        self._require("user.manage")
        user = self._get_user(user_id)
        if user["username"] == self.app_user:
            raise ValueError("You cannot delete the account you are signed in with.")
        if user["role"] == "Admin" and self._admin_count() <= 1:
            raise ValueError("There must always be at least one Admin account.")
        self.data["users"] = [u for u in self.data["users"] if u["user_id"] != user_id]
        self._log("USER_DELETED", "users", user_id, f"Deleted {user['role']} account '{user['username']}'")
        self.save()
        return True

    def change_own_password(self, username, old_password, new_password):
        """Any signed-in user may change their own password (old password required)."""
        if not self.authenticate(username, old_password):
            raise ValueError("Your current password is incorrect.")
        validate_password(new_password)
        user = next(u for u in self.data["users"] if u["username"].lower() == username.strip().lower())
        user["password_hash"] = hash_password(new_password)
        self._log("PASSWORD_CHANGED", "users", user["user_id"], f"'{user['username']}' changed their password")
        self.save()
        return True

    # -------------------------------------------------------------
    # Trainers
    # -------------------------------------------------------------
    def get_all_trainers(self):
        status_by_member = {m["member_id"]: m["status"] for m in self.get_all_members_detailed()}
        trainers = []
        for t in self.data["trainers"]:
            t_copy = dict(t)
            assigned = sorted(
                (m for m in self.data["members"] if m.get("trainer_id") == t["trainer_id"]),
                key=lambda m: m["full_name"],
            )
            t_copy["assigned_count"] = len(assigned)
            t_copy["active_count"] = sum(
                1 for m in assigned if status_by_member.get(m["member_id"]) in ("Active", "Expiring Soon")
            )
            t_copy["assigned_members"] = [m["full_name"] for m in assigned]
            trainers.append(t_copy)
        return trainers

    def get_trainer_by_id(self, trainer_id):
        return next((t for t in self.data["trainers"] if t["trainer_id"] == trainer_id), None)

    def add_trainer(self, full_name, phone, specialization, monthly_salary, hire_date):
        self._require("trainer.add")
        v = validate_trainer_fields(full_name, phone, specialization, monthly_salary, hire_date)
        if any(t["phone"] == v["phone"] for t in self.data["trainers"]):
            raise ValueError("Constraint Violation (UNIQUE): This phone number is already used by another trainer.")
        new_id = max([t["trainer_id"] for t in self.data["trainers"]] + [100]) + 1
        trainer = {"trainer_id": new_id, **v}
        self.data["trainers"].append(trainer)
        self.save()
        return trainer

    def update_trainer(self, trainer_id, full_name, phone, specialization, monthly_salary, hire_date):
        self._require("trainer.edit")
        trainer = self.get_trainer_by_id(trainer_id)
        if not trainer:
            raise ValueError(f"Trainer with ID {trainer_id} not found.")
        v = validate_trainer_fields(full_name, phone, specialization, monthly_salary, hire_date)
        if any(t["phone"] == v["phone"] and t["trainer_id"] != trainer_id for t in self.data["trainers"]):
            raise ValueError("Constraint Violation (UNIQUE): This phone number is already used by another trainer.")
        trainer.update(v)
        self.save()
        return trainer

    def delete_trainer(self, trainer_id):
        """ON DELETE SET NULL for members assigned to this trainer."""
        self._require("trainer.delete")
        trainer = self.get_trainer_by_id(trainer_id)
        if not trainer:
            raise ValueError(f"Trainer with ID {trainer_id} not found.")
        self._log("TRAINER_DELETED", "trainers", trainer_id,
                  f"Removed trainer {trainer['full_name']} ({trainer['specialization']})")
        reassigned = 0
        for m in self.data["members"]:
            if m.get("trainer_id") == trainer_id:
                m["trainer_id"] = None
                reassigned += 1
        self.data["trainers"] = [t for t in self.data["trainers"] if t["trainer_id"] != trainer_id]
        self.save()
        return reassigned

    # -------------------------------------------------------------
    # Packages
    # -------------------------------------------------------------
    def get_all_packages(self):
        today = date.today().strftime("%Y-%m-%d")
        packages = []
        for p in self.data["packages"]:
            p_copy = dict(p)
            subs = [s for s in self.data["subscriptions"] if s["package_id"] == p["package_id"]]
            p_copy["active_subscribers"] = sum(1 for s in subs if s["end_date"] >= today)
            p_copy["total_subscriptions"] = len(subs)
            packages.append(p_copy)
        return packages

    def get_package_by_id(self, package_id):
        return next((p for p in self.data["packages"] if p["package_id"] == package_id), None)

    def _check_package_name(self, name, exclude_id=None):
        if any(p["package_name"].lower() == name.lower() and p["package_id"] != exclude_id
               for p in self.data["packages"]):
            raise ValueError("Constraint Violation (UNIQUE): A package with this name already exists.")

    def add_package(self, package_name, duration_days, fee, description):
        self._require("package.add")
        v = validate_package_fields(package_name, duration_days, fee, description)
        self._check_package_name(v["package_name"])
        new_id = max([p["package_id"] for p in self.data["packages"]] + [0]) + 1
        package = {"package_id": new_id, **v}
        self.data["packages"].append(package)
        self.save()
        return package

    def update_package(self, package_id, package_name, duration_days, fee, description):
        self._require("package.edit")
        pkg = self.get_package_by_id(package_id)
        if not pkg:
            raise ValueError(f"Package ID {package_id} not found.")
        v = validate_package_fields(package_name, duration_days, fee, description)
        self._check_package_name(v["package_name"], exclude_id=package_id)
        if float(pkg["fee"]) != v["fee"]:
            self._log("PRICE_CHANGED", "packages", package_id,
                      f"{v['package_name']} fee {format_taka(pkg['fee'])} -> {format_taka(v['fee'])}")
        pkg.update(v)
        self.save()
        return pkg

    def delete_package(self, package_id):
        """ON DELETE RESTRICT: refuse while subscriptions reference the package."""
        self._require("package.delete")
        pkg = self.get_package_by_id(package_id)
        if not pkg:
            raise ValueError(f"Package ID {package_id} not found.")
        refs = sum(1 for s in self.data["subscriptions"] if s["package_id"] == package_id)
        if refs:
            raise ValueError(
                f"Referential Integrity Restriction (ON DELETE RESTRICT): "
                f"Cannot delete package '{pkg['package_name']}' because {refs} "
                f"subscription record(s) reference it."
            )
        self.data["packages"] = [p for p in self.data["packages"] if p["package_id"] != package_id]
        self.save()
        return True

    # -------------------------------------------------------------
    # Members
    # -------------------------------------------------------------
    def _latest_subscription(self, member_id):
        subs = [s for s in self.data["subscriptions"] if s["member_id"] == member_id]
        return max(subs, key=lambda s: (s["end_date"], s["sub_id"])) if subs else None

    def get_all_members_detailed(self):
        """Python version of the v_member_overview view (LEFT JOINs + latest plan)."""
        trainers_map = {t["trainer_id"]: t["full_name"] for t in self.data["trainers"]}
        packages_map = {p["package_id"]: p for p in self.data["packages"]}
        results = []
        for m in self.data["members"]:
            row = dict(m)
            row["trainer_name"] = trainers_map.get(m.get("trainer_id"), "Unassigned")
            latest = self._latest_subscription(m["member_id"])
            if latest:
                status, days_left = compute_subscription_status(latest["end_date"])
                row.update({
                    "latest_sub_id": latest["sub_id"],
                    "package_name": packages_map.get(latest["package_id"], {}).get("package_name", "Unknown Package"),
                    "sub_start": latest["start_date"], "sub_end": latest["end_date"],
                    "amount_paid": latest["amount_paid"], "payment_method": latest["payment_method"],
                    "status": status, "days_left": days_left,
                })
            else:
                row.update({
                    "latest_sub_id": None, "package_name": "No Subscription",
                    "sub_start": "-", "sub_end": "-", "amount_paid": 0.0, "payment_method": "-",
                    "status": "No Subscription", "days_left": None,
                })
            results.append(row)
        return results

    def get_member_by_id(self, member_id):
        return next((m for m in self.data["members"] if m["member_id"] == member_id), None)

    def _check_member_phone(self, phone, exclude_id=None):
        if any(m["phone"] == phone and m["member_id"] != exclude_id for m in self.data["members"]):
            raise ValueError("Constraint Violation (UNIQUE): This phone number is already used by another member.")

    def _check_trainer_fk(self, trainer_id):
        if trainer_id and not self.get_trainer_by_id(int(trainer_id)):
            raise ValueError(f"Referential Integrity Violation (FOREIGN KEY): trainer {trainer_id} does not exist.")

    def add_member(self, full_name, phone, email, gender, join_date, trainer_id=None,
                   emergency_contact_name="", emergency_contact_phone=""):
        self._require("member.add")
        v = validate_member_fields(full_name, phone, email, gender, join_date,
                                   emergency_contact_name, emergency_contact_phone)
        self._check_member_phone(v["phone"])
        self._check_trainer_fk(trainer_id)
        new_id = max([m["member_id"] for m in self.data["members"]] + [1000]) + 1
        member = {"member_id": new_id, **v, "trainer_id": int(trainer_id) if trainer_id else None}
        self.data["members"].append(member)
        self._log("MEMBER_ADDED", "members", new_id, f"Registered {v['full_name']} ({v['phone']})")
        self.save()
        return member

    def update_member(self, member_id, full_name, phone, email, gender, join_date, trainer_id=None,
                      emergency_contact_name="", emergency_contact_phone=""):
        self._require("member.edit")
        member = self.get_member_by_id(member_id)
        if not member:
            raise ValueError(f"Member ID {member_id} not found.")
        v = validate_member_fields(full_name, phone, email, gender, join_date,
                                   emergency_contact_name, emergency_contact_phone)
        self._check_member_phone(v["phone"], exclude_id=member_id)
        self._check_trainer_fk(trainer_id)
        new_trainer = int(trainer_id) if trainer_id else None
        details = f"Updated {v['full_name']}"
        if member.get("trainer_id") != new_trainer:
            details += " (trainer changed)"
        if member["phone"] != v["phone"]:
            details += f" (phone {member['phone']} -> {v['phone']})"
        self._log("MEMBER_UPDATED", "members", member_id, details)
        member.update(v)
        member["trainer_id"] = new_trainer
        self.save()
        return member

    def delete_member(self, member_id):
        """ON DELETE CASCADE: remove the member's subscriptions as well."""
        self._require("member.delete")
        member = self.get_member_by_id(member_id)
        if not member:
            raise ValueError(f"Member ID {member_id} not found.")
        self._log("MEMBER_DELETED", "members", member_id,
                  f"Deleted {member['full_name']} ({member['phone']}) and their payment history")
        before = len(self.data["subscriptions"])
        self.data["subscriptions"] = [s for s in self.data["subscriptions"] if s["member_id"] != member_id]
        cascaded = before - len(self.data["subscriptions"])
        self.data["members"] = [m for m in self.data["members"] if m["member_id"] != member_id]
        self.save()
        return cascaded

    # -------------------------------------------------------------
    # Subscriptions & Billing
    # -------------------------------------------------------------
    def get_all_subscriptions_detailed(self):
        members_map = {m["member_id"]: m for m in self.data["members"]}
        packages_map = {p["package_id"]: p for p in self.data["packages"]}
        results = []
        for s in self.data["subscriptions"]:
            row = dict(s)
            mem = members_map.get(s["member_id"], {})
            pkg = packages_map.get(s["package_id"], {})
            row["member_name"] = mem.get("full_name", f"Member #{s['member_id']}")
            row["member_phone"] = mem.get("phone", "")
            row["package_name"] = pkg.get("package_name", f"Package #{s['package_id']}")
            row["duration_days"] = pkg.get("duration_days", 30)
            row["status"], row["days_left"] = compute_subscription_status(s["end_date"])
            results.append(row)
        return sorted(results, key=lambda x: (x["end_date"], x["sub_id"]), reverse=True)

    def get_renewal_start_date(self, member_id):
        """Renewals continue from the current plan's end date; lapsed members start today."""
        today = date.today().strftime("%Y-%m-%d")
        latest = self._latest_subscription(member_id)
        return max(today, latest["end_date"]) if latest else today

    def add_subscription(self, member_id, package_id, start_date_str, amount_paid, payment_method):
        self._require("billing.record")
        start = validate_date(start_date_str, "Start date")
        amount, method = validate_payment(amount_paid, payment_method)
        if not self.get_member_by_id(member_id):
            raise ValueError(f"Member ID {member_id} does not exist.")
        package = self.get_package_by_id(package_id)
        if not package:
            raise ValueError(f"Package ID {package_id} does not exist.")
        new_id = max([s["sub_id"] for s in self.data["subscriptions"]] + [5000]) + 1
        sub = {
            "sub_id": new_id, "member_id": int(member_id), "package_id": int(package_id),
            "payment_date": date.today().strftime("%Y-%m-%d"),
            "start_date": start, "end_date": calculate_end_date(start, package["duration_days"]),
            "amount_paid": amount, "payment_method": method,
        }
        self.data["subscriptions"].append(sub)
        self._log("PAYMENT_RECORDED", "subscriptions", new_id,
                  f"{self.get_member_by_id(int(member_id))['full_name']} paid {format_taka(amount)} ({method}) for "
                  f"{package['package_name']}, valid {start} to {sub['end_date']}")
        self.save()
        return sub

    def delete_subscription(self, sub_id):
        self._require("billing.void")
        sub = next((s for s in self.data["subscriptions"] if s["sub_id"] == sub_id), None)
        if sub:
            mem = self.get_member_by_id(sub["member_id"]) or {}
            self._log("PAYMENT_VOIDED", "subscriptions", sub_id,
                      f"Voided {format_taka(sub['amount_paid'])} payment of {mem.get('full_name', 'member #%s' % sub['member_id'])} "
                      f"({sub['start_date']} to {sub['end_date']})")
        before = len(self.data["subscriptions"])
        self.data["subscriptions"] = [s for s in self.data["subscriptions"] if s["sub_id"] != sub_id]
        if len(self.data["subscriptions"]) < before:
            self.save()
            return True
        return False

    # -------------------------------------------------------------
    # Member profile & history
    # -------------------------------------------------------------
    def get_member_profile(self, member_id):
        member = next((m for m in self.get_all_members_detailed() if m["member_id"] == member_id), None)
        if not member:
            return None
        packages_map = {p["package_id"]: p for p in self.data["packages"]}
        payments = []
        for s in self.data["subscriptions"]:
            if s["member_id"] != member_id:
                continue
            row = dict(s)
            pkg = packages_map.get(s["package_id"], {})
            row["package_name"] = pkg.get("package_name", f"Package #{s['package_id']}")
            row["duration_days"] = pkg.get("duration_days")
            row["status"], row["days_left"] = compute_subscription_status(s["end_date"])
            payments.append(row)
        payments.sort(key=lambda r: (r["end_date"], r["sub_id"]), reverse=True)
        paid_on = [p.get("payment_date", p["start_date"]) for p in payments]
        stats = {
            "payments": len(payments),
            "total_spent": sum(p["amount_paid"] for p in payments),
            "first_payment": min(paid_on) if paid_on else None,
            "last_payment": max(paid_on) if paid_on else None,
            "days_purchased": sum((datetime.strptime(p["end_date"], "%Y-%m-%d") -
                                   datetime.strptime(p["start_date"], "%Y-%m-%d")).days for p in payments),
        }
        return {"member": member, "payments": payments, "stats": stats}

    # -------------------------------------------------------------
    # Analytics
    # -------------------------------------------------------------
    def get_monthly_revenue(self, months=6):
        keys = last_n_months(months)
        totals = {k: {"month": k, "total": 0.0, "payments": 0} for k in keys}
        for s in self.data["subscriptions"]:
            key = s.get("payment_date", s["start_date"])[:7]
            if key in totals:
                totals[key]["total"] += s["amount_paid"]
                totals[key]["payments"] += 1
        return [totals[k] for k in keys]

    def get_dashboard_metrics(self):
        members = self.get_all_members_detailed()
        status_counts = {"Active": 0, "Expiring Soon": 0, "Expired": 0, "No Subscription": 0}
        for m in members:
            status_counts[m["status"]] = status_counts.get(m["status"], 0) + 1

        revenue_by_method = {}
        for s in self.data["subscriptions"]:
            revenue_by_method[s["payment_method"]] = revenue_by_method.get(s["payment_method"], 0.0) + s["amount_paid"]

        expiring = sorted((m for m in members if m["status"] == "Expiring Soon"),
                          key=lambda m: (m["days_left"], m["full_name"]))

        return {
            "total_revenue": sum(s["amount_paid"] for s in self.data["subscriptions"]),
            "total_members": len(members),
            "total_trainers": len(self.data["trainers"]),
            "total_packages": len(self.data["packages"]),
            "status_counts": status_counts,
            "revenue_by_method": dict(sorted(revenue_by_method.items(), key=lambda x: x[1], reverse=True)),
            "monthly_revenue": self.get_monthly_revenue(6),
            "expiring_soon_list": expiring,
            "trainers_workload": self.get_all_trainers(),
        }
