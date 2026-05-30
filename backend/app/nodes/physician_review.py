def physician_review_node(state: dict) -> dict:
    physician_treatment = state.get("physician_treatment", "")

    if physician_treatment and physician_treatment.strip():
        return {
            "physician_treatment": physician_treatment
        }

    return {
        "physician_treatment": (
            "Avis du médecin non renseigné. "
            "Une validation humaine est nécessaire avant le rapport final."
        )
    }
