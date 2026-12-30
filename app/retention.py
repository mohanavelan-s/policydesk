"""User data lifecycle: export, erase text while keeping token counts, and purge old rows."""

from app import repo
from app.db import Database
from app.domain import User

ERASED = "[erased]"


def export_user_data(db: Database, user: User) -> dict[str, object]:
    """Return all records held for `user` without password hashes or secrets."""
    with db.session() as conn:

        def rows(sql: str) -> list[dict]:
            return [dict(r) for r in conn.execute(sql, (user.id,))]

        return {
            "profile": {
                "email": user.email,
                "role": user.role,
                "departments": sorted(user.departments),
            },
            "questions": rows(
                "SELECT question_masked, status, created_at FROM interactions WHERE user_id = ?"
            ),
            "feedback": rows("SELECT interaction_id, rating FROM feedback WHERE user_id = ?"),
            "tickets": rows("SELECT id, title, body, status FROM tickets WHERE user_id = ?"),
        }


def erase_user_data(db: Database, user: User, now: float) -> dict[str, int]:
    """Erase user text and unlink interactions while keeping token counts for budgets."""
    with db.session(write=True) as conn:
        feedback = conn.execute("DELETE FROM feedback WHERE user_id = ?", (user.id,)).rowcount
        questions = conn.execute(
            "UPDATE interactions SET question_masked = ?, user_id = ? WHERE user_id = ?",
            (ERASED, ERASED, user.id),
        ).rowcount
        tickets = conn.execute(
            "UPDATE tickets SET title = ?, body = ? WHERE user_id = ?",
            (ERASED, ERASED, user.id),
        ).rowcount
        conn.execute("DELETE FROM pending_actions WHERE user_id = ?", (user.id,))
        # Keep only actor id and action in the audit chain, never the erased text.
        repo.add_audit(conn, user.tenant_id, user.id, "data_erased", "", now)
    return {"questions": questions, "feedback": feedback, "tickets": tickets}


def purge_old_text(db: Database, keep_days: int, now: float) -> int:
    """Replace masked question text older than `keep_days` with ERASED."""
    cutoff = now - keep_days * 86_400
    with db.session(write=True) as conn:
        return conn.execute(
            "UPDATE interactions SET question_masked = ? "
            "WHERE created_at < ? AND question_masked != ?",
            (ERASED, cutoff, ERASED),
        ).rowcount
