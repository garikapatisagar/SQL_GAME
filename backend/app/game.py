import datetime as dt
import threading
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set

from fastapi import HTTPException, status


@dataclass
class Level:
    id: int
    title: str
    objective: str
    clue: str
    hint: str
    validator: Optional[Callable[[List[Dict[str, Any]]], bool]] = None


@dataclass
class SessionState:
    session_id: str
    created_at: dt.datetime
    unlocked_levels: Set[int] = field(default_factory=set)
    query_log: List[Dict[str, Any]] = field(default_factory=list)


CASE_BRIEF = (
    "Shadow Query Case File — A production payroll deployment detonated at 02:18 UTC. "
    "Integrity monitors screamed about checksum divergence minutes later, and chat surveillance "
    "flagged a midnight exchange about a hidden branch. You have full read access to the data lake mirrors. "
    "Interrogate the relational evidence, escalate deeper with every correct query, and expose who weaponized "
    "the pipeline."
)

SCHEMA_SUMMARY = [
    {
        "table": "employees",
        "columns": [
            "emp_id", "name", "dept", "role", "access_level", "hire_date"
        ],
        "notes": "Directory of all staff, contractors, and their privilege levels.",
    },
    {
        "table": "commits",
        "columns": ["commit_id", "author_id", "commit_ts", "branch", "message"],
        "notes": "Git activity within the data platform org. Timestamps are UTC.",
    },
    {
        "table": "deployments",
        "columns": ["deploy_id", "commit_id", "deployed_by", "env", "deployed_at", "status", "notes"],
        "notes": "Delivery pipeline executions. env includes staging/production/etc.",
    },
    {
        "table": "data_audit",
        "columns": [
            "audit_id", "table_name", "pk_value", "change_type",
            "changed_by", "change_ts", "old_checksum", "new_checksum",
        ],
        "notes": "Audit ledger keyed by table and primary key value snapshots.",
    },
    {
        "table": "chat_logs",
        "columns": ["msg_id", "sender_id", "receiver_id", "message", "chat_ts"],
        "notes": "Monitored direct messages between personnel. UTC timestamps.",
    },
    {
        "table": "incident_reports",
        "columns": ["report_id", "reported_by", "summary", "created_at"],
        "notes": "Formal incident submissions to the response desk.",
    },
    {
        "table": "system_alerts",
        "columns": ["alert_id", "source", "severity", "trigger_ts", "resolved", "resolution_ts"],
        "notes": "Telemetry from monitoring systems signalling anomalies.",
    },
]


def _lower_keys(row: Dict[str, Any]) -> Dict[str, Any]:
    return {str(k).lower(): v for k, v in row.items()}


def _failed_prod_deployment(rows: List[Dict[str, Any]]) -> bool:
    for original in rows:
        row = _lower_keys(original)
        env = row.get("env")
        status = row.get("status")
        deploy_id = row.get("deploy_id")
        if env == "production" and status == "failed" and deploy_id == "DPL4005":
            return True
    return False


def _unauthorized_commit(rows: List[Dict[str, Any]]) -> bool:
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


def _tampered_audit(rows: List[Dict[str, Any]]) -> bool:
    for original in rows:
        row = _lower_keys(original)
        table_name = row.get("table_name")
        changed_by = row.get("changed_by")
        change_ts = row.get("change_ts")
        new_checksum = row.get("new_checksum")
        if table_name == "payroll_ledger" and changed_by == "EMP005" and new_checksum in {"3dcc4829", "1af099c2"}:
            if isinstance(change_ts, dt.datetime) and change_ts.hour == 2:
                return True
    return False


def _late_night_chat(rows: List[Dict[str, Any]]) -> bool:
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


LEVELS: List[Level] = [
    Level(
        id=1,
        title="Level 1 — Deployment Fallout",
        objective="Locate the production deployment that failed and capture which commit triggered it.",
        clue="Ops reports the failure tied to deploy DPL4005 and commit CMT9005 from the clandestine branch.",
        hint="Query deployments where env='production' and status='failed'.",
        validator=_failed_prod_deployment,
    ),
    Level(
        id=2,
        title="Level 2 — Shadow Commits",
        objective="Expose the branch and author behind the unauthorized after-hours commits.",
        clue="Shadow-hotfix was authored by EMP005 long after the change window closed.",
        hint="Inspect commits on the shadow-hotfix branch with timestamps between 00:00-04:00 UTC.",
        validator=_unauthorized_commit,
    ),
    Level(
        id=3,
        title="Level 3 — Corrupted Ledger",
        objective="Prove who altered payroll_ledger batch-17 and what checksum resulted.",
        clue="EMP005 rewrote payroll_ledger batch-17, flipping checksum 9ebdd2a0 to 1af099c2.",
        hint="Combine data_audit with filters on payroll_ledger entries changed near 02:30 UTC.",
        validator=_tampered_audit,
    ),
    Level(
        id=4,
        title="Level 4 — Midnight Signals",
        objective="Uncover the covert chat coordinating the sabotage.",
        clue="A midnight exchange between EMP005 and EMP009 mentions the shadow window and checksum delta.",
        hint="Slice chat_logs for conversations between EMP005 and EMP009 around midnight.",
        validator=_late_night_chat,
    ),
    Level(
        id=5,
        title="Level 5 — Conspiracy Exposed",
        objective="Synthesize the evidence into suspect_id, event_ts, and method for the final report.",
        clue="Join deployments, commits, data_audit, and chat_logs to produce the indictment, then submit it via /api/validate.",
        hint="Construct a CTE that threads commit, deployment, audit drift, and chat intel. Alias columns as suspect_id, event_ts, method.",
        validator=None,
    ),
]


SESSION_STORE: Dict[str, SessionState] = {}
SESSION_LOCK = threading.Lock()


def create_session() -> SessionState:
    session_id = uuid.uuid4().hex
    state = SessionState(session_id=session_id, created_at=dt.datetime.utcnow())
    with SESSION_LOCK:
        SESSION_STORE[session_id] = state
    return state


def get_session(session_id: str) -> SessionState:
    with SESSION_LOCK:
        state = SESSION_STORE.get(session_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found. Restart the case from /api/start.",
        )
    return state


def record_query(state: SessionState, query: str, rowcount: int, error: Optional[str] = None) -> None:
    state.query_log.append(
        {
            "ran_at": dt.datetime.utcnow().isoformat(),
            "query": query,
            "rowcount": rowcount,
            "error": error,
        }
    )


def evaluate_levels(state: SessionState, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    unlocked: List[Dict[str, Any]] = []
    for level in LEVELS:
        if level.id in state.unlocked_levels:
            continue
        if level.validator:
            try:
                if level.validator(rows):
                    state.unlocked_levels.add(level.id)
                    unlocked.append(level_to_payload(level))
            except Exception as exc:  # pragma: no cover - defensive guard
                # Validators should not bring the API down.
                record_query(state, "<validator>", 0, error=str(exc))
        else:
            # Level without validator unlocks when all previous levels are in place
            if all(prev.id in state.unlocked_levels for prev in LEVELS if prev.id < level.id):
                state.unlocked_levels.add(level.id)
                unlocked.append(level_to_payload(level))
    return unlocked


def level_to_payload(level: Level) -> Dict[str, Any]:
    return {
        "id": level.id,
        "title": level.title,
        "objective": level.objective,
        "clue": level.clue,
        "hint": level.hint,
    }


def next_locked_level(state: SessionState) -> Optional[Dict[str, Any]]:
    for level in LEVELS:
        if level.id not in state.unlocked_levels:
            return level_to_payload(level)
    return None
