
from src.voiceguard import database


def sample_report(call_id, status="FAIL"):
    return {
        "call_id": call_id,
        "status": status,
        "total_turns": 2,
        "policies_checked": 2,
        "confirmed_violation_count": 1,
        "review_count": 0,
        "violation_count": 1,
        "violations": []
    }


def setup_test_database(tmp_path, monkeypatch):
    test_db = tmp_path / "test_voiceguard.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_db
    )

    database.initialize_database()


def test_save_and_retrieve_report(tmp_path, monkeypatch):
    setup_test_database(tmp_path, monkeypatch)

    report = sample_report("TEST001")

    database.save_audit_report(report)

    retrieved = database.get_audit_report("TEST001")

    assert retrieved is not None
    assert retrieved["call_id"] == "TEST001"
    assert retrieved["status"] == "FAIL"


def test_retrieve_nonexistent_report(tmp_path, monkeypatch):
    setup_test_database(tmp_path, monkeypatch)

    retrieved = database.get_audit_report("UNKNOWN")

    assert retrieved is None


def test_list_audit_reports_with_pagination(tmp_path, monkeypatch):
    setup_test_database(tmp_path, monkeypatch)

    database.save_audit_report(sample_report("CALL001"))
    database.save_audit_report(sample_report("CALL002"))
    database.save_audit_report(sample_report("CALL003"))

    result = database.get_audit_reports(
        limit=2,
        offset=0
    )

    assert result["total"] == 3
    assert result["limit"] == 2
    assert len(result["reports"]) == 2
    assert result["reports"][0]["call_id"] == "CALL003"
    assert result["reports"][1]["call_id"] == "CALL002"


def test_duplicate_call_id_updates_report(tmp_path, monkeypatch):
    setup_test_database(tmp_path, monkeypatch)

    database.save_audit_report(
        sample_report("CALL001", "FAIL")
    )

    database.save_audit_report(
        sample_report("CALL001", "PASS")
    )

    retrieved = database.get_audit_report("CALL001")

    assert retrieved["status"] == "PASS"
