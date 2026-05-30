import re
import unicodedata

from app.tools.care_tools import recommend_interim_care
from app.tools.mcp_client import call_mcp_general_care_advice
from app.tools.llm_client import generate_with_llm
from app.tools.patient_tools import PATIENT_QUESTIONS


MISSING_VALUE = "Non renseigné"


def normalize_patient_answers(patient_answers: list) -> list[dict[str, str]]:
    normalized_answers = []

    for index, item in enumerate(patient_answers or []):
        default_question = (
            PATIENT_QUESTIONS[index]
            if index < len(PATIENT_QUESTIONS)
            else f"Question {index + 1}"
        )

        if isinstance(item, dict):
            question = str(item.get("question") or default_question).strip()
            answer = str(item.get("answer") or MISSING_VALUE).strip()
        else:
            question = default_question
            answer = str(item).strip()

        normalized_answers.append(
            {
                "question": question or default_question,
                "answer": answer or MISSING_VALUE,
            }
        )

    if normalized_answers:
        return normalized_answers

    return [
        {
            "question": question,
            "answer": MISSING_VALUE,
        }
        for question in PATIENT_QUESTIONS
    ]


def clean_text(value) -> str:
    if value is None:
        return MISSING_VALUE

    cleaned = str(value).strip()
    return cleaned or MISSING_VALUE


def fold_text(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value.casefold())
    return "".join(
        character
        for character in normalized
        if unicodedata.category(character) != "Mn"
    )


def mentions_age(value: str) -> bool:
    folded = fold_text(value)
    return "age" in folded or bool(re.search(r"\b\d{1,3}\s*(ans|an)\b", folded))


def mentions_sex(value: str) -> bool:
    folded = fold_text(value)
    sex_markers = (
        "sexe",
        "homme",
        "femme",
        "masculin",
        "feminin",
        "male",
        "female",
        "patiente",
    )
    return any(marker in folded for marker in sex_markers)


def is_reference_line(value: str) -> bool:
    folded = fold_text(value)
    reference_markers = (
        "reference",
        "bibliographie",
        "pubmed",
        "doi",
        "source:",
        "http://",
        "https://",
    )
    return any(marker in folded for marker in reference_markers)


def mentions_history_or_treatment(value: str) -> bool:
    folded = fold_text(value)
    sensitive_markers = ("antecedent", "traitement")
    return any(marker in folded for marker in sensitive_markers)


def source_denies_history_or_treatment(source_text: str) -> bool:
    folded = fold_text(source_text)
    denial_markers = (
        "aucun antecedent",
        "aucun traitement",
        "aucun.",
        "pas d'antecedent",
        "pas de traitement",
        "pas d antecedent",
        "pas de traitement",
    )
    return any(marker in folded for marker in denial_markers)


def has_forbidden_summary_content(value: str, source_text: str) -> bool:
    cleaned = clean_text(value)
    folded_value = fold_text(cleaned)
    simulated_answer_marker = " ".join(["reponse", "simulee", "du", "patient"])

    if simulated_answer_marker in folded_value:
        return True

    source_has_age = mentions_age(source_text)
    source_has_sex = mentions_sex(source_text)
    source_denies_sensitive_history = source_denies_history_or_treatment(source_text)

    for line in cleaned.splitlines():
        folded_line = fold_text(line)

        if is_reference_line(line):
            return True

        if not source_has_age and mentions_age(line) and "non renseigne" not in folded_line:
            return True

        if not source_has_sex and mentions_sex(line) and "non renseigne" not in folded_line:
            return True

        if (
            source_denies_sensitive_history
            and mentions_history_or_treatment(line)
            and "non renseigne" in folded_line
        ):
            return True

    return False


def build_fallback_summary(patient_case: str, patient_answers: list[dict[str, str]]) -> str:
    lines = [
        "Synthèse préliminaire académique :",
        f"- Cas initial : {clean_text(patient_case)}",
        "- Réponses patient :",
    ]

    if patient_answers:
        for item in patient_answers:
            question = clean_text(item.get("question"))
            answer = clean_text(item.get("answer"))
            lines.append(f"  - {question} : {answer}")
    else:
        lines.append(f"  - {MISSING_VALUE}")

    lines.append("- Aucune information non fournie n'est déduite.")

    return "\n".join(lines)


def diagnostic_agent_node(state: dict) -> dict:
    patient_case = state.get("patient_case", "")
    patient_answers = normalize_patient_answers(state.get("patient_answers", []))

    answers_text = "\n".join(
        f"- {item.get('question', '')} : {item.get('answer', '')}"
        for item in patient_answers
    )

    summary_prompt = f"""
Tu rédiges une synthèse académique de données patient pour un projet de simulation clinique.
Cette synthèse sert uniquement à organiser les informations fournies.

Consignes :
- Ne formule pas de diagnostic, même probable.
- Ne prescris aucun médicament et ne propose aucun traitement personnalisé.
- Ne donne pas d'avis médical individuel.
- Utilise uniquement le cas initial et les réponses patient ci-dessous.
- N'invente pas l'âge, le sexe, l'identité, un traitement ou des antécédents.
- Ne transforme pas les réponses du patient et ne crée pas de nouvelle réponse.
- Si une information n'est pas fournie, écris "Non renseigné".
- Réponds en français simple, neutre et prudent.
- Ne refuse pas la tâche : produis seulement une synthèse factuelle limitée aux données.

Cas initial :
{patient_case}

Questions et réponses patient :
{answers_text}

Rédige une synthèse préliminaire académique en 5 à 8 lignes maximum.
"""

    generated_summary = generate_with_llm(summary_prompt)
    source_text = "\n".join([patient_case, answers_text])

    if has_forbidden_summary_content(generated_summary, source_text):
        diagnostic_summary = build_fallback_summary(patient_case, patient_answers)
    else:
        diagnostic_summary = clean_text(generated_summary)

    interim_care = recommend_interim_care(patient_case, patient_answers)

    mcp_advice = call_mcp_general_care_advice(patient_case)
    interim_care = interim_care + "\n\n" + mcp_advice

    return {
        "patient_answers": patient_answers,
        "question_count": len(patient_answers),
        "diagnostic_summary": diagnostic_summary,
        "interim_care": interim_care,
    }
