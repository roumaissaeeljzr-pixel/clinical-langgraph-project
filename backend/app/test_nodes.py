from app.nodes.supervisor import supervisor_node
from app.nodes.diagnostic_agent import diagnostic_agent_node
from app.nodes.physician_review import physician_review_node
from app.nodes.report_agent import report_agent_node


# État initial du workflow
state = {
    "patient_case": "Patient avec toux, fatigue et fièvre légère depuis 2 jours.",
    "patient_answers": [],
    "question_count": 0
}

print("ÉTAT INITIAL")
print(state)

print("\n--- SUPERVISOR ---")
state.update(supervisor_node(state))
print(state)

print("\n--- DIAGNOSTIC AGENT ---")
state.update(diagnostic_agent_node(state))
print(state)

print("\n--- SUPERVISOR ---")
state.update(supervisor_node(state))
print(state)

print("\n--- PHYSICIAN REVIEW ---")
state.update(physician_review_node(state))
print(state)

print("\n--- SUPERVISOR ---")
state.update(supervisor_node(state))
print(state)

print("\n--- REPORT AGENT ---")
state.update(report_agent_node(state))
print(state["final_report"])

print("\n--- SUPERVISOR FINAL ---")
state.update(supervisor_node(state))
print(state)