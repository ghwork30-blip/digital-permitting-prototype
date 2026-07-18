from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional


DEFAULT_DB_PATH = Path(__file__).parents[1] / "data" / "permit_history.db"


class PermitRepository:
    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _initialise(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS evaluations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id TEXT NOT NULL,
                    submission_sha256 TEXT NOT NULL,
                    rule_pack_id TEXT NOT NULL,
                    rule_pack_version TEXT NOT NULL,
                    overall_status TEXT NOT NULL,
                    created_at_utc TEXT NOT NULL,
                    submission_json TEXT NOT NULL,
                    report_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_evaluations_project
                ON evaluations(project_id, created_at_utc DESC)
                """
            )

    def save(self, submission: dict, report: dict) -> int:
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO evaluations (
                    project_id, submission_sha256, rule_pack_id,
                    rule_pack_version, overall_status, created_at_utc,
                    submission_json, report_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report["project_id"],
                    report["submission_sha256"],
                    report["rule_pack"]["id"],
                    report["rule_pack"]["version"],
                    report["overall_status"],
                    datetime.now(timezone.utc).isoformat(),
                    json.dumps(submission, ensure_ascii=False),
                    json.dumps(report, ensure_ascii=False),
                ),
            )
            return int(cursor.lastrowid)

    def list_evaluations(self, limit: int = 50) -> list[dict]:
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT id, project_id, submission_sha256, rule_pack_id,
                       rule_pack_version, overall_status, created_at_utc
                FROM evaluations
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_evaluation(self, evaluation_id: int) -> Optional[dict]:
        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM evaluations
                WHERE id = ?
                """,
                (evaluation_id,),
            ).fetchone()
        if row is None:
            return None
        result = dict(row)
        result["submission"] = json.loads(result.pop("submission_json"))
        result["report"] = json.loads(result.pop("report_json"))
        return result
