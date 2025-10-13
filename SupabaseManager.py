import hashlib  # noqa: F401

# Safe defaults used by the helper functions in this module when the
# repository-level constants are not available. These are conservative
# and match the field names used elsewhere in the codebase.
# Marked with noqa:F821 for linters that may analyze this file in isolation
# (the runtime may also provide the same symbols from a different module).
T_USERS = "utilisateurs"  # noqa: F821
USERS_FIELDS = {  # noqa: F821
    "username": ("username",),
    "password": ("password",),
    "niveau": ("niveau_acces",),
}


def update_user(self, username, new_password=None, new_niveau=None):
    if not self.sb:
        return False, "Supabase non initialisé"
    username = (username or "").strip()
    if not username:
        return False, "Identifiant manquant"

    updates = {}
    if new_password not in (None, ""):
        hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
        updates[USERS_FIELDS["password"][0]] = hashed
    if new_niveau is not None:
        try:
            updates[USERS_FIELDS["niveau"][0]] = int(new_niveau)
        except Exception:
            pass

    if not updates:
        return True, None  # rien à changer

    try:
        # noqa: F821 - T_USERS / USERS_FIELDS are provided as module-level constants
        # and may also be injected by runtime configuration in some setups.
        self.sb.table(T_USERS).update(updates).eq(
            USERS_FIELDS["username"][0], username
        ).execute()  # noqa: F821
        return True, None
    except Exception as e:
        return False, str(e)


def delete_user(self, username):
    if not self.sb:
        return False, "Supabase non initialisé"
    username = (username or "").strip()
    if not username:
        return False, "Identifiant manquant"
    try:
        # noqa: F821 - see note above
        self.sb.table(T_USERS).delete().eq(
            USERS_FIELDS["username"][0], username
        ).execute()  # noqa: F821
        return True, None
    except Exception as e:
        return False, str(e)
