from typing import Optional, List, Dict
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.graph import clinical_graph
from app.storage import (
    delete_consultation as delete_consultation_record,
    get_consultation as get_consultation_record,
    init_db,
    list_consultations,
    save_consultation,
)
from app.tools.patient_tools import PATIENT_QUESTIONS


app = FastAPI(
    title="Clinical LangGraph Service",
    description="Service pour un workflow multi-agents d'orientation clinique simulée.",
    version="1.0.0",
)


init_db()


class PatientAnswer(BaseModel):
    question: Optional[str] = None
    answer: str


class ConsultationStartRequest(BaseModel):
    patient_case: str
    patient_answers: List[PatientAnswer] = Field(default_factory=list)


class ConsultationResumeRequest(BaseModel):
    thread_id: str
    physician_treatment: str


class ConsultationResponse(BaseModel):
    thread_id: str
    status: str
    next: Optional[str] = None
    patient_answers: Optional[List[Dict[str, str]]] = None
    diagnostic_summary: Optional[str] = None
    interim_care: Optional[str] = None
    final_report: Optional[str] = None


class ReportResponse(BaseModel):
    thread_id: str
    final_report: str


class HistoryItem(BaseModel):
    thread_id: str
    patient_case: str
    status: str


class HistoryResponse(BaseModel):
    total: int
    consultations: List[HistoryItem]


def normalize_patient_answers(raw_answers: List[PatientAnswer]) -> List[Dict[str, str]]:
    normalized_answers = []

    for index, item in enumerate(raw_answers):
        default_question = (
            PATIENT_QUESTIONS[index]
            if index < len(PATIENT_QUESTIONS)
            else f"Question {index + 1}"
        )
        question = (item.question or default_question).strip()
        answer = item.answer.strip()

        normalized_answers.append(
            {
                "question": question or default_question,
                "answer": answer,
            }
        )

    return normalized_answers


def build_consultation_response(thread_id: str, status: str, result: dict) -> dict:
    return {
        "thread_id": thread_id,
        "status": status,
        "next": result.get("next"),
        "patient_answers": result.get("patient_answers", []),
        "diagnostic_summary": result.get("diagnostic_summary"),
        "interim_care": result.get("interim_care"),
        "final_report": result.get("final_report"),
    }


@app.get("/")
def root():
    return {
        "message": "Service Clinical LangGraph fonctionne correctement."
    }


@app.post("/sessions/start")
def start_session():
    thread_id = str(uuid4())

    save_consultation(
        thread_id=thread_id,
        state={
            "thread_id": thread_id,
            "status": "created",
        },
        status="created",
    )

    return {
        "thread_id": thread_id,
        "status": "session_created",
    }


@app.post("/consultation/start", response_model=ConsultationResponse)
def start_consultation(request: ConsultationStartRequest):
    patient_case = request.patient_case.strip()

    if not patient_case:
        raise HTTPException(
            status_code=400,
            detail="Le cas patient ne peut pas être vide.",
        )

    patient_answers = normalize_patient_answers(request.patient_answers)

    if len(patient_answers) != len(PATIENT_QUESTIONS):
        raise HTTPException(
            status_code=400,
            detail="Les 5 réponses patient sont obligatoires.",
        )

    if any(not item["answer"] for item in patient_answers):
        raise HTTPException(
            status_code=400,
            detail="Chaque question patient doit avoir une réponse.",
        )

    thread_id = str(uuid4())

    initial_state = {
        "patient_case": patient_case,
        "patient_answers": patient_answers,
        "question_count": len(patient_answers),
    }

    try:
        result = clinical_graph.invoke(initial_state)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant l'exécution du workflow : {str(error)}",
        )

    result = save_consultation(
        thread_id=thread_id,
        state=result,
        status="consultation_completed",
    )

    return build_consultation_response(
        thread_id=thread_id,
        status="consultation_completed",
        result=result,
    )


@app.post("/consultation/resume", response_model=ConsultationResponse)
def resume_consultation(request: ConsultationResumeRequest):
    thread_id = request.thread_id

    state = get_consultation_record(thread_id)

    if state is None:
        raise HTTPException(
            status_code=404,
            detail="Consultation introuvable.",
        )

    if not request.physician_treatment.strip():
        raise HTTPException(
            status_code=400,
            detail="L'avis du médecin ne peut pas être vide.",
        )

    state["physician_treatment"] = request.physician_treatment
    state["final_report"] = ""

    try:
        result = clinical_graph.invoke(state)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant la reprise de la consultation : {str(error)}",
        )

    result = save_consultation(
        thread_id=thread_id,
        state=result,
        status="consultation_resumed",
    )

    return build_consultation_response(
        thread_id=thread_id,
        status="consultation_resumed",
        result=result,
    )


@app.get("/consultation/{thread_id}")
def get_consultation(thread_id: str):
    consultation = get_consultation_record(thread_id)

    if consultation is None:
        raise HTTPException(
            status_code=404,
            detail="Consultation introuvable.",
        )

    return consultation


@app.get("/consultation/{thread_id}/report", response_model=ReportResponse)
def get_report(thread_id: str):
    consultation = get_consultation_record(thread_id)

    if consultation is None:
        raise HTTPException(
            status_code=404,
            detail="Consultation introuvable.",
        )

    final_report = consultation.get("final_report")

    if not final_report:
        raise HTTPException(
            status_code=404,
            detail="Rapport final non disponible.",
        )

    return {
        "thread_id": thread_id,
        "final_report": final_report,
    }


@app.get("/consultations/history", response_model=HistoryResponse)
def get_consultations_history():
    history = [
        {
            "thread_id": item["thread_id"],
            "patient_case": item.get("patient_case", "Non renseigné"),
            "status": item.get("status", "unknown"),
        }
        for item in list_consultations()
    ]

    return {
        "total": len(history),
        "consultations": history,
    }


@app.delete("/consultation/{thread_id}")
def delete_consultation(thread_id: str):
    deleted = delete_consultation_record(thread_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Consultation introuvable.",
        )

    return {
        "message": "Consultation supprimée avec succès.",
        "thread_id": thread_id,
    }
