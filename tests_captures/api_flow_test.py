from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

import app.nodes.diagnostic_agent as diagnostic_agent


diagnostic_agent.generate_with_llm = lambda prompt: (
    "Synthèse préliminaire académique : les informations fournies sont reprises "
    "sans ajouter d'âge, de sexe, d'identité ou de référence."
)

from fastapi.testclient import TestClient

from app.api import app


client = TestClient(app)

patient_case = "Patient avec toux, fatigue et fièvre légère depuis 2 jours."
patient_answers = [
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
physician_treatment = (
    "Repos, hydratation et surveillance. Consultation si aggravation."
)

start_response = client.post(
    "/consultation/start",
    json={
        "patient_case": patient_case,
        "patient_answers": patient_answers,
    },
)
assert start_response.status_code == 200, start_response.text
start_data = start_response.json()
thread_id = start_data["thread_id"]

assert len(start_data["patient_answers"]) == 5
assert start_data["patient_answers"][0]["answer"] == "Depuis 2 jours."
assert "Réponse simulée du patient" not in str(start_data)

resume_response = client.post(
    "/consultation/resume",
    json={
        "thread_id": thread_id,
        "physician_treatment": physician_treatment,
    },
)
assert resume_response.status_code == 200, resume_response.text
resume_data = resume_response.json()
final_report = resume_data["final_report"]

assert physician_treatment in final_report
assert "# Rapport final d'orientation clinique simulée" in final_report
assert "## 2. Questions et réponses du patient" in final_report
assert "## 7. Mention éthique" in final_report
assert "Réponse simulée du patient" not in final_report

print("TEST API FLOW : OK")
print(f"thread_id = {thread_id}")
print("patient_answers = 5")
print("physician_treatment_exact = OK")
print("final_report_markdown = OK")
print("simulated_patient_answer_absent = OK")
