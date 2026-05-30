# Clinical LangGraph Project

Application académique de simulation d'orientation clinique basée sur LangGraph, FastAPI, Streamlit, MCP, Ollama et un mécanisme Human-in-the-Loop.

> Ce système ne remplace pas une consultation médicale.

## Fonctionnalités

- Saisie d'un cas patient dans Streamlit.
- Saisie de 5 réponses patient réelles dans la page `Questions patient`.
- Envoi de `patient_case` et `patient_answers` vers `POST /consultation/start`.
- Workflow LangGraph multi-noeuds : supervision, synthèse préliminaire, revue médecin, rapport final.
- Utilisation d'Ollama pour générer une synthèse clinique préliminaire académique et prudente.
- Recommandation intermédiaire via outils locaux et conseil MCP.
- Validation humaine dans la page `Revue médecin`.
- Rapport final Markdown généré de manière déterministe en Python.
- Historique des consultations persisté en SQLite.
- Téléchargement du rapport final en TXT et PDF.
- Conteneurisation avec `Dockerfile` et `docker-compose.yml`.
- Tests automatisés avec `pytest`.
- Configuration LangGraph Studio via `langgraph.json`.

## Architecture

```text
frontend/app.py
  Streamlit UI
  - Nouvelle consultation
  - Questions patient
  - Revue médecin
  - Rapport final
  - Historique

backend/app/api.py
  FastAPI
  - /consultation/start
  - /consultation/resume
  - /consultation/{thread_id}/report
  - /consultations/history

backend/app/storage.py
  Persistance SQLite des consultations

backend/app/graph.py
  LangGraph StateGraph

backend/app/nodes/
  supervisor.py
  diagnostic_agent.py
  physician_review.py
  report_agent.py

backend/app/tools/
  llm_client.py
  care_tools.py
  mcp_client.py
  patient_tools.py

mcp_server/server.py
  Serveur MCP de conseil général

langgraph.json
  Configuration LangGraph Studio
```

## Flux de consultation

1. L'utilisateur saisit le cas patient dans `Nouvelle consultation`.
2. L'utilisateur répond aux 5 questions dans `Questions patient`.
3. Streamlit envoie `patient_case` et `patient_answers` à FastAPI.
4. FastAPI transmet ces données au graphe LangGraph dans `initial_state`.
5. `diagnostic_agent.py` utilise Ollama pour produire une synthèse académique prudente.
6. `physician_review.py` conserve l'avis humain tel qu'il est saisi.
7. `report_agent.py` construit un rapport final stable en Markdown.
8. La consultation est persistée dans SQLite pour conserver l'historique après redémarrage.
9. Le rapport peut être affiché, téléchargé en TXT ou téléchargé en PDF.

## Lancement

Backend :

```powershell
cd C:\clinical-langgraph-project\backend
uvicorn app.api:app --reload
```

Frontend :

```powershell
cd C:\clinical-langgraph-project
streamlit run frontend\app.py
```

Test graphe :

```powershell
cd C:\clinical-langgraph-project\backend
python -m app.test_graph
```

Test API automatisé :

```powershell
cd C:\clinical-langgraph-project
python tests_captures\api_flow_test.py
```

Tests pytest :

```powershell
cd C:\clinical-langgraph-project
python -m pytest
```

Docker :

```powershell
cd C:\clinical-langgraph-project
docker compose up --build
```

LangGraph Studio :

```powershell
cd C:\clinical-langgraph-project
$env:PYTHONIOENCODING="utf-8"
venv\Scripts\langgraph.exe dev
```

Dans Studio, ouvrir le graphe `clinical_graph`, puis tester avec :

- `tests_captures/langgraph_studio_initial_state.json`
- `tests_captures/langgraph_studio_with_physician_state.json`

## Configuration Ollama

Le modèle Ollama est lu depuis `.env` :

```env
OLLAMA_MODEL=llama3.2:1b
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

Si Ollama n'est pas disponible, le client LLM retourne un texte de secours prudent afin de garder le workflow exécutable.

## Points de sécurité et limites

- Le système est académique et simulé.
- Le rapport final ne doit pas être interprété comme un avis médical.
- L'avis médecin affiché dans le rapport est exactement l'avis humain transmis par l'interface.
- Les données sont stockées dans une base SQLite locale : `data/clinical_consultations.db`.
- Le rapport final est structuré par Python pour éviter les erreurs de mise en forme et les ajouts non contrôlés du LLM.

## Livrables

- Code source Streamlit, FastAPI, LangGraph, MCP et Ollama.
- README complet.
- Rapport technique : `RAPPORT_TECHNIQUE.md`.
- Tests et captures : `tests_captures/`.
- Export TXT et PDF du rapport final.
- Base SQLite locale, Dockerfile, docker-compose et tests pytest.
- Configuration et exemples de tests LangGraph Studio.
