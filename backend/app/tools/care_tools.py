def recommend_interim_care(patient_case: str, patient_answers: list) -> str:
    answers_text = " ".join(
        answer.get("answer", "") for answer in patient_answers
    ).lower()
    case_text = patient_case.lower()
    full_text = case_text + " " + answers_text

    red_flags = [
        "difficulté respiratoire",
        "difficulte respiratoire",
        "difficultes respiratoires",
        "difficulté à respirer",
        "difficulte a respirer",
        "douleur thoracique",
        "douleur poitrine",
        "forte fièvre",
        "forte fievre",
        "fièvre persistante",
        "fievre persistante",
        "aggravation",
        "malaise",
        "perte de connaissance",
    ]

    has_red_flag = any(flag in full_text for flag in red_flags)

    if has_red_flag:
        return (
            "Recommandation intermédiaire : certains signes nécessitent une attention particulière. "
            "Il est recommandé de consulter rapidement un professionnel de santé ou un service médical, "
            "surtout en cas d'aggravation des symptômes."
        )

    return (
        "Recommandation intermédiaire : repos, hydratation et surveillance de l'évolution des symptômes. "
        "Il est conseillé de consulter un professionnel de santé si les symptômes persistent, "
        "s'aggravent ou si de nouveaux signes apparaissent."
    )
