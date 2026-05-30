import importlib


def load_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("CLINICAL_DB_PATH", str(tmp_path / "storage_test.db"))

    import app.storage as storage

    return importlib.reload(storage)


def test_storage_crud_round_trip(tmp_path, monkeypatch):
    storage = load_storage(tmp_path, monkeypatch)
    storage.clear_consultations()

    thread_id = "thread-test-1"
    saved = storage.save_consultation(
        thread_id=thread_id,
        state={
            "patient_case": "Cas patient test",
            "patient_answers": [{"question": "Q1", "answer": "R1"}],
            "diagnostic_summary": "Synthèse test",
        },
        status="consultation_completed",
    )

    assert saved["thread_id"] == thread_id
    assert saved["status"] == "consultation_completed"

    loaded = storage.get_consultation(thread_id)
    assert loaded is not None
    assert loaded["patient_case"] == "Cas patient test"
    assert loaded["patient_answers"][0]["answer"] == "R1"

    history = storage.list_consultations()
    assert len(history) == 1
    assert history[0]["thread_id"] == thread_id

    assert storage.delete_consultation(thread_id) is True
    assert storage.get_consultation(thread_id) is None
    assert storage.delete_consultation(thread_id) is False
