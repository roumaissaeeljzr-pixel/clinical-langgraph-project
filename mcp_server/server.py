from fastmcp import FastMCP


mcp = FastMCP("Clinical Care Advice Service")


@mcp.tool
def get_general_care_advice(patient_case: str) -> str:
    text = patient_case.lower()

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
        "malaise",
        "perte de connaissance",
        "aggravation",
    ]

    has_red_flag = any(flag in text for flag in red_flags)

    if has_red_flag:
        return (
            "Conseil général : présence possible de signes d'alerte. "
            "Il est recommandé de consulter rapidement un professionnel de santé."
        )

    return (
        "Conseil général : repos, hydratation et surveillance de l'évolution des symptômes. "
        "Il est conseillé de consulter un professionnel de santé si les symptômes persistent "
        "ou s'aggravent."
    )


if __name__ == "__main__":
    mcp.run()
