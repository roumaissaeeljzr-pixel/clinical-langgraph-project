import importlib

from fastapi.testclient import TestClient


PATIENT_CASE = "Patient avec toux, fatigue et fièvre légère depuis 2 jours."
PATIENT_ANSWERS = [
    {
        "question": "Depuis quand avez-vous ces symptômes ?",
        "answer": "Depuis 2 jours.",
    },
    {
        "question": "Avez-vous de la fièvre ?",
        "answer": "Oui, fièvre légère.",
    },
    {
        "question": "Avez-vous des difficultés à respirer ?",
        "answer": "Non.",
    },
    {
        "question": "Avez-vous des douleurs importantes ?",
        "answer": "Non.",
    },
    {
        "question": "Avez-vous des antécédents médicaux ou un traitement en cours ?",
        "answer": "Aucun antécédent connu.",
    },
]


class FakeClinicalGraph:
    def invoke(self, state: dict) -> dict:
        result = dict(state)
        patient_answers = list(result.get("patient_answers", []))

        result["patient_answers"] = patient_answers
        result["question_count"] = len(patient_answers)
        result.setdefault(
            "diagnostic_summary",
            "Synthèse académique de test basée uniquement sur les informations fournies.",
        )
        result.setdefault(
            "interim_care",
            "Repos, hydratation et surveillance. Consultation si aggravation.",
        )

        if result.get("physician_treatment"):
            result["final_report"] = (
                "# Rapport final d'orientation clinique simulée\n\n"
                "## 5. Avis du médecin\n\n"
                f"{result['physician_treatment']}\n\n"
                "## 7. Mention éthique\n\n"
                "Ce système ne remplace pas une consultation médicale."
            )
            result["next"] = "FINISH"
        else:
            result["next"] = "physician_review"

        return result


def load_api(tmp_path, monkeypatch):
    monkeypatch.setenv("CLINICAL_DB_PATH", str(tmp_path / "clinical_test.db"))

    import app.storage as storage

    importlib.reload(storage)

    import app.api as api

    return importlib.reload(api)


def test_consultation_flow_persists_after_api_reload(tmp_path, monkeypatch):
    api = load_api(tmp_path, monkeypatch)
    api.clinical_graph = FakeClinicalGraph()

    with TestClient(api.app) as client:
        start_response = client.post(
            "/consultation/start",
            json={
                "patient_case": PATIENT_CASE,
                "patient_answers": PATIENT_ANSWERS,
            },
        )

        assert start_response.status_code == 200
        start_data = start_response.json()
        thread_id = start_data["thread_id"]

        assert start_data["patient_answers"] == PATIENT_ANSWERS
        assert "Réponse simulée du patient" not in str(start_data)

    reloaded_api = load_api(tmp_path, monkeypatch)
    reloaded_api.clinical_graph = FakeClinicalGraph()

    with TestClient(reloaded_api.app) as client:
        detail_response = client.get(f"/consultation/{thread_id}")
        assert detail_response.status_code == 200
        assert detail_response.json()["patient_case"] == PATIENT_CASE

        history_response = client.get("/consultations/history")
        assert history_response.status_code == 200
        assert history_response.json()["total"] == 1

        physician_treatment = "Repos et surveillance. Consultation si aggravation."
        resume_response = client.post(
            "/consultation/resume",
            json={
                "thread_id": thread_id,
                "physician_treatment": physician_treatment,
            },
        )

        assert resume_response.status_code == 200
        final_report = resume_response.json()["final_report"]
        assert physician_treatment in final_report
        assert "Ce système ne remplace pas une consultation médicale." in final_report


def test_start_consultation_rejects_invalid_payload(tmp_path, monkeypatch):
    api = load_api(tmp_path, monkeypatch)
    api.clinical_graph = FakeClinicalGraph()

    with TestClient(api.app) as client:
        empty_case_response = client.post(
            "/consultation/start",
            json={
                "patient_case": "   ",
                "patient_answers": PATIENT_ANSWERS,
            },
        )
        assert empty_case_response.status_code == 400

        missing_answers_response = client.post(
            "/consultation/start",
            json={
                "patient_case": PATIENT_CASE,
                "patient_answers": PATIENT_ANSWERS[:4],
            },
        )
        assert missing_answers_response.status_code == 400
