"""Level validation logic for game progression."""

import datetime as dt
from typing import Any, Dict, List


def _lower_keys(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert all keys in a dictionary to lowercase.

    Args:
        row: Dictionary with potentially mixed-case keys

    Returns:
        Dictionary with lowercase keys
    """
    return {str(k).lower(): v for k, v in row.items()}


def validate_failed_prod_deployment(rows: List[Dict[str, Any]]) -> bool:
    """
    Validate Level 1: Failed production deployment (DPL4005).

    Args:
        rows: Query result rows

    Returns:
        True if validation passes, False otherwise
    """
    for original in rows:
        row = _lower_keys(original)
        env = row.get("env")
        status = row.get("status")
        deploy_id = row.get("deploy_id")
        if env == "production" and status == "failed" and deploy_id == "DPL4005":
            return True
    return False


def validate_unauthorized_commit(rows: List[Dict[str, Any]]) -> bool:
    """
    Validate Level 2: Unauthorized shadow-hotfix commit by EMP005.

    Args:
        rows: Query result rows

    Returns:
        True if validation passes, False otherwise
    """
    for original in rows:
        row = _lower_keys(original)
        branch = row.get("branch") or ""
        author = row.get("author_id")
        commit_id = row.get("commit_id")
        ts = row.get("commit_ts")

        if commit_id == "CMT9005" and "shadow-hotfix" in branch and author == "EMP005":
            # Validate late-night window (00:00-04:00 UTC)
            if isinstance(ts, dt.datetime):
                if 0 <= ts.hour < 4:
                    return True
            else:
                return True
    return False


def validate_tampered_audit(rows: List[Dict[str, Any]]) -> bool:
    """
    Validate Level 3: Payroll ledger tampering with checksum mutation.

    Args:
        rows: Query result rows

    Returns:
        True if validation passes, False otherwise
    """
    for original in rows:
        row = _lower_keys(original)
        table_name = row.get("table_name")
        changed_by = row.get("changed_by")
        change_ts = row.get("change_ts")
        new_checksum = row.get("new_checksum")

        if (
            table_name == "payroll_ledger"
            and changed_by == "EMP005"
            and new_checksum in {"3dcc4829", "1af099c2"}
        ):
            if isinstance(change_ts, dt.datetime) and change_ts.hour == 2:
                return True
    return False


def validate_late_night_chat(rows: List[Dict[str, Any]]) -> bool:
    """
    Validate Level 4: Covert chat between EMP005 and EMP009.

    Args:
        rows: Query result rows

    Returns:
        True if validation passes, False otherwise
    """
    for original in rows:
        row = _lower_keys(original)
        sender = row.get("sender_id")
        receiver = row.get("receiver_id")
        chat_ts = row.get("chat_ts")
        message = (row.get("message") or "").lower()

        if sender in {"EMP005", "EMP009"} and receiver in {"EMP005", "EMP009"}:
            if isinstance(chat_ts, dt.datetime) and 0 <= chat_ts.hour <= 2:
                keywords = ["checksum", "shadow", "window"]
                if any(keyword in message for keyword in keywords):
                    return True
    return False
