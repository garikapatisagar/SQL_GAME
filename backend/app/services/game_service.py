"""Game logic service."""

import datetime as dt
from typing import Any, Dict, List, Optional

from app.core.exceptions import LevelNotUnlockedException, ValidationException
from app.core.logging_config import get_logger
from app.models.constants import CASE_BRIEF, SCHEMA_SUMMARY
from app.models.domain import Level, SessionState
from app.validators.level_validators import (
    validate_failed_prod_deployment,
    validate_late_night_chat,
    validate_tampered_audit,
    validate_unauthorized_commit,
)

logger = get_logger(__name__)


class GameService:
    """Service for managing game logic and level progression."""

    def __init__(self) -> None:
        self.levels = self._initialize_levels()
        self.case_brief = CASE_BRIEF
        self.schema_summary = SCHEMA_SUMMARY

    def _initialize_levels(self) -> List[Level]:
        """
        Initialize all game levels.

        Returns:
            List of Level objects
        """
        return [
            Level(
                id=1,
                title="Level 1 — Deployment Fallout",
                objective="Locate the production deployment that failed and capture which commit triggered it.",
                clue="Ops reports the failure tied to deploy DPL4005 and commit CMT9005 from the clandestine branch.",
                hint="Query deployments where env='production' and status='failed'.",
                validator=validate_failed_prod_deployment,
            ),
            Level(
                id=2,
                title="Level 2 — Shadow Commits",
                objective="Expose the branch and author behind the unauthorized after-hours commits.",
                clue="Shadow-hotfix was authored by EMP005 long after the change window closed.",
                hint="Inspect commits on the shadow-hotfix branch with timestamps between 00:00-04:00 UTC.",
                validator=validate_unauthorized_commit,
            ),
            Level(
                id=3,
                title="Level 3 — Corrupted Ledger",
                objective="Prove who altered payroll_ledger batch-17 and what checksum resulted.",
                clue="EMP005 rewrote payroll_ledger batch-17, flipping checksum 9ebdd2a0 to 1af099c2.",
                hint="Combine data_audit with filters on payroll_ledger entries changed near 02:30 UTC.",
                validator=validate_tampered_audit,
            ),
            Level(
                id=4,
                title="Level 4 — Midnight Signals",
                objective="Uncover the covert chat coordinating the sabotage.",
                clue="A midnight exchange between EMP005 and EMP009 mentions the shadow window and checksum delta.",
                hint="Slice chat_logs for conversations between EMP005 and EMP009 around midnight.",
                validator=validate_late_night_chat,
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

    def get_level_overview(self) -> List[Dict[str, Any]]:
        """
        Get overview of all levels.

        Returns:
            List of level overview dictionaries
        """
        return [level.to_overview_dict() for level in self.levels]

    def get_level_by_id(self, level_id: int) -> Optional[Level]:
        """
        Get a level by its ID.

        Args:
            level_id: Level identifier

        Returns:
            Level object or None if not found
        """
        return next((lvl for lvl in self.levels if lvl.id == level_id), None)

    def evaluate_levels(
        self, state: SessionState, rows: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Evaluate query results against level validators and unlock new levels.

        Args:
            state: Current session state
            rows: Query result rows

        Returns:
            List of newly unlocked level dictionaries
        """
        unlocked: List[Dict[str, Any]] = []

        for level in self.levels:
            if state.is_level_unlocked(level.id):
                continue

            if level.validator:
                try:
                    if level.validator(rows):
                        state.unlock_level(level.id)
                        unlocked.append(level.to_dict())
                        logger.info(
                            f"Level {level.id} unlocked for session {state.session_id}"
                        )
                except Exception as exc:
                    # Validators should not bring the API down
                    logger.error(
                        f"Validator error for level {level.id}: {exc}", exc_info=True
                    )
                    state.add_query_log("<validator>", 0, error=str(exc))
            else:
                # Level without validator unlocks when all previous levels are complete
                if all(
                    state.is_level_unlocked(prev.id)
                    for prev in self.levels
                    if prev.id < level.id
                ):
                    state.unlock_level(level.id)
                    unlocked.append(level.to_dict())
                    logger.info(
                        f"Level {level.id} unlocked for session {state.session_id}"
                    )

        return unlocked

    def get_next_locked_level(self, state: SessionState) -> Optional[Dict[str, Any]]:
        """
        Get the next locked level for hint display.

        Args:
            state: Current session state

        Returns:
            Next locked level dictionary or None if all unlocked
        """
        for level in self.levels:
            if not state.is_level_unlocked(level.id):
                return level.to_dict()
        return None

    def validate_final_result(self, row: Dict[str, Any]) -> bool:
        """
        Validate the final indictment result.

        Args:
            row: Query result row

        Returns:
            True if validation passes

        Raises:
            ValidationException: If validation fails
        """
        lowered = {k.lower(): v for k, v in row.items()}

        # Validate suspect ID
        suspect = lowered.get("suspect_id") or lowered.get("suspect")
        if suspect != "EMP005":
            return False

        # Validate event timestamp
        event_ts = lowered.get("event_ts") or lowered.get("timestamp")
        event_dt: dt.datetime | None

        if isinstance(event_ts, str):
            try:
                event_dt = dt.datetime.fromisoformat(event_ts.replace("Z", "+00:00"))
            except ValueError:
                event_dt = None
        elif isinstance(event_ts, dt.datetime):
            event_dt = event_ts
        else:
            event_dt = None

        if not event_dt:
            return False

        target_date = dt.date(2024, 4, 22)
        if event_dt.date() != target_date or event_dt.hour != 2:
            return False

        # Validate method contains required terms
        method_value = lowered.get("method") or ""
        if not isinstance(method_value, str):
            return False

        method_lower = method_value.lower()
        required_terms = ["checksum", "shadow", "payroll"]
        hits = [term for term in required_terms if term in method_lower]
        if len(hits) < 2:
            return False

        return True

    def check_level_5_unlocked(self, state: SessionState) -> None:
        """
        Check if Level 5 is unlocked.

        Args:
            state: Current session state

        Raises:
            LevelNotUnlockedException: If Level 5 is not unlocked
        """
        if not state.is_level_unlocked(5):
            raise LevelNotUnlockedException(5)
