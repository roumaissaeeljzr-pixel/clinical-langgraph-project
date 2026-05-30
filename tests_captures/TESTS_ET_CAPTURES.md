# Tests et captures

Ce dossier contient les éléments de vérification du projet.

## Commandes de test

Compilation des fichiers principaux :

```powershell
cd C:\clinical-langgraph-project
python -m py_compile frontend\app.py backend\app\api.py backend\app\graph.py backend\app\nodes\diagnostic_agent.py backend\app\nodes\physician_review.py backend\app\nodes\report_agent.py
```

Test du graphe LangGraph :

```powershell
cd C:\clinical-langgraph-project\backend
python -m app.test_graph
```

Test automatisé du flux API :

```powershell
cd C:\clinical-langgraph-project
python tests_captures\api_flow_test.py
```

## Points vérifiés

- Les 5 réponses patient sont transmises à `POST /consultation/start`.
- `question_count` correspond au nombre de réponses patient.
- Le rapport final ne contient plus de réponse patient simulée.
- L'avis médecin saisi dans Streamlit est conservé tel quel par le backend.
- Le rapport final contient les sections Markdown attendues.
- L'export TXT et l'export PDF sont disponibles dans la page `Rapport final`.

## Captures prévues

- `streamlit_home.png` : interface Streamlit ouverte sur l'application.
- `api_flow_output.txt` : sortie du test automatisé API.

Ces fichiers peuvent être régénérés avec les commandes indiquées ci-dessus.
