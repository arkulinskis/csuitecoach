"""Shared server helpers: time, permissions, input cleaning, rate limits, app settings.

Every other server module imports this as `from . import common as C`.
Rules every callable follows:
  - check who is calling (C.me() / C.require_user() / C.require_admin()) before touching data
  - return JSON-friendly values only (dicts, lists, str, numbers, bools, None); dates via C.iso()
  - expected problems return C.fail("Message the user can read"); the page shows it
"""
import datetime as dt
import re

import anvil.server
import anvil.users
from anvil.tables import TransactionConflict, app_tables


def now():
    return dt.datetime.now(dt.timezone.utc)


def aware(v):
    """A datetime with a time zone (Anvil may hand back naive UTC datetimes)."""
    return v.replace(tzinfo=dt.timezone.utc) if v is not None and v.tzinfo is None else v


def iso(v):
    """date/datetime -> ISO string (datetimes in UTC), anything else unchanged."""
    if isinstance(v, dt.datetime):
        if v.tzinfo is None:
            v = v.replace(tzinfo=dt.timezone.utc)
        return v.astimezone(dt.timezone.utc).isoformat()
    if isinstance(v, dt.date):
        return v.isoformat()
    return v


def fail(message):
    return {"ok": False, "error": message}


def ok(**data):
    data["ok"] = True
    return data


def text(value, limit=200, multiline=False):
    """Clean user text: str, trimmed, length-capped; single-line unless multiline."""
    s = "" if value is None else str(value)
    s = s.replace("\r\n", "\n").strip()
    if not multiline:
        s = re.sub(r"\s+", " ", s)
    else:
        s = re.sub(r"\n{3,}", "\n\n", s)
    return s[:limit]


def me():
    return anvil.users.get_user()


def require_user():
    u = anvil.users.get_user()
    if u is None:
        raise anvil.server.PermissionDenied("Please sign in first.")
    return u


def is_admin(user):
    return bool(user is not None and user["is_admin"])


def require_admin():
    u = require_user()
    if not is_admin(u):
        raise anvil.server.PermissionDenied("Only admins can do that.")
    return u


NAMELESS = "A member"


def name_of(user):
    """The name others may see: the one the person typed. Never made from an email address (2026-12-26)."""
    if user is None:
        return "Someone"
    return user["display_name"] or NAMELESS


def row_by_id(table, row_id):
    """get_by_id that returns None for a missing or malformed id (ids come from the browser)."""
    if not isinstance(row_id, str) or not row_id:
        return None
    try:
        return table.get_by_id(row_id)
    except TransactionConflict:
        raise          # two saves at once: Anvil runs the function again; hiding it would lose one of them
    except Exception:
        return None


def whole(value, low, high, default):
    """A whole number from the browser, kept between low and high; anything else becomes the default."""
    try:
        n = int(value)
    except (TypeError, ValueError, OverflowError):
        return default
    return max(low, min(high, n))


def day(value, low, high):
    """A date from the browser ('2026-12-27') between two dates, or None."""
    try:
        d = dt.date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None
    return d if low <= d <= high else None


def fields(value, limits):
    """The known text fields of a form, cleaned and cut: limits = {name: length}. Anything else is dropped."""
    value = value if isinstance(value, dict) else {}
    return {k: text(value.get(k), n, multiline=n > 200) for k, n in limits.items()}


def first_name(user):
    """The first word of the name the person typed, or "A member". Never made from an email address."""
    typed = (user["display_name"] or "").strip() if user is not None else ""
    return typed.split(" ")[0] if typed else NAMELESS


def rate_limited(key, limit, seconds):
    """True if this browser session already did `key` `limit` times in the last `seconds`."""
    stamp = now()
    store = "rate_" + key
    recent = [t for t in (anvil.server.session.get(store) or [])
              if (stamp - dt.datetime.fromisoformat(t)).total_seconds() < seconds]
    if len(recent) >= limit:
        return True
    getattr(anvil.server, "session")[store] = recent + [stamp.isoformat()]
    return False


def get_setting(key, default=None):
    row = app_tables.app_settings.get(key=key)
    return default if row is None else row["value"]


def set_setting(key, value):
    row = app_tables.app_settings.get(key=key)
    if row is None:
        app_tables.app_settings.add_row(key=key, value=value)
    else:
        row["value"] = value
