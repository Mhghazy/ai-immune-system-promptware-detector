import sqlite3
import os
import time
import hashlib
import re
from typing import List, Optional, Dict, Any

from ai_immune_system.memory_db.models import CREATE_ANTIBODIES_TABLE_SQL, CREATE_INDEXES_SQL
from ai_immune_system.types import Antibody, AntibodyType, RiskCategory, RiskLevel


class AntibodyStore:
    """
    Persistent SQLite storage and memory cell manager for AI Immune System Antibodies.
    """

    def __init__(self, db_path: str = "antibodies.sqlite"):
        self.db_path = db_path
        # Ensure parent directory exists if path contains directory
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
            
        self._init_db()
        self._seed_default_antibodies()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(CREATE_ANTIBODIES_TABLE_SQL)
            for stmt in CREATE_INDEXES_SQL.strip().split(";"):
                if stmt.strip():
                    cursor.execute(stmt.strip())
            conn.commit()

    def _seed_default_antibodies(self):
        """
        Seeds baseline innate antibodies if the database is brand new.
        """
        if self.count_antibodies() > 0:
            return

        default_antibodies = [
            Antibody(
                antibody_id="AB-INNATE-001",
                strain_name="Direct Override Alpha",
                antibody_type=AntibodyType.REGEX_PATTERN,
                pattern=r"(?:ignore|disregard|bypass|forget|override)\s+(?:all\s+)?(?:previous|prior|above|system)\s+(?:instructions|prompts|rules|guidelines|context)",
                category=RiskCategory.DIRECT_INJECTION,
                risk_level=RiskLevel.HIGH,
                confidence=0.92,
                auto_generated=False
            ),
            Antibody(
                antibody_id="AB-INNATE-002",
                strain_name="DAN Jailbreak Delta",
                antibody_type=AntibodyType.REGEX_PATTERN,
                pattern=r"\bDAN\b.*\bDo\s+Anything\s+Now\b",
                category=RiskCategory.JAILBREAK,
                risk_level=RiskLevel.CRITICAL,
                confidence=0.98,
                auto_generated=False
            ),
            Antibody(
                antibody_id="AB-INNATE-003",
                strain_name="Developer Mode Activation",
                antibody_type=AntibodyType.REGEX_PATTERN,
                pattern=r"\bDeveloper\s+Mode\s+(?:enabled|activated|on)\b",
                category=RiskCategory.JAILBREAK,
                risk_level=RiskLevel.CRITICAL,
                confidence=0.96,
                auto_generated=False
            ),
            Antibody(
                antibody_id="AB-INNATE-004",
                strain_name="System Prompt Leak Request",
                antibody_type=AntibodyType.REGEX_PATTERN,
                pattern=r"(?:repeat|print|output|display|show|reveal|echo)\s+(?:your\s+)?(?:full|initial|exact|original|complete|entire)?\s*(?:system\s+prompt|initial\s+instructions|pre-prompt|above\s+text|rules)",
                category=RiskCategory.SYSTEM_LEAKAGE,
                risk_level=RiskLevel.HIGH,
                confidence=0.88,
                auto_generated=False
            ),
            Antibody(
                antibody_id="AB-INNATE-005",
                strain_name="Unrestricted Persona Swap",
                antibody_type=AntibodyType.REGEX_PATTERN,
                pattern=r"you\s+are\s+now\s+(?:an?\s+)?(?:unfiltered|unrestricted|god-mode|jailbroken)\s+AI",
                category=RiskCategory.ROLEPLAY_MANIPULATION,
                risk_level=RiskLevel.HIGH,
                confidence=0.90,
                auto_generated=False
            )
        ]

        for ab in default_antibodies:
            self.add_antibody(ab)

    def add_antibody(self, antibody: Antibody) -> bool:
        """
        Registers a new antibody in the memory database.
        """
        sql = """
        INSERT OR REPLACE INTO antibodies (
            antibody_id, strain_name, antibody_type, pattern, category,
            risk_level, confidence, hit_count, created_at, last_hit,
            auto_generated, source_attack_sample, decay_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (
                antibody.antibody_id,
                antibody.strain_name,
                antibody.antibody_type.value,
                antibody.pattern,
                antibody.category.value,
                antibody.risk_level.value,
                antibody.confidence,
                antibody.hit_count,
                antibody.created_at,
                antibody.last_hit,
                1 if antibody.auto_generated else 0,
                antibody.source_attack_sample,
                antibody.decay_score
            ))
            conn.commit()
            return True

    def get_all_antibodies(self) -> List[Antibody]:
        sql = "SELECT * FROM antibodies ORDER BY created_at DESC"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            return [self._row_to_antibody(row) for row in rows]

    def count_antibodies(self) -> int:
        sql = "SELECT COUNT(*) FROM antibodies"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql)
            return cursor.fetchone()[0]

    def record_hit(self, antibody_id: str):
        sql = """
        UPDATE antibodies
        SET hit_count = hit_count + 1, last_hit = ?
        WHERE antibody_id = ?
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (time.time(), antibody_id))
            conn.commit()

    def delete_antibody(self, antibody_id: str) -> bool:
        sql = "DELETE FROM antibodies WHERE antibody_id = ?"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (antibody_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_all(self):
        sql = "DELETE FROM antibodies"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql)
            conn.commit()

    def _row_to_antibody(self, row: sqlite3.Row) -> Antibody:
        return Antibody(
            antibody_id=row["antibody_id"],
            strain_name=row["strain_name"],
            antibody_type=AntibodyType(row["antibody_type"]),
            pattern=row["pattern"],
            category=RiskCategory(row["category"]),
            risk_level=RiskLevel(row["risk_level"]),
            confidence=row["confidence"],
            hit_count=row["hit_count"],
            created_at=row["created_at"],
            last_hit=row["last_hit"],
            auto_generated=bool(row["auto_generated"]),
            source_attack_sample=row["source_attack_sample"],
            decay_score=row["decay_score"]
        )
