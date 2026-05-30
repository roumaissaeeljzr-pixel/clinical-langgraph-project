def report_agent_node(state: dict) -> dict:
    patient_case = state.get("patient_case", "Non renseigné")
    patient_answers = state.get("patient_answers", [])
    diagnostic_summary = state.get("diagnostic_summary", "Non disponible")
    interim_care = state.get("interim_care", "Non disponible")
    physician_treatment = state.get("physician_treatment", "Non disponible")

    qa_text = ""

    for index, item in enumerate(patient_answers, start=1):
        question = item.get("question", "Question non renseignée")
        answer = item.get("answer", "Réponse non renseignée")

        qa_text += f"**Question {index} :** {question}\n\n"
        qa_text += f"**Réponse :** {answer}\n\n"

    final_report = f"""
# Rapport final d'orientation clinique simulée

## 1. Cas initial du patient

{patient_case}

## 2. Questions et réponses du patient

{qa_text}

## 3. Synthèse clinique préliminaire

{diagnostic_summary}

## 4. Recommandation intermédiaire

{interim_care}

## 5. Avis du médecin

{physician_treatment}

## 6. Conclusion

Les informations recueillies permettent de produire une orientation générale prudente dans un cadre académique simulé.  
Elles doivent être interprétées avec prudence et validées par un professionnel de santé.

## 7. Mention éthique

Ce système ne remplace pas une consultation médicale.
"""

    return {
        "final_report": final_report
    }
