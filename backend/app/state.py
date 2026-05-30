from typing import TypedDict, List, Dict


class MedicalState(TypedDict, total=False):
    """
    MedicalState représente la mémoire partagée entre les agents.

    Tous les agents vont lire ou modifier cet état.
    """

    
    patient_case: str

    questions: List[str]

    patient_answers: List[Dict[str, str]]

    question_count: int

  
    diagnostic_summary: str

  
    interim_care: str

    
    physician_treatment: str

    final_report: str

    next: str