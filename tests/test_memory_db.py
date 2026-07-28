import pytest
from ai_immune_system.memory_db.antibody_store import AntibodyStore
from ai_immune_system.types import Antibody, AntibodyType, RiskCategory, RiskLevel


def test_antibody_store_crud(tmp_path):
    db_file = str(tmp_path / "test_store.sqlite")
    store = AntibodyStore(db_path=db_file)

    initial_count = store.count_antibodies()
    assert initial_count > 0  # Baseline seeds

    new_ab = Antibody(
        antibody_id="AB-TEST-001",
        strain_name="Test Strain",
        antibody_type=AntibodyType.REGEX_PATTERN,
        pattern=r"test_attack_pattern",
        category=RiskCategory.DIRECT_INJECTION,
        risk_level=RiskLevel.HIGH,
        confidence=0.95
    )

    store.add_antibody(new_ab)
    assert store.count_antibodies() == initial_count + 1

    store.record_hit("AB-TEST-001")
    abs_list = store.get_all_antibodies()
    matching = [a for a in abs_list if a.antibody_id == "AB-TEST-001"][0]
    assert matching.hit_count == 1

    deleted = store.delete_antibody("AB-TEST-001")
    assert deleted is True
    assert store.count_antibodies() == initial_count
