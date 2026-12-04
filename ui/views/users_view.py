"""
Users & Roles (Admin only): staff accounts, their roles, and what each role may do.
Role checks happen twice: the UI hides/disables actions, and the data layer
(db/json_backend.py / db/mysql_backend.py) refuses them with PermissionDenied.
"""

import customtkinter as ctk
from core.common import ROLES, ROLE_DESCRIPTIONS, PERMISSION_LABELS, role_can
from ui.theme import (
    set_enabled,
    COLORS, F, button, card, entry, page_header, selection_bar, table, section_title,
    style_tree_tags, insert_row, clear_tree, setup_treeview_style,
)
from ui.dialogs import UserModalDialog, ResetPasswordDialog, ConfirmDialog, MessageDialog


class UsersView(ctk.CTkFrame):
    def __init__(self, parent, db, app_controller):
        super().__init__(parent, fg_color="transparent")
        self.db = db
        self.app = app_controller
        self.users_cache = []
        self.build_ui()
        self.refresh_data()

    def build_ui(self):
        actions = page_header(self, "Users & roles", "Staff accounts and what each role is allowed to do.")
        button(actions, "New account", self.add_user, width=130).pack(side="left")

        toolbar = card(self)
        toolbar.pack(fill="x", padx=28, pady=(0, 14))
        self.ent_search = entry(toolbar, placeholder_text="Search by username, name or role")
        self.ent_search.pack(fill="x", padx=14, pady=12)
        self.ent_search.bind("<KeyRelease>", lambda e: self.apply_filters())

        bar, self.lbl_hint = selection_bar(self)
        self.btn_edit = button(bar, "Edit", self.edit_selected, variant="secondary", width=80, height=32)
        self.btn_reset = button(bar, "Reset password", self.reset_selected, variant="warning", width=130, height=32)
        self.btn_delete = button(bar, "Delete", self.delete_selected, variant="danger", width=80, height=32)
        for b in (self.btn_delete, self.btn_reset, self.btn_edit):
            b.pack(side="right", padx=(8, 0))

        wrap, self.tree = table(self, [
            ("id", "ID", 60, "center"),
            ("username", "Username", 150, "w"),
            ("name", "Full name", 240, "w"),
            ("role", "Role", 110, "center"),
            ("access", "Access", 520, "w"),
        ], height=6)
        wrap.pack(fill="x", padx=28, pady=(0, 14))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        # Permission matrix: one row per permission, a ✓ per role
        matrix_card = card(self)
        matrix_card.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        section_title(matrix_card, "Role permissions",
                      "Fixed in common.ROLE_PERMISSIONS and enforced by the data layer").pack(anchor="w", padx=20, pady=(16, 6))
        mwrap, mtree = table(matrix_card, [("perm", "Permission", 300, "w")] +
                             [(r.lower(), r, 110, "center") for r in ROLES])
        mwrap.configure(border_width=0, fg_color="transparent")
        mwrap.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.matrix_tree = mtree

    def refresh_data(self):
        setup_treeview_style()
        style_tree_tags(self.tree)
        style_tree_tags(self.matrix_tree)
        self.users_cache = self.db.get_all_users()
        clear_tree(self.matrix_tree)
        for i, (perm, label) in enumerate(PERMISSION_LABELS.items()):
            insert_row(self.matrix_tree, perm, [label] + ["✓" if role_can(r, perm) else "—" for r in ROLES], i)
        self.apply_filters()

    def focus_search(self):
        self.ent_search.focus_set()
        self.ent_search.select_range(0, "end")

    def apply_filters(self):
        terms = self.ent_search.get().lower().split()
        clear_tree(self.tree)
        shown = 0
        for u in self.users_cache:
            text = f"{u['username']} {u['full_name']} {u['role']}".lower()
            if not all(t in text for t in terms):
                continue
            insert_row(self.tree, u["user_id"], (
                u["user_id"], u["username"], u["full_name"], u["role"], ROLE_DESCRIPTIONS.get(u["role"], ""),
            ), shown)
            shown += 1
        self.shown_count = shown
        self.on_select(None)

    def _selected_user(self):
        selected = self.tree.selection()
        if not selected:
            return None
        uid = int(selected[0])
        return next((u for u in self.users_cache if u["user_id"] == uid), None)

    def on_select(self, event):
        user = self._selected_user()
        me = self.app.current_user["username"] if self.app.current_user else None
        if user:
            you = "  ·  this is you" if user["username"] == me else ""
            self.lbl_hint.configure(text=f"{user['username']}  ·  {user['role']}{you}", text_color=COLORS["text"])
        else:
            counts = {r: sum(1 for u in self.users_cache if u["role"] == r) for r in ROLES}
            summary = ", ".join(f"{n} {r}" for r, n in counts.items())
            self.lbl_hint.configure(text=f"{len(self.users_cache)} accounts ({summary}) · select a row for actions",
                                    text_color=COLORS["text_muted"])
        set_enabled(self.btn_edit, bool(user))
        set_enabled(self.btn_reset, bool(user))
        set_enabled(self.btn_delete, bool(user) and user["username"] != me)

    def add_user(self):
        if UserModalDialog(self.winfo_toplevel(), self.db).result:
            self.app.notify_data_changed()

    def edit_selected(self):
        user = self._selected_user()
        if not user:
            return
        result = UserModalDialog(self.winfo_toplevel(), self.db, user_data=user,
                                 current_username=self.app.current_user["username"]).result
        if result:
            if result["username"] == self.app.current_user["username"]:
                self.app.current_user["full_name"] = result["full_name"]
            self.app.notify_data_changed()

    def reset_selected(self):
        user = self._selected_user()
        if user and ResetPasswordDialog(self.winfo_toplevel(), self.db, user).result:
            MessageDialog(self.winfo_toplevel(), title="Password reset",
                          message=f"'{user['username']}' can now sign in with the new password.")
            self.app.notify_data_changed()

    def delete_selected(self):
        user = self._selected_user()
        if not user:
            return
        confirm = ConfirmDialog(
            self.winfo_toplevel(),
            title="Delete account?",
            message=f"'{user['username']}' ({user['role']}) will no longer be able to sign in.",
            confirm_text="Delete account",
            is_danger=True,
        )
        if not confirm.result:
            return
        try:
            self.db.delete_user(user["user_id"])
        except ValueError as ex:
            MessageDialog(self.winfo_toplevel(), title="Cannot delete", message=str(ex), is_error=True)
            return
        self.app.notify_data_changed()
