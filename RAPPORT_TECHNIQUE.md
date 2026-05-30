# Rapport technique - Clinical LangGraph Project

## 1. Objectif

Le projet met en place une application académique de simulation d'orientation clinique. L'objectif est de démontrer un workflow multi-agents avec LangGraph, une API FastAPI, une interface Streamlit, un LLM local Ollama, un conseil MCP et une étape Human-in-the-Loop.

Le système ne remplace pas une consultation médicale.

## 2. Technologies utilisées

| Composant | Rôle |
| --- | --- |
| Streamlit | Interface utilisateur |
| FastAPI | API backend |
| LangGraph | Orchestration du workflow |
| Ollama | Génération de la synthèse préliminaire |
| MCP / FastMCP | Conseil général simulé |
| Pydantic | Validation des entrées API |
| SQLite | Persistance locale des consultations |
| Docker | Exécution conteneurisée du backend et du frontend |
| Pytest | Tests automatisés |
| LangGraph Studio | Visualisation et test interactif du graphe |
| Python | Langage principal |

## 3. Architecture fonctionnelle

Le workflow part d'un cas patient et de 5 réponses réelles saisies dans Streamlit. Ces informations sont envoyées au backend puis injectées dans l'état LangGraph.

```text
Streamlit
  -> POST /consultation/start
  -> FastAPI
  -> LangGraph
  -> diagnostic_agent
  -> physician_review
  -> report_agent
  -> SQLite
  -> Rapport final
```

## 4. État LangGraph

L'état partagé contient notamment :

- `patient_case`
- `patient_answers`
- `question_count`
- `diagnostic_summary`
- `interim_care`
- `physician_treatment`
- `final_report`
- `next`

Cet état permet à chaque noeud de lire les informations nécessaires et de compléter progressivement la consultation.

## 5. Agents

### Supervisor

`supervisor.py` décide du prochain noeud à exécuter :

- `diagnostic_agent` si la synthèse est absente ;
- `physician_review` si l'avis médecin est absent ;
- `report_agent` si le rapport final est absent ;
- `FINISH` lorsque le workflow est terminé.

### Diagnostic Agent

`diagnostic_agent.py` utilise Ollama pour générer une synthèse clinique préliminaire académique. Le prompt interdit les diagnostics définitifs, les prescriptions et les informations inventées.

Des garde-fous vérifient que la sortie ne déduit pas l'âge, le sexe, l'identité, des références ou des données contredisant les réponses patient.

### Physician Review

`physician_review.py` ne fait aucun appel LLM. Il conserve exactement l'avis humain reçu dans `physician_treatment`.

### Report Agent

`report_agent.py` ne laisse pas le LLM organiser le rapport final. Le rapport est construit avec un format Markdown fixe afin d'obtenir une sortie stable, lisible et professionnelle.

## 6. Interface Streamlit

L'interface contient les pages suivantes :

- `Nouvelle consultation`
- `Questions patient`
- `Revue médecin`
- `Rapport final`
- `Historique`

La page `Questions patient` affiche les 5 questions obligatoires et envoie les réponses sous forme de liste `patient_answers`.

## 7. API FastAPI

Principaux endpoints :

- `GET /`
- `POST /sessions/start`
- `POST /consultation/start`
- `POST /consultation/resume`
- `GET /consultation/{thread_id}`
- `GET /consultation/{thread_id}/report`
- `GET /consultations/history`
- `DELETE /consultation/{thread_id}`

`POST /consultation/start` valide le cas patient et impose les 5 réponses patient avant d'invoquer le graphe.

Les consultations sont enregistrées dans SQLite via `backend/app/storage.py`, ce qui conserve l'historique même après un redémarrage du serveur FastAPI.

## 8. LangGraph Studio

Le projet contient un fichier `langgraph.json` à la racine. Il déclare le graphe `clinical_graph` depuis `backend/app/graph.py`.

Lancement :

```powershell
cd C:\clinical-langgraph-project
$env:PYTHONIOENCODING="utf-8"
venv\Scripts\langgraph.exe dev
```

Exemples d'états à tester dans Studio :

- `tests_captures/langgraph_studio_initial_state.json`
- `tests_captures/langgraph_studio_with_physician_state.json`

## 9. Rapport final

Le rapport final contient toujours les sections suivantes :

1. Cas initial du patient
2. Questions et réponses du patient
3. Synthèse clinique préliminaire
4. Recommandation intermédiaire
5. Avis du médecin
6. Conclusion
7. Mention éthique

Le rapport peut être téléchargé en TXT ou en PDF. L'export PDF est généré côté Streamlit avec une mise en forme contrôlée et colorée.

## 10. Tests réalisés

Tests effectués :

- Compilation Python des fichiers principaux.
- Test API automatisé avec `tests_captures/api_flow_test.py`.
- Tests `pytest` pour le flux API, les validations d'entrée et le stockage SQLite.
- Import du graphe `clinical_graph` pour vérifier la configuration LangGraph Studio.
- Vérification que les 5 réponses patient sont transmises.
- Vérification que la chaîne `Réponse simulée du patient` n'apparaît plus dans le rapport.
- Vérification que l'avis médecin humain est repris exactement dans le rapport final.

## 11. Limites

- Le conseil MCP reste un conseil général simulé.
- La base SQLite est locale ; pour une mise en production réelle, une base externe avec sauvegardes serait préférable.

## 12. Conclusion

Le projet fournit un prototype complet et cohérent. L'utilisation du LLM est conservée pour la synthèse clinique préliminaire, tandis que le rapport final est généré de façon déterministe pour garantir la stabilité du rendu et le respect du cadre éthique.
