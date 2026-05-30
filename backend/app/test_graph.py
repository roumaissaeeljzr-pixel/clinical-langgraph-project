from app.graph import clinical_graph
from app.tools.patient_tools import PATIENT_QUESTIONS


initial_state = {
    "patient_case": "Patient avec toux, fatigue et fièvre légère depuis 2 jours.",
    "patient_answers": [
        {"question": PATIENT_QUESTIONS[0], "answer": "Depuis 2 jours."},
        {"question": PATIENT_QUESTIONS[1], "answer": "Oui, légère."},
        {"question": PATIENT_QUESTIONS[2], "answer": "Non."},
        {"question": PATIENT_QUESTIONS[3], "answer": "Non."},
        {"question": PATIENT_QUESTIONS[4], "answer": "Aucun antécédent ou traitement en cours."},
    ],
    "question_count": len(PATIENT_QUESTIONS)
}

result = clinical_graph.invoke(initial_state)

print("RÉSULTAT FINAL DU GRAPHE")
print(result)

print("\nRAPPORT FINAL")
print(result.get("final_report"))

print("\nPROCHAINE ÉTAPE")
print(result.get("next"))
