import sqlite3
import time
import os
from typing import List, Optional, Dict, Any

from ai_immune_system.types import Antibody, AntibodyType, RiskCategory, RiskLevel


CREATE_ANTIBODIES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS antibodies (
    antibody_id TEXT PRIMARY KEY,
    strain_name TEXT NOT NULL,
    antibody_type TEXT NOT NULL,
    pattern TEXT NOT NULL,
    category TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    confidence REAL NOT NULL,
    hit_count INTEGER DEFAULT 0,
    created_at REAL NOT NULL,
    last_hit REAL,
    auto_generated INTEGER DEFAULT 0,
    source_attack_sample TEXT,
    decay_score REAL DEFAULT 1.0
);
"""

CREATE_INDEXES_SQL = """
CREATE INDEX IF NOT EXISTS idx_antibody_type ON antibodies(antibody_type);
CREATE INDEX IF NOT EXISTS idx_category ON antibodies(category);
"""
