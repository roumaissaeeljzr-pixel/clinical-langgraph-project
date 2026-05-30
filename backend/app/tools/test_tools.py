from patient_tools import ask_patient
from care_tools import recommend_interim_care

print("Test des questions patient :")
for i in range(5):
    print(f"Question {i + 1} :", ask_patient(i))

patient_case = "Patient avec toux et fatigue depuis 2 jours."

patient_answers = [
    {"question": "Depuis quand avez-vous ces symptômes ?", "answer": "Depuis 2 jours."},
    {"question": "Avez-vous de la fièvre ?", "answer": "Oui, légère."},
    {"question": "Avez-vous des difficultés à respirer ?", "answer": "Non."},
    {"question": "Avez-vous des douleurs importantes ?", "answer": "Non."},
    {"question": "Avez-vous des antécédents médicaux ?", "answer": "Non."}
]

recommendation = recommend_interim_care(patient_case, patient_answers)

print("\nRecommandation :")
print(recommendation)