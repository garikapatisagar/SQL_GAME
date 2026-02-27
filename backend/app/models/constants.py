"""Constants for Shadow Query application."""

from typing import List, Dict, Any, Set, Tuple


CASE_BRIEF = (
    "Shadow Query Case File — A production payroll deployment detonated at 02:18 UTC. "
    "Integrity monitors screamed about checksum divergence minutes later, and chat surveillance "
    "flagged a midnight exchange about a hidden branch. You have full read access to the data lake mirrors. "
    "Interrogate the relational evidence, escalate deeper with every correct query, and expose who weaponized "
    "the pipeline."
)

SCHEMA_SUMMARY: List[Dict[str, Any]] = [
    {
        "table": "employees",
        "columns": [
            "emp_id",
            "name",
            "dept",
            "role",
            "access_level",
            "hire_date",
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
        "columns": [
            "deploy_id",
            "commit_id",
            "deployed_by",
            "env",
            "deployed_at",
            "status",
            "notes",
        ],
        "notes": "Delivery pipeline executions. env includes staging/production/etc.",
    },
    {
        "table": "data_audit",
        "columns": [
            "audit_id",
            "table_name",
            "pk_value",
            "change_type",
            "changed_by",
            "change_ts",
            "old_checksum",
            "new_checksum",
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
        "columns": [
            "alert_id",
            "source",
            "severity",
            "trigger_ts",
            "resolved",
            "resolution_ts",
        ],
        "notes": "Telemetry from monitoring systems signalling anomalies.",
    },
]

# SQL Query Validation Constants
DISALLOWED_KEYWORDS: Set[str] = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "GRANT",
    "REVOKE",
    "TRUNCATE",
    "VACUUM",
    "COPY",
    "CALL",
    "DO",
}

DISALLOWED_PHRASES: Set[Tuple[str, str]] = {
    ("FOR", "UPDATE"),
    ("SELECT", "INTO"),
}
