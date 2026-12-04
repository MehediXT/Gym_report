"""
Automated checks for currency (Taka), role-based access, member search and sign-out.

Run from the project folder:
    .venv/bin/python -m unittest discover -s tests -v
GUI tests need a display (use `xvfb-run -a` on a headless machine).
MySQL tests use a separate throw-away database (GYM_TEST_MYSQL_DB, default
test_gym_ironpulse) and are skipped when MySQL is not reachable. They never touch gym_db.
"""

import os
import sys
import tempfile
import traceback
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from core.common import (  # noqa: E402
    format_taka, parse_taka, role_can, check_permission, PermissionDenied, ROLE_PERMISSIONS,
)
from db.json_backend import GymDatabase  # noqa: E402


# ---------------------------------------------------------------------
# Currency
# ---------------------------------------------------------------------
class CurrencyTests(unittest.TestCase):
    def test_format_taka_uses_bangladeshi_grouping(self):
        self.assertEqual(format_taka(0), "৳0.00")
        self.assertEqual(format_taka(2500), "৳2,500.00")
        self.assertEqual(format_taka(125000.5), "৳1,25,000.50")
        self.assertEqual(format_taka(12345678.9), "৳1,23,45,678.90")
        self.assertEqual(format_taka(22000, 0), "৳22,000")
        self.assertEqual(format_taka(-3000), "-৳3,000.00")
        self.assertEqual(format_taka(None), "৳0.00")

    def test_parse_taka_accepts_common_inputs(self):
        for text, value in [("2500", 2500), ("2,500.50", 2500.5), ("৳ 2,500", 2500),
                            ("Tk 2500", 2500), ("BDT 1,00,000", 100000)]:
            self.assertEqual(parse_taka(text), value, text)
        with self.assertRaises(ValueError):
            parse_taka("abc")


# ---------------------------------------------------------------------
# Role matrix
# ---------------------------------------------------------------------
class RoleMatrixTests(unittest.TestCase):
    def test_admin_can_everything(self):
        for perm in ("user.manage", "data.reset", "member.delete", "billing.void", "revenue.view"):
            self.assertTrue(role_can("Admin", perm))

    def test_manager_runs_the_gym_but_not_accounts(self):
        for perm in ("member.delete", "trainer.salary.view", "package.edit", "billing.void",
                     "revenue.view", "audit.view", "data.export"):
            self.assertTrue(role_can("Manager", perm), perm)
        for perm in ("user.manage", "data.reset"):
            self.assertFalse(role_can("Manager", perm), perm)

    def test_staff_is_front_desk_only(self):
        self.assertEqual(ROLE_PERMISSIONS["Staff"], {"member.add", "member.edit", "billing.record"})
        for perm in ("member.delete", "billing.void", "trainer.salary.view", "revenue.view",
                     "audit.view", "user.manage", "package.edit"):
            self.assertFalse(role_can("Staff", perm), perm)

    def test_unknown_role_has_no_access_and_system_has_all(self):
        self.assertFalse(role_can("Hacker", "member.add"))
        with self.assertRaises(PermissionDenied):
            check_permission("Hacker", "member.add")
        check_permission(None, "user.manage")  # internal call: allowed


# ---------------------------------------------------------------------
# Backend behaviour, shared by the JSON and MySQL backends
# ---------------------------------------------------------------------
class BackendContract:
    def make_db(self):
        raise NotImplementedError

    def setUp(self):
        self.db = self.make_db()
        self.db.set_session_user(None, None)
        self.db.reset_to_demo_data()

    def login(self, username):
        user = self.db.authenticate(username, f"{username}123")
        self.assertIsNotNone(user, username)
        self.db.set_session_user(user["username"], user["role"])
        return user

    # --- currency -----------------------------------------------------
    def test_demo_prices_are_in_taka(self):
        fees = {p["package_name"]: p["fee"] for p in self.db.get_all_packages()}
        self.assertEqual(fees["Monthly Starter"], 2500)
        self.assertEqual(fees["Annual VIP Champion"], 22000)
        salaries = sorted(t["monthly_salary"] for t in self.db.get_all_trainers())
        self.assertEqual(salaries, [28000, 30000, 32000, 35000, 40000])

    def test_demo_data_is_bangladeshi(self):
        from core.common import PAYMENT_METHODS
        members = self.db.get_all_members_detailed()
        self.assertIn("Rafiqul Islam", [m["full_name"] for m in members])
        for person in members + self.db.get_all_trainers():
            digits = "".join(c for c in person["phone"] if c.isdigit())
            self.assertRegex(person["phone"], r"^01[3-9]\d{8}$", person["full_name"])  # e.g. 01877012819
        methods = {s["payment_method"] for s in self.db.get_all_subscriptions_detailed()}
        self.assertTrue({"bKash", "Nagad", "Rocket"} <= methods)
        self.assertTrue(methods <= set(PAYMENT_METHODS))
        self.assertEqual(self.db.authenticate("admin", "admin123")["full_name"], "Tanvir Ahmed")
        self.assertEqual(len(members), 30)
        statuses = {m["status"] for m in members}
        self.assertTrue({"Active", "Expiring Soon", "Expired"} <= statuses, statuses)

    def test_seed_sql_matches_demo_data(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_seed_sql
        with open(os.path.join(ROOT, "sql", "seed.sql"), encoding="utf-8") as f:
            self.assertEqual(f.read(), build_seed_sql.build(),
                             "sql/seed.sql is out of date: run python tools/build_seed_sql.py")

    def test_same_phone_written_differently_is_a_duplicate(self):
        from core.common import normalize_phone
        for spelling in ("01877-012819", "01877 012819", "+880 1877-012819", "8801877012819"):
            self.assertEqual(normalize_phone(spelling), "01877012819")
        self.login("staff")
        taken = self.db.get_member_by_id(1001)["phone"]                       # stored as 01XXXXXXXXX
        with self.assertRaises(ValueError):
            self.db.add_member("Copy Cat", f"+880 {taken[1:5]}-{taken[5:]}", "copy@gmail.com", "Male", "2025-01-01")

    def test_audit_log_uses_taka_sign(self):
        self.login("staff")
        self.db.add_subscription(1001, 1, "2030-01-01", 2500, "Cash")
        self.login("admin")
        details = self.db.get_audit_log(5)[0]["details"]
        self.assertIn("৳2,500.00", details)
        self.assertNotIn("$", details)

    # --- staff --------------------------------------------------------
    def test_staff_can_register_and_take_payments(self):
        self.login("staff")
        m = self.db.add_member("Rahim Uddin", "+880 1711-000111", "rahim@example.com", "Male", "2026-01-01")
        sub = self.db.add_subscription(m["member_id"], 1, "2026-01-01", 2500, "Cash")
        self.assertEqual(float(sub["amount_paid"]), 2500)

    def test_staff_is_blocked_by_the_data_layer(self):
        self.login("staff")
        blocked = [
            lambda: self.db.delete_member(1001),
            lambda: self.db.delete_subscription(5001),
            lambda: self.db.add_trainer("X Y", "+880 1700-000000", "Yoga & Pilates", 20000, "2026-01-01"),
            lambda: self.db.update_package(1, "Monthly Starter", 30, 1, ""),
            lambda: self.db.get_audit_log(),
            lambda: self.db.get_all_users(),
            lambda: self.db.add_user("evil", "Evil", "Admin", "secret123"),
            lambda: self.db.reset_to_demo_data(),
        ]
        for action in blocked:
            with self.assertRaises(PermissionDenied):
                action()
        self.assertIsNotNone(self.db.get_member_by_id(1001))

    # --- manager ------------------------------------------------------
    def test_manager_manages_gym_but_not_accounts(self):
        self.login("manager")
        self.db.update_package(1, "Monthly Starter", 30, 2800, "")
        self.assertGreater(self.db.delete_member(1007), 0)
        self.assertTrue(self.db.get_audit_log())
        for action in (self.db.get_all_users, self.db.reset_to_demo_data,
                       lambda: self.db.add_user("m2", "Manager Two", "Manager", "secret123")):
            with self.assertRaises(PermissionDenied):
                action()

    # --- admin: account management -----------------------------------
    def test_admin_user_lifecycle(self):
        self.login("admin")
        new = self.db.add_user("rahim.desk", "Rahim Uddin", "Staff", "desk1234")
        self.assertEqual(new["role"], "Staff")
        with self.assertRaises(ValueError):
            self.db.add_user("rahim.desk", "Duplicate", "Staff", "desk1234")
        with self.assertRaises(ValueError):
            self.db.add_user("x", "Too short", "Staff", "desk1234")        # bad username
        with self.assertRaises(ValueError):
            self.db.add_user("shortpw", "Short pw", "Staff", "123")         # short password
        with self.assertRaises(ValueError):
            self.db.add_user("badrole", "Bad role", "Owner", "desk1234")    # unknown role

        self.assertEqual(self.db.authenticate("rahim.desk", "desk1234")["role"], "Staff")
        self.db.update_user(new["user_id"], "Rahim Uddin", "Manager")
        self.assertEqual(self.db.authenticate("rahim.desk", "desk1234")["role"], "Manager")
        self.db.reset_user_password(new["user_id"], "newpass99")
        self.assertIsNone(self.db.authenticate("rahim.desk", "desk1234"))
        self.assertIsNotNone(self.db.authenticate("rahim.desk", "newpass99"))
        self.db.delete_user(new["user_id"])
        self.assertIsNone(self.db.authenticate("rahim.desk", "newpass99"))
        actions = {e["action"] for e in self.db.get_audit_log(50)}
        self.assertTrue({"USER_ADDED", "USER_UPDATED", "USER_DELETED", "PASSWORD_CHANGED"} <= actions)

    def test_admin_lockout_protection(self):
        admin = self.login("admin")
        with self.assertRaises(ValueError):
            self.db.delete_user(admin["user_id"])                       # not yourself
        with self.assertRaises(ValueError):
            self.db.update_user(admin["user_id"], "Me", "Staff")        # not your own role
        self.db.set_session_user("someone_else", "Admin")
        with self.assertRaises(ValueError):
            self.db.update_user(admin["user_id"], "Me", "Staff")        # last Admin
        with self.assertRaises(ValueError):
            self.db.delete_user(admin["user_id"])                       # last Admin

    def test_everyone_can_change_their_own_password(self):
        self.login("staff")
        with self.assertRaises(ValueError):
            self.db.change_own_password("staff", "wrong", "newpass1")
        self.db.change_own_password("staff", "staff123", "newpass1")
        self.assertIsNotNone(self.db.authenticate("staff", "newpass1"))

    def test_demo_reset_keeps_created_accounts(self):
        self.login("admin")
        self.db.add_user("keepme", "Keep Me", "Staff", "keep1234")
        self.db.reset_to_demo_data()
        self.assertIsNotNone(self.db.authenticate("keepme", "keep1234"))
        self.assertIsNotNone(self.db.authenticate("admin", "admin123"))


class JsonBackendTests(BackendContract, unittest.TestCase):
    def make_db(self):
        self._tmp = tempfile.TemporaryDirectory()
        return GymDatabase(os.path.join(self._tmp.name, "data.json"))

    def tearDown(self):
        self._tmp.cleanup()


def _mysql_db():
    from db.mysql_backend import MySQLGymDatabase
    name = os.environ.get("GYM_TEST_MYSQL_DB", "test_gym_ironpulse")
    if not name.startswith("test"):
        raise RuntimeError("Refusing to run tests against a non-test database")
    import mysql.connector
    conn = mysql.connector.connect(user=os.environ.get("GYM_DB_USER", "gym_app"),
                                   password=os.environ.get("GYM_DB_PASSWORD", "gym_pass"),
                                   host="localhost", use_pure=True, connection_timeout=3)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4")
    conn.close()
    return MySQLGymDatabase(user=os.environ.get("GYM_DB_USER", "gym_app"),
                            password=os.environ.get("GYM_DB_PASSWORD", "gym_pass"), database=name)


try:
    _mysql_db().conn.close()
    MYSQL_SKIP = None
except Exception as e:  # pragma: no cover - depends on the machine
    MYSQL_SKIP = f"MySQL test database unavailable: {e}"


@unittest.skipIf(MYSQL_SKIP, MYSQL_SKIP or "")
class MySQLBackendTests(BackendContract, unittest.TestCase):
    def make_db(self):
        return _mysql_db()

    def setUp(self):
        super().setUp()
        # Remove accounts other tests created so every test starts from the demo users
        self.db._execute("DELETE FROM users WHERE username NOT IN ('admin', 'manager', 'staff')")
        self.db._execute("UPDATE users SET password_hash = SHA2(CONCAT(username, '123'), 256), "
                         "role = CASE username WHEN 'admin' THEN 'Admin' WHEN 'manager' THEN 'Manager' ELSE 'Staff' END")

    def tearDown(self):
        self.db.conn.close()


# ---------------------------------------------------------------------
# GUI: sign-out, role-specific screens, member search
# ---------------------------------------------------------------------
def _display_available():
    if not os.environ.get("DISPLAY") and sys.platform.startswith("linux"):
        return False
    try:
        import tkinter
        tkinter.Tk().destroy()
        return True
    except Exception:
        return False


@unittest.skipUnless(_display_available(), "no display (run with xvfb-run -a)")
class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        os.environ["GYM_DB_BACKEND"] = "json"
        import db.json_backend as database
        cls._orig_defaults = database.GymDatabase.__init__.__defaults__
        database.GymDatabase.__init__.__defaults__ = (os.path.join(cls._tmp.name, "gui.json"),)
        import main

        class AutoConfirm:
            def __init__(self, *a, **k):
                self.result = True

        cls.main = main
        cls._orig_confirm = main.ConfirmDialog
        main.ConfirmDialog = AutoConfirm

    @classmethod
    def tearDownClass(cls):
        import db.json_backend as database
        database.GymDatabase.__init__.__defaults__ = cls._orig_defaults
        cls.main.ConfirmDialog = cls._orig_confirm
        cls._tmp.cleanup()

    def setUp(self):
        self.errors = []
        self.app = self.main.GymApp()
        self.app.geometry("1320x840")
        self.app.report_callback_exception = lambda et, ev, tb: self.errors.append(
            "".join(traceback.format_exception(et, ev, tb)))
        self.pump()

    def tearDown(self):
        self.pump()
        self.app.on_close()
        self.assertEqual(self.errors, [], "\n".join(self.errors))

    def pump(self, n=40):
        for _ in range(n):
            self.app.update()

    def login(self, username):
        lv = self.app.login_view
        lv.ent_user.delete(0, "end")
        lv.ent_user.insert(0, username)
        lv.ent_pass.delete(0, "end")
        lv.ent_pass.insert(0, f"{username}123")
        lv.perform_login()
        self.pump()
        self.assertIsNotNone(self.app.current_user, f"login failed for {username}")

    def logout(self):
        self.app.logout()
        self.pump()
        self.assertIsNone(self.app.current_user)

    def test_login_page_has_no_role_shortcuts(self):
        import customtkinter as ctk
        def buttons(w):
            for c in w.winfo_children():
                if isinstance(c, ctk.CTkButton):
                    yield c.cget("text")
                yield from buttons(c)
        self.assertEqual(list(buttons(self.app.login_view)), ["Sign in"])
        self.assertFalse(hasattr(self.app.login_view, "fill_demo"))
        lv = self.app.login_view
        lv.ent_user.insert(0, "admin")
        lv.ent_pass.insert(0, "wrong-password")
        lv.perform_login()
        self.assertIsNone(self.app.current_user)
        self.assertIn("Invalid", lv.lbl_error.cget("text"))

    # --- sign-out -----------------------------------------------------
    def test_login_page_fills_window_after_sign_out(self):
        full = self.app.login_view.winfo_width()
        for user in ("admin", "manager", "staff", "admin"):
            self.login(user)
            for key in list(self.app.views):
                self.app.navigate_to(key)
                self.pump(5)
            self.logout()
            self.assertEqual(self.app.login_view.winfo_width(), full, f"login page squashed after {user} signed out")
            self.assertEqual(self.app.views, {})
            self.assertEqual(self.app.bind_all("<Button-4>"), "", "stale scroll handlers left behind")
            self.assertEqual(self.app.bind("<Control-f>"), "", "Ctrl+F still bound after sign-out")

    def test_refresh_after_sign_out_is_harmless(self):
        self.login("admin")
        self.logout()
        self.app.notify_data_changed()
        self.app.navigate_to("members")
        self.pump()

    # --- roles in the UI ----------------------------------------------
    def test_navigation_per_role(self):
        expected = {
            "admin": {"dashboard", "members", "trainers", "packages", "billing", "activity", "users"},
            "manager": {"dashboard", "members", "trainers", "packages", "billing", "activity"},
            "staff": {"dashboard", "members", "trainers", "packages", "billing"},
        }
        for user, pages in expected.items():
            self.login(user)
            self.assertEqual(set(self.app.nav_items), pages, user)
            self.assertEqual(set(self.app.views), pages, user)
            self.logout()

    def test_staff_does_not_see_revenue_or_salaries(self):
        self.login("staff")
        dash = self.app.views["dashboard"]
        self.assertNotIn("revenue", dash.kpi)
        self.assertIsNone(dash.chart)
        self.assertNotIn("salary", dash.wl_tree["columns"])
        trainers = self.app.views["trainers"]
        self.assertNotIn("salary", trainers.tree["columns"])
        self.assertNotIn("payroll", trainers.kpi)
        self.logout()
        self.login("manager")
        self.assertIn("revenue", self.app.views["dashboard"].kpi)
        self.assertIn("salary", self.app.views["trainers"].tree["columns"])
        self.assertTrue(self.app.views["dashboard"].kpi["revenue"][0].cget("text").startswith("৳"))

    def test_users_page_lists_accounts_and_matrix(self):
        self.login("admin")
        users = self.app.views["users"]
        self.app.navigate_to("users")
        self.pump()
        self.assertEqual(len(users.tree.get_children()), 3)
        self.assertGreater(len(users.matrix_tree.get_children()), 10)
        users.ent_search.insert(0, "manager")
        users.apply_filters()
        self.assertEqual(len(users.tree.get_children()), 1)

    # --- member search ------------------------------------------------
    def search(self, text):
        view = self.app.views["members"]
        view.ent_search.delete(0, "end")
        if text:
            view.ent_search.insert(0, text)
        view.apply_filters()
        return [view.tree.raw_rows[i][1] for i in view.tree.get_children()]

    def test_member_search(self):
        self.login("staff")
        self.app.navigate_to("members")
        self.pump()
        from db.demo_data import DEMO_MEMBERS
        self.assertEqual(len(self.search("")), len(DEMO_MEMBERS))
        self.assertEqual(self.search("tasnim"), ["Tasnim Ferdous"])
        self.assertIn("Mahmudul Hasan", self.search("1003"))                    # member ID
        self.assertEqual(self.search("#1003"), ["Mahmudul Hasan"])
        phone = next(m[2] for m in DEMO_MEMBERS if m[0] == 1009)                # e.g. 01714126878
        self.assertEqual(self.search(phone), ["Ashikur Rahman Shuvo"])
        self.assertEqual(self.search(f"{phone[:5]}-{phone[5:]}"), ["Ashikur Rahman Shuvo"])  # typed with a dash
        nadia = sorted(m[1] for m in DEMO_MEMBERS if m[8] == 104)               # trainer Nadia Islam
        self.assertEqual(sorted(self.search("nadia")), nadia)
        self.assertIn("Rafiqul Islam", self.search("annual"))                    # plan
        self.assertEqual(sorted(self.search("chowdhury")), ["Imran Chowdhury", "Mim Chowdhury"])
        self.assertEqual(self.search("mim chowdhury"), ["Mim Chowdhury"])        # all words must match
        self.assertEqual(self.search("zzzz"), [])
        view = self.app.views["members"]
        self.assertIn("No members match", view.lbl_selected_info.cget("text"))
        view.clear_search()
        self.assertEqual(len(view.tree.get_children()), len(DEMO_MEMBERS))
        # Ctrl+F handler focuses the search box
        self.app.focus_search()
        self.pump()


if __name__ == "__main__":
    unittest.main(verbosity=2)
