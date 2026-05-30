# Liste fixe des 5 questions à poser au patient
PATIENT_QUESTIONS = [
    "Depuis quand avez-vous ces symptômes ?",
    "Avez-vous de la fièvre ?",
    "Avez-vous des difficultés à respirer ?",
    "Avez-vous des douleurs importantes ?",
    "Avez-vous des antécédents médicaux ou un traitement en cours ?"

]

def ask_patient(question_count: int) -> str :
    if question_count < len(PATIENT_QUESTIONS):
        return PATIENT_QUESTIONS[question_count]
    return "Toutes les questions ont déjà été posées."