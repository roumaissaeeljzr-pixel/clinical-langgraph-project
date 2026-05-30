import os
import re
import textwrap

import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

PATIENT_QUESTIONS = [
    "Depuis quand avez-vous ces symptômes ?",
    "Avez-vous de la fièvre ?",
    "Avez-vous des difficultés à respirer ?",
    "Avez-vous des douleurs importantes ?",
    "Avez-vous des antécédents médicaux ou un traitement en cours ?",
]

PAGES = [
    "1. Nouvelle consultation",
    "2. Questions patient",
    "3. Synthèse",
    "4. Revue médecin",
    "5. Rapport final",
    "6. Historique",
]

NAV_META = {
    "1. Nouvelle consultation": ("Dossier", "🗂"),
    "2. Questions patient": ("Anamnèse", "💬"),
    "3. Synthèse": ("Synthèse", "🧠"),
    "4. Revue médecin": ("Validation", "🩺"),
    "5. Rapport final": ("Rapport", "📄"),
    "6. Historique": ("Archives", "🗄"),
}
CIRCLED = {1: "①", 2: "②", 3: "③", 4: "④", 5: "⑤", 6: "⑥"}


st.set_page_config(
    page_title="Workflow Clinique Simulé",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ----------------------------------------------------------------------------
#  Thème — direction "console clinique" (dark, AI-native)
# ----------------------------------------------------------------------------
def apply_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=IBM+Plex+Sans:wght@400;500;600&family=JetBrains+Mono:wght@500;600&display=swap');

        :root {
            --bg: #0b1016;
            --surface: #131b24;
            --surface-2: #1a242f;
            --surface-3: #21303d;
            --line: rgba(255,255,255,0.08);
            --line-2: rgba(255,255,255,0.16);
            --text: #e8eff5;
            --muted: #93a3b2;
            --faint: #5d6f7e;
            --accent: #2dd4bf;
            --accent-2: #5eead4;
            --accent-soft: rgba(45,212,191,0.13);
            --accent-line: rgba(45,212,191,0.45);
            --amber: #f6b45a;
            --amber-soft: rgba(246,180,90,0.14);
            --amber-line: rgba(246,180,90,0.45);
            --danger: #f87171;
            --success: #34d399;
            --radius: 16px;
        }

        html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }

        .stApp {
            color: var(--text);
            background-color: var(--bg);
            background-image:
                radial-gradient(70% 55% at 88% -5%, rgba(45,212,191,0.10), transparent 60%),
                radial-gradient(60% 50% at 0% 0%, rgba(246,180,90,0.06), transparent 55%),
                linear-gradient(rgba(255,255,255,0.018) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255,255,255,0.018) 1px, transparent 1px);
            background-size: auto, auto, 46px 46px, 46px 46px;
        }
        [data-testid="stHeader"] { background: transparent; }
        #MainMenu,
        footer,
        [data-testid="stDeployButton"],
        [data-testid="stToolbar"],
        [data-testid="stHeaderActionElements"],
        [data-testid="stStatusWidget"] {
            display: none !important;
            visibility: hidden !important;
        }

        .main .block-container {
            max-width: 1160px; padding-top: 1.4rem; padding-bottom: 4rem;
            animation: rise 0.55s cubic-bezier(.2,.7,.2,1) both;
        }
        @keyframes rise { from { opacity:0; transform: translateY(12px);} to {opacity:1; transform:none;} }

        h1,h2,h3 { color: var(--text); }
        h1,h2 { font-family: 'Bricolage Grotesque', sans-serif; letter-spacing:-0.02em; font-weight:600; }
        h2 { font-size: 2rem; }
        h3 { font-size: 1.05rem; font-weight:600; }
        .stApp p, .stApp li, .stApp label { color: var(--text); }
        code {
            background: var(--surface-2) !important; color: var(--accent-2) !important;
            border:1px solid var(--line); border-radius:7px; padding:0.1rem 0.4rem;
            font-family:'JetBrains Mono', monospace !important; font-size:0.85em;
        }

        /* ---------------- Sidebar (rail fixe) ---------------- */
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] { display:none !important; }
        [data-testid="stSidebar"] {
            min-width: 288px;
            background:
                radial-gradient(120% 30% at 0% 0%, rgba(45,212,191,0.16), transparent 55%),
                linear-gradient(180deg, #080d12, #0a1118);
            border-right: 1px solid var(--line);
        }
        [data-testid="stSidebar"] * { color: var(--text); }

        .rail-brand { display:flex; align-items:center; gap:0.65rem; padding:0.1rem 0 0.9rem; }
        .rail-mark {
            width:42px; height:42px; border-radius:12px; flex:none; display:grid; place-items:center;
            background: linear-gradient(135deg,#2dd4bf,#0e7c74); color:#04201c; font-size:1.4rem; font-weight:700;
            box-shadow:0 0 24px -6px rgba(45,212,191,0.7);
        }
        .rail-name { font-family:'Bricolage Grotesque',sans-serif; font-size:1.15rem; font-weight:600; line-height:1; }
        .rail-sub  { font-size:0.66rem; letter-spacing:0.18em; text-transform:uppercase; color:var(--accent-2); margin-top:3px; }

        .rail-ring { display:flex; align-items:center; gap:0.85rem; background:rgba(255,255,255,0.03);
            border:1px solid var(--line); border-radius:14px; padding:0.7rem 0.85rem; margin-bottom:0.9rem; }
        .rail-ring .meta .pc { font-family:'JetBrains Mono',monospace; font-size:1.05rem; font-weight:600; color:var(--accent-2); }
        .rail-ring .meta .lb { font-size:0.74rem; color:var(--muted); }
        .progress-orb {
            --progress: 0%;
            width:58px; height:58px; border-radius:50%; flex:none; display:grid; place-items:center;
            position:relative;
            background: conic-gradient(var(--accent) var(--progress), rgba(255,255,255,0.10) 0);
            box-shadow:0 0 24px -10px rgba(45,212,191,0.8);
        }
        .progress-orb::after {
            content:""; position:absolute; inset:6px; border-radius:50%;
            background:#0a1118; border:1px solid rgba(255,255,255,0.06);
        }
        .progress-orb span {
            position:relative; z-index:1; font-family:'JetBrains Mono',monospace;
            color:var(--accent-2); font-size:0.78rem; font-weight:600;
        }

        .rail-section { font-size:0.66rem; letter-spacing:0.16em; text-transform:uppercase; color:var(--faint);
            margin:0.4rem 0 0.5rem; font-weight:600; }

        /* nav buttons */
        [data-testid="stSidebar"] .stButton > button {
            width:100%; text-align:left; justify-content:flex-start;
            background: transparent; border:1px solid transparent; color: var(--muted);
            font-weight:500; font-size:0.92rem; border-radius:11px; min-height:2.7rem;
            padding:0.4rem 0.75rem; letter-spacing:0.01em; transition:all 0.16s ease; box-shadow:none;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(255,255,255,0.05); color: var(--text); transform: translateX(2px);
        }
        [data-testid="stSidebar"] .stButton > button[kind="primary"],
        [data-testid="stSidebar"] [data-testid*="BaseButton-primary"] {
            background: var(--accent-soft); color: var(--accent-2);
            border-color: var(--accent-line);
            box-shadow: inset 3px 0 0 var(--accent), 0 0 22px -10px rgba(45,212,191,0.8);
        }

        .rail-status {
            display:flex; align-items:center; gap:0.5rem; font-size:0.82rem; font-weight:500;
            border-radius:11px; padding:0.55rem 0.75rem; margin:0.2rem 0 0.7rem;
            background: var(--accent-soft); border:1px solid var(--accent-line); color:var(--accent-2);
        }
        .rail-status.off { background: rgba(248,113,113,0.12); border-color: rgba(248,113,113,0.4); color:#fda4a4; }
        .live { width:8px; height:8px; border-radius:50%; background: currentColor; box-shadow:0 0 0 0 currentColor;
            animation: pulse 2s infinite; }
        @keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(45,212,191,0.5);} 70%{box-shadow:0 0 0 7px rgba(45,212,191,0);} 100%{box-shadow:0 0 0 0 rgba(45,212,191,0);} }

        .rail-warn { font-size:0.76rem; line-height:1.5; color:#f3d9b4;
            background: var(--amber-soft); border:1px solid var(--amber-line); border-radius:12px; padding:0.65rem 0.8rem; }

        /* ---------------- Topbar ---------------- */
        .panel { background: var(--surface); border:1px solid var(--line); border-radius: var(--radius);
            box-shadow: 0 18px 40px -28px rgba(0,0,0,0.9); }
        .topbar { display:flex; justify-content:space-between; align-items:center; gap:1rem; flex-wrap:wrap;
            padding:0.95rem 1.2rem; margin-bottom:0.85rem; position:relative; overflow:hidden; }
        .topbar::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px;
            background:linear-gradient(180deg,var(--accent-2),var(--accent)); }
        .eyebrow { font-size:0.68rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-2); font-weight:600; }
        .topbar-title { font-family:'Bricolage Grotesque',sans-serif; font-size:1.35rem; font-weight:600; margin-top:1px; }
        .topbar-sub { color:var(--muted); font-size:0.85rem; margin-top:2px; }
        .pills { display:flex; gap:0.45rem; flex-wrap:wrap; justify-content:flex-end; }
        .pill { display:inline-flex; align-items:center; gap:0.4rem; font-size:0.78rem; font-weight:500;
            padding:0.28rem 0.7rem; border-radius:999px; border:1px solid var(--accent-line);
            background:var(--accent-soft); color:var(--accent-2); }
        .pill.off { background:rgba(248,113,113,0.12); border-color:rgba(248,113,113,0.4); color:#fda4a4; }
        .pill.mono { font-family:'JetBrains Mono',monospace; background:var(--surface-2); border-color:var(--line); color:var(--muted); }

        /* ---------------- Stepper ---------------- */
        .stepper { padding:1.05rem 1.4rem 0.85rem; margin-bottom:1.1rem; }
        .srow { display:flex; align-items:center; }
        .dot { width:34px; height:34px; border-radius:50%; flex:none; display:grid; place-items:center;
            font-size:0.85rem; font-weight:600; font-family:'JetBrains Mono',monospace;
            border:2px solid var(--line-2); background:var(--surface-2); color:var(--faint); transition:all .25s ease; }
        .dot.done { background: linear-gradient(135deg,var(--accent-2),var(--accent)); border-color:var(--accent); color:#04201c; }
        .dot.active { border-color:var(--accent); color:var(--accent-2); transform:scale(1.08);
            box-shadow:0 0 0 5px var(--accent-soft), 0 0 20px -6px rgba(45,212,191,0.8); }
        .dot.active.done { color:#04201c; }
        .conn { flex:1; height:3px; margin:0 7px; border-radius:3px; background:var(--line-2); overflow:hidden; position:relative; }
        .conn.fill::after { content:""; position:absolute; inset:0; background:linear-gradient(90deg,var(--accent-2),var(--accent));
            transform-origin:left; animation: grow .5s ease both; }
        @keyframes grow { from{transform:scaleX(0);} to{transform:scaleX(1);} }
        .labels { display:grid; grid-template-columns:repeat(6,1fr); margin-top:0.55rem; }
        .lbl { text-align:center; font-size:0.78rem; font-weight:500; color:var(--muted); }
        .lbl small { display:block; font-size:0.62rem; letter-spacing:0.07em; text-transform:uppercase; color:var(--faint); }
        .lbl.active { color:var(--accent-2); } .lbl.active small { color:var(--accent); }

        /* ---------------- Pipeline ---------------- */
        .pipe { padding:1.05rem 1.25rem; margin:0.3rem 0 1.2rem; }
        .pipe-head { display:flex; align-items:center; gap:0.55rem; margin-bottom:0.95rem; }
        .pipe-head .t { font-family:'Bricolage Grotesque',sans-serif; font-size:1.05rem; font-weight:600; }
        .pipe-head .tag { font-size:0.64rem; letter-spacing:0.14em; text-transform:uppercase; color:var(--accent-2);
            border:1px solid var(--accent-line); border-radius:999px; padding:0.12rem 0.55rem; }
        .pipe-flow { display:flex; align-items:stretch; gap:0.35rem; overflow-x:auto; }
        .stage { flex:1; min-width:118px; border-radius:13px; padding:0.7rem 0.7rem;
            background:var(--surface-2); border:1px solid var(--line); }
        .stage.done { background:var(--accent-soft); border-color:var(--accent-line); box-shadow:0 0 26px -14px rgba(45,212,191,0.9); }
        .stage.hil { background:var(--amber-soft); border-color:var(--amber-line); }
        .stage .ico { font-size:1.2rem; }
        .stage .nm { font-size:0.82rem; font-weight:600; margin-top:0.25rem; line-height:1.2; }
        .stage .ag { font-size:0.66rem; color:var(--faint); letter-spacing:0.03em; }
        .stage .st { font-size:0.66rem; margin-top:0.4rem; font-weight:600; color:var(--faint); }
        .stage.done .st { color:var(--accent-2); }
        .stage.hil .st { color:var(--amber); }
        .arrow { display:grid; place-items:center; color:var(--line-2); font-size:1.1rem; flex:none; }

        /* ---------------- Content ---------------- */
        .intro { padding:1.05rem 1.3rem; margin:0.5rem 0 1.1rem; border-left:4px solid var(--accent); }
        .intro.amber { border-left-color:var(--amber); }
        .intro .it { font-family:'Bricolage Grotesque',sans-serif; font-size:1.15rem; font-weight:600; }
        .intro .ic { color:var(--muted); font-size:0.92rem; line-height:1.55; margin-top:0.2rem; }

        .record { padding:0.2rem 0.2rem; }
        .qa { padding:0.7rem 1.15rem; border-bottom:1px solid var(--line); }
        .qa:last-child { border-bottom:none; }
        .qa .q { font-size:0.8rem; color:var(--accent-2); font-weight:600; }
        .qa .a { font-size:0.98rem; color:var(--text); margin-top:0.15rem; }

        .hil { display:flex; gap:0.85rem; align-items:flex-start; padding:1rem 1.2rem; margin:0.4rem 0 1.1rem;
            background:var(--amber-soft); border:1px solid var(--amber-line); border-radius:var(--radius); }
        .hil .hic { font-size:1.6rem; }
        .hil .ht { font-family:'Bricolage Grotesque',sans-serif; font-size:1.1rem; font-weight:600; color:var(--amber); }
        .hil .hc { color:#f0d6ad; font-size:0.9rem; line-height:1.55; margin-top:0.15rem; }

        /* ---------------- Inputs / buttons / misc ---------------- */
        .stTextArea textarea, .stTextInput input {
            background: var(--surface-2) !important; color: var(--text) !important;
            border:1px solid var(--line) !important; border-radius:12px !important;
        }
        .stTextArea textarea::placeholder, .stTextInput input::placeholder { color: var(--faint) !important; }
        .stTextArea textarea:focus, .stTextInput input:focus {
            border-color: var(--accent) !important; box-shadow:0 0 0 3px var(--accent-soft) !important;
        }
        .main div.stButton > button, .main div.stDownloadButton > button {
            background: var(--surface-2) !important;
            color: var(--text) !important;
            font-weight:700;
            border:1px solid var(--line-2) !important;
            border-radius:12px; min-height:2.8rem; padding:0.5rem 1.1rem;
            box-shadow:none; transition:all .15s ease;
        }
        .main div.stButton > button:hover, .main div.stDownloadButton > button:hover {
            background: var(--surface-3) !important;
            transform: translateY(-2px);
            border-color:var(--accent-line) !important;
            box-shadow:0 16px 28px -20px rgba(45,212,191,0.75);
            color:#ffffff !important;
        }
        .main div.stButton > button:disabled,
        .main div.stDownloadButton > button:disabled,
        .main div.stButton > button[disabled],
        .main div.stDownloadButton > button[disabled] {
            background:#111922 !important;
            color:#6f8190 !important;
            border:1px solid var(--line) !important;
            opacity:1 !important;
            box-shadow:none !important;
        }
        .main div.stButton > button p,
        .main div.stDownloadButton > button p {
            color:inherit !important;
            font-weight:inherit !important;
        }

        .main div.stDownloadButton > button,
        .main button[data-testid="stBaseButton-primary"] {
            background: linear-gradient(180deg,var(--accent-2),var(--accent)) !important;
            color:#04201c !important;
            border:1px solid rgba(94,234,212,0.95) !important;
            font-weight:700 !important;
            box-shadow:0 18px 34px -18px rgba(45,212,191,0.95) !important;
        }
        .main div.stDownloadButton > button:hover,
        .main button[data-testid="stBaseButton-primary"]:hover {
            background: linear-gradient(180deg,#99f6e4,#2dd4bf) !important;
            color:#031817 !important;
            border-color:#ccfbf1 !important;
            box-shadow:0 22px 42px -18px rgba(45,212,191,1) !important;
        }
        .main div.stDownloadButton > button:disabled,
        .main button[data-testid="stBaseButton-primary"]:disabled {
            background: linear-gradient(180deg,#0f766e,#115e59) !important;
            color:#ccfbf1 !important;
            border:1px solid rgba(94,234,212,0.55) !important;
            opacity:1 !important;
        }
        .main div.stDownloadButton > button *,
        .main button[data-testid="stBaseButton-primary"] * {
            color:inherit !important;
        }
        [data-testid="stAlert"] { border-radius:12px; border:1px solid var(--line); }
        .stExpander { background:var(--surface) !important; border:1px solid var(--line) !important; border-radius:12px !important; }
        .stExpander summary { color: var(--text) !important; }
        [data-testid="stSpinner"] p { color: var(--muted); }

        @media (max-width: 900px) { .lbl { font-size:0.62rem; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
#  État du workflow
# ----------------------------------------------------------------------------
def workflow_done_flags() -> dict[str, bool]:
    s = st.session_state
    return {
        "1. Nouvelle consultation": bool(s.patient_case),
        "2. Questions patient": bool(s.thread_id),
        "3. Synthèse": bool(s.diagnostic_summary),
        "4. Revue médecin": bool(s.physician_treatment),
        "5. Rapport final": bool(s.final_report),
        "6. Historique": False,
    }


def completion() -> tuple[int, int]:
    done = workflow_done_flags()
    completed = sum(done[p] for p in PAGES[:5])
    return completed, int(completed / 5 * 100)


def render_sidebar(api_status: bool) -> str:
    st.sidebar.markdown(
        """
        <div class="rail-brand">
            <div class="rail-mark">CF</div>
            <div><div class="rail-name">Clinical Console</div>
            <div class="rail-sub">Workflow clinique</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    completed, percent = completion()
    st.sidebar.markdown(
        textwrap.dedent(
            f"""
        <div class="rail-ring">
            <div class="progress-orb" style="--progress:{percent}%"><span>{percent}%</span></div>
            <div class="meta">
                <div class="pc">{completed}/5 étapes</div>
                <div class="lb">Progression de la consultation</div>
            </div>
        </div>
        """,
        ),
        unsafe_allow_html=True,
    )

    st.sidebar.markdown('<div class="rail-section">Workflow</div>', unsafe_allow_html=True)

    done = workflow_done_flags()
    for index, page_name in enumerate(PAGES):
        short, _ = NAV_META[page_name]
        active = st.session_state.page == page_name
        check = "   ✓" if done[page_name] else ""
        label = f"{CIRCLED[index + 1]}  {short}{check}"
        if st.sidebar.button(
            label,
            key=f"nav_{index}",
            type="primary" if active else "secondary",
            use_container_width=True,
        ):
            st.session_state.page = page_name
            st.rerun()

    st.sidebar.markdown('<div class="rail-section" style="margin-top:0.9rem">Système</div>', unsafe_allow_html=True)

    if api_status:
        st.sidebar.markdown(
            '<div class="rail-status"><span class="live"></span>Service connecté</div>',
            unsafe_allow_html=True,
        )
    else:
        st.sidebar.markdown(
            '<div class="rail-status off"><span class="live"></span>Service indisponible</div>',
            unsafe_allow_html=True,
        )

    if st.sidebar.button("Réinitialiser la session", key="reset_btn", use_container_width=True):
        st.session_state.patient_case = ""
        reset_current_consultation()
        st.rerun()

    st.sidebar.markdown(
        '<div class="rail-warn">Prototype académique. Ne remplace pas une consultation médicale.</div>',
        unsafe_allow_html=True,
    )

    return st.session_state.page


# ----------------------------------------------------------------------------
#  Composants du contenu
# ----------------------------------------------------------------------------
def render_topbar(api_status: bool) -> None:
    api_label = "Service connecté" if api_status else "Service indisponible"
    api_class = "pill" if api_status else "pill off"
    consultation = st.session_state.thread_id or "Aucune consultation active"
    st.markdown(
        textwrap.dedent(
            f"""
        <div class="panel topbar">
            <div>
                <div class="eyebrow">Orientation clinique assistée</div>
                <div class="topbar-title">Assistant d'orientation clinique</div>
                <div class="topbar-sub">Workflow académique · validation humaine · rapport contrôlé.</div>
            </div>
            <div class="pills">
                <span class="{api_class}"><span class="live"></span>{api_label}</span>
                <span class="pill mono">{consultation}</span>
            </div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_stepper(current_page: str) -> None:
    done = workflow_done_flags()
    dots, labels = [], []
    for index, page_name in enumerate(PAGES):
        is_done, is_active = done[page_name], current_page == page_name
        cls = "dot" + (" done" if is_done else "") + (" active" if is_active else "")
        dots.append(f'<div class="{cls}">{"&#10003;" if is_done else index + 1}</div>')
        if index < len(PAGES) - 1:
            fill = " fill" if (done[PAGES[index + 1]] or is_done) else ""
            dots.append(f'<div class="conn{fill}"></div>')
        short, _ = NAV_META[page_name]
        labels.append(
            f'<div class="lbl{" active" if is_active else ""}"><small>Étape {index + 1}</small>{short}</div>'
        )
    st.markdown(
        textwrap.dedent(
            f"""
        <div class="panel stepper">
            <div class="srow">{''.join(dots)}</div>
            <div class="labels">{''.join(labels)}</div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_agent_pipeline() -> None:
    s = st.session_state
    stages = [
        ("1", "Collecte patient", "Entrée", bool(s.patient_answers), False),
        ("2", "Synthèse clinique", "Analyse préliminaire", bool(s.diagnostic_summary), False),
        ("3", "Recommandation", "Orientation prudente", bool(s.interim_care), False),
        ("4", "Validation médecin", "Validation humaine", bool(s.physician_treatment), True),
        ("5", "Rapport final", "Document structuré", bool(s.final_report), False),
    ]
    html = []
    for i, (ico, name, agent, is_done, is_hil) in enumerate(stages):
        cls = "stage" + (" done" if is_done else (" hil" if is_hil else ""))
        status = "✓ complété" if is_done else ("⏸ en attente" if is_hil else "○ à venir")
        html.append(
            f'<div class="{cls}"><div class="ico">{ico}</div><div class="nm">{name}</div>'
            f'<div class="ag">{agent}</div><div class="st">{status}</div></div>'
        )
        if i < len(stages) - 1:
            html.append('<div class="arrow">→</div>')
    st.markdown(
        textwrap.dedent(
            f"""
        <div class="panel pipe">
            <div class="pipe-head"><span class="t">Parcours de consultation</span><span class="tag">Simulation clinique</span></div>
            <div class="pipe-flow">{''.join(html)}</div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_intro(title: str, description: str, amber: bool = False) -> None:
    st.markdown(
        textwrap.dedent(
            f"""
        <div class="panel intro{' amber' if amber else ''}">
            <div class="it">{title}</div><div class="ic">{description}</div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_hil_banner() -> None:
    st.markdown(
        textwrap.dedent(
            """
        <div class="hil">
            <div class="hic">5</div>
            <div><div class="ht">Point de contrôle humain</div>
            <div class="hc">Le rapport final n'est pas généré tant qu'un médecin n'a pas validé.
            Votre texte sera repris <strong>mot pour mot</strong> dans le rapport.</div></div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
#  Logique métier (inchangée)
# ----------------------------------------------------------------------------
def check_api_status() -> bool:
    try:
        response = requests.get(f"{API_URL}/", timeout=3)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def init_session_state() -> None:
    defaults = {
        "page": PAGES[0],
        "patient_case": "",
        "patient_answers": [],
        "thread_id": "",
        "diagnostic_summary": "",
        "interim_care": "",
        "final_report": "",
        "physician_treatment": "",
        "physician_treatment_input": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    for index in range(len(PATIENT_QUESTIONS)):
        if f"q_{index}" not in st.session_state:
            st.session_state[f"q_{index}"] = ""


def reset_current_consultation() -> None:
    st.session_state.thread_id = ""
    st.session_state.diagnostic_summary = ""
    st.session_state.interim_care = ""
    st.session_state.final_report = ""
    st.session_state.patient_answers = []
    st.session_state.physician_treatment = ""
    st.session_state.physician_treatment_input = ""
    for index in range(len(PATIENT_QUESTIONS)):
        st.session_state[f"q_{index}"] = ""


def get_error_message(response: requests.Response) -> str:
    try:
        detail = response.json().get("detail", "Erreur inconnue.")
        return detail if isinstance(detail, str) else str(detail)
    except ValueError:
        return response.text or "Erreur inconnue."


def strip_inline_markdown(value: str) -> str:
    return re.sub(r"\*\*(.*?)\*\*", r"\1", value).strip()


def parse_report_sections(markdown_text: str) -> tuple[str, list[tuple[str, list[str]]]]:
    title = "Rapport final d'orientation clinique simulée"
    sections: list[tuple[str, list[str]]] = []
    current_title = ""
    current_lines: list[str] = []

    for raw_line in markdown_text.strip().splitlines():
        line = raw_line.strip()

        if line.startswith("# "):
            title = strip_inline_markdown(line[2:])
            continue

        if line.startswith("## "):
            if current_title:
                sections.append((current_title, current_lines))
            current_title = strip_inline_markdown(line[3:])
            current_lines = []
            continue

        current_lines.append(strip_inline_markdown(line))

    if current_title:
        sections.append((current_title, current_lines))

    if not sections:
        sections.append(("Rapport", [strip_inline_markdown(markdown_text)]))

    return title, sections


def escape_pdf_text(value: str) -> str:
    value = (
        value.replace("\u2019", "'").replace("\u2018", "'")
        .replace("\u201c", '"').replace("\u201d", '"')
        .replace("\u2013", "-").replace("\u2014", "-").replace("\u2026", "...")
    )
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def wrap_pdf_text(value: str, font_size: int, width: int) -> list[str]:
    average_char_width = font_size * 0.48
    max_chars = max(28, int(width / average_char_width))
    return textwrap.wrap(
        value,
        width=max_chars,
        break_long_words=False,
        replace_whitespace=False,
    ) or [""]


def build_report_pdf(markdown_text: str) -> bytes:
    title, sections = parse_report_sections(markdown_text)

    page_width = 595
    page_height = 842
    margin_x = 46
    content_width = 503
    bottom_margin = 58
    top_after_cover = 755

    colors = {
        "bg": (0.965, 0.98, 0.985),
        "navy": (0.035, 0.075, 0.11),
        "surface": (1, 1, 1),
        "surface_soft": (0.925, 0.965, 0.96),
        "teal": (0.05, 0.55, 0.50),
        "teal_dark": (0.02, 0.28, 0.25),
        "ink": (0.08, 0.14, 0.18),
        "muted": (0.35, 0.43, 0.48),
        "amber": (0.78, 0.42, 0.08),
        "amber_soft": (0.99, 0.94, 0.84),
        "rose": (0.76, 0.16, 0.16),
        "rose_soft": (0.99, 0.90, 0.88),
        "line": (0.82, 0.88, 0.90),
        "white": (1, 1, 1),
    }
    accents = [
        colors["teal"],
        (0.12, 0.38, 0.74),
        colors["amber"],
        (0.45, 0.30, 0.72),
        (0.18, 0.50, 0.28),
        (0.10, 0.42, 0.58),
        colors["rose"],
    ]

    pages: list[list[str]] = []
    commands: list[str] = []
    page_number = 0
    y = top_after_cover

    def rgb(color: tuple[float, float, float]) -> str:
        return f"{color[0]:.3f} {color[1]:.3f} {color[2]:.3f}"

    def add_rect(x: float, y_pos: float, width: float, height: float, fill: tuple[float, float, float]) -> None:
        commands.append(f"{rgb(fill)} rg {x:.1f} {y_pos:.1f} {width:.1f} {height:.1f} re f")

    def add_stroke_rect(
        x: float,
        y_pos: float,
        width: float,
        height: float,
        stroke: tuple[float, float, float],
        line_width: float = 0.8,
    ) -> None:
        commands.append(
            f"{rgb(stroke)} RG {line_width:.1f} w {x:.1f} {y_pos:.1f} "
            f"{width:.1f} {height:.1f} re S"
        )

    def add_text(
        x: float,
        y_pos: float,
        value: str,
        font: str = "F1",
        size: int = 10,
        color: tuple[float, float, float] = colors["ink"],
    ) -> None:
        escaped = escape_pdf_text(value)
        commands.append(
            f"{rgb(color)} rg BT /{font} {size} Tf 1 0 0 1 {x:.1f} {y_pos:.1f} Tm "
            f"({escaped}) Tj ET"
        )

    def add_footer() -> None:
        add_stroke_rect(margin_x, 42, content_width, 0.1, colors["line"], 0.5)
        add_text(margin_x, 28, "Workflow clinique simulé", "F3", 8, colors["muted"])
        add_text(page_width - 92, 28, f"Page {page_number}", "F3", 8, colors["muted"])

    def start_page(first_page: bool = False) -> None:
        nonlocal commands, page_number, y

        if commands:
            add_footer()
            pages.append(commands)

        page_number += 1
        commands = []
        add_rect(0, 0, page_width, page_height, colors["bg"])

        if first_page:
            add_rect(0, 782, page_width, 60, colors["navy"])
            add_rect(0, 782, 8, 60, colors["teal"])
            add_text(margin_x, 813, title, "F2", 18, colors["white"])
            add_text(
                margin_x,
                795,
                "Rapport structuré avec validation humaine et orientation prudente.",
                "F1",
                9,
                (0.75, 0.86, 0.88),
            )
            add_rect(410, 804, 125, 20, colors["teal_dark"])
            add_text(425, 810, "Document simulé", "F2", 8, colors["white"])
            y = 755
        else:
            add_rect(0, 805, page_width, 37, colors["navy"])
            add_rect(0, 805, 8, 37, colors["teal"])
            add_text(margin_x, 818, "Rapport final d'orientation clinique simulée", "F2", 11, colors["white"])
            y = 770

    def ensure_space(height: int) -> None:
        if y - height < bottom_margin:
            start_page(False)

    start_page(True)

    for index, (section_title, raw_lines) in enumerate(sections, start=1):
        accent = accents[(index - 1) % len(accents)]
        soft_fill = colors["surface_soft"]

        if "Mention éthique" in section_title:
            accent = colors["rose"]
            soft_fill = colors["rose_soft"]
        elif "Recommandation" in section_title or "Conclusion" in section_title:
            accent = colors["amber"]
            soft_fill = colors["amber_soft"]

        ensure_space(62)
        add_rect(margin_x, y - 34, content_width, 34, soft_fill)
        add_stroke_rect(margin_x, y - 34, content_width, 34, colors["line"], 0.6)
        add_rect(margin_x, y - 34, 7, 34, accent)
        add_rect(margin_x + 18, y - 27, 24, 20, accent)
        add_text(margin_x + 26, y - 21, str(index), "F2", 10, colors["white"])
        add_text(margin_x + 56, y - 21, section_title, "F2", 12, colors["ink"])
        y -= 50

        content_lines = raw_lines or ["Non renseigné"]
        for raw_line in content_lines:
            line = raw_line.strip()
            if not line:
                y -= 5
                continue

            font = "F1"
            size = 10
            color = colors["ink"]
            x = margin_x + 18
            max_width = content_width - 36
            leading = 14

            if line.startswith("Question"):
                font = "F2"
                color = accent
                y -= 2
            elif line.startswith("Réponse"):
                font = "F2"
                color = colors["teal_dark"]
                x = margin_x + 30
            elif line.startswith("- "):
                x = margin_x + 30
                line = "• " + line[2:]

            for wrapped_line in wrap_pdf_text(line, size, max_width):
                ensure_space(leading + 4)
                add_text(x, y, wrapped_line, font, size, color)
                y -= leading

            y -= 3

        y -= 12

    add_footer()
    pages.append(commands)

    font_object_id = 3 + len(pages) * 2
    object_count = font_object_id + 2
    objects: list[bytes | None] = [None] * (object_count + 1)
    page_ids = []
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    for page_index, page_commands in enumerate(pages):
        content_object_id = 3 + page_index * 2
        page_object_id = content_object_id + 1
        page_ids.append(page_object_id)

        stream = "\n".join(page_commands).encode("cp1252", "replace")
        objects[content_object_id] = (
            f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream"
        )
        objects[page_object_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_object_id} 0 R "
            f"/F2 {font_object_id + 1} 0 R /F3 {font_object_id + 2} 0 R >> >> "
            f"/Contents {content_object_id} 0 R >>"
        ).encode("ascii")
    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects[2] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")
    objects[font_object_id] = (
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
    )
    objects[font_object_id + 1] = (
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"
    )
    objects[font_object_id + 2] = (
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>"
    )
    pdf = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    offsets = [0] * (object_count + 1)
    for object_id in range(1, object_count + 1):
        offsets[object_id] = len(pdf)
        pdf += f"{object_id} 0 obj\n".encode("ascii")
        pdf += objects[object_id] or b""
        pdf += b"\nendobj\n"
    xref_offset = len(pdf)
    pdf += f"xref\n0 {object_count + 1}\n".encode("ascii")
    pdf += b"0000000000 65535 f \n"
    for object_id in range(1, object_count + 1):
        pdf += f"{offsets[object_id]:010d} 00000 n \n".encode("ascii")
    pdf += (
        f"trailer\n<< /Size {object_count + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n"
    ).encode("ascii")
    return pdf


def display_report_downloads(final_report: str) -> None:
    col_txt, col_pdf = st.columns(2)
    with col_txt:
        st.download_button(
            label="Rapport TXT",
            data=final_report.encode("utf-8"),
            file_name=f"rapport_consultation_{st.session_state.thread_id or 'clinique'}.txt",
            mime="text/plain",
            type="primary",
            use_container_width=True,
        )
    with col_pdf:
        st.download_button(
            label="Rapport PDF",
            data=build_report_pdf(final_report),
            file_name=f"rapport_consultation_{st.session_state.thread_id or 'clinique'}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )


def build_patient_answers() -> list[dict[str, str]]:
    return [
        {"question": question, "answer": st.session_state.get(f"q_{index}", "").strip()}
        for index, question in enumerate(PATIENT_QUESTIONS)
    ]


def store_start_response(data: dict, patient_answers: list[dict[str, str]]) -> None:
    st.session_state.thread_id = data.get("thread_id", "")
    st.session_state.diagnostic_summary = data.get("diagnostic_summary", "")
    st.session_state.interim_care = data.get("interim_care", "")
    st.session_state.final_report = data.get("final_report", "")
    st.session_state.patient_answers = data.get("patient_answers", patient_answers)


def load_consultation(detail_data: dict, thread_id: str, patient_case: str) -> None:
    st.session_state.thread_id = thread_id
    st.session_state.patient_case = detail_data.get("patient_case", patient_case)
    st.session_state.patient_answers = detail_data.get("patient_answers", [])
    st.session_state.diagnostic_summary = detail_data.get("diagnostic_summary", "")
    st.session_state.interim_care = detail_data.get("interim_care", "")
    st.session_state.final_report = detail_data.get("final_report", "")
    st.session_state.physician_treatment = detail_data.get("physician_treatment", "")
    st.session_state.physician_treatment_input = st.session_state.physician_treatment
    for index, item in enumerate(st.session_state.patient_answers[:len(PATIENT_QUESTIONS)]):
        st.session_state[f"q_{index}"] = item.get("answer", "")


# ----------------------------------------------------------------------------
#  App
# ----------------------------------------------------------------------------
init_session_state()
apply_theme()

api_status = check_api_status()
page = render_sidebar(api_status)

render_topbar(api_status)
render_stepper(page)


if page == "1. Nouvelle consultation":
    st.header("Nouvelle consultation")
    render_intro(
        "Dossier initial",
        "Saisissez le cas patient de départ. Les réponses détaillées seront collectées à l'étape suivante.",
    )
    case_input = st.text_area(
        "Décrivez le cas patient :",
        value=st.session_state.patient_case,
        placeholder="Patient avec toux, fatigue et fièvre légère depuis 2 jours.",
        height=150,
    )
    if st.button("Enregistrer le cas patient", type="primary"):
        if not case_input.strip():
            st.error("Le champ du cas patient ne peut pas être vide.")
        else:
            st.session_state.patient_case = case_input.strip()
            reset_current_consultation()
            st.success("Cas patient enregistré. Passez maintenant à : Questions patient.")


elif page == "2. Questions patient":
    st.header("Questions patient")
    render_intro(
        "Collecte structurée",
        "Renseignez les cinq réponses patient. Elles seront utilisées pour produire la synthèse préliminaire.",
    )
    if not st.session_state.patient_case:
        st.warning("Veuillez d'abord enregistrer un cas patient sur la page Nouvelle consultation.")
    else:
        st.info(f"Cas en cours : {st.session_state.patient_case}")
        for index, question in enumerate(PATIENT_QUESTIONS):
            st.text_input(question, key=f"q_{index}")
        if st.button("Envoyer les réponses et lancer l'analyse"):
            patient_answers = build_patient_answers()
            if any(not item["answer"] for item in patient_answers):
                st.warning("Veuillez répondre à toutes les questions avant de continuer.")
            elif not api_status:
                st.error("Le service est inaccessible. Veuillez vérifier qu'il est lancé.")
            else:
                payload = {
                    "patient_case": st.session_state.patient_case,
                    "patient_answers": patient_answers,
                }
                with st.spinner("Analyse en cours..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/consultation/start", json=payload, timeout=180
                        )
                        if response.status_code == 200:
                            data = response.json()
                            store_start_response(data, patient_answers)
                            st.success("Consultation créée.")
                            st.subheader("Résultats préliminaires")
                            st.markdown("**Synthèse clinique préliminaire :**")
                            st.info(st.session_state.diagnostic_summary)
                            st.markdown("**Recommandation intermédiaire :**")
                            st.warning(st.session_state.interim_care)
                            st.info("Passez maintenant à : Revue médecin.")
                        else:
                            st.error(get_error_message(response))
                    except requests.exceptions.RequestException as error:
                        st.error(f"Erreur de communication avec le service : {error}")


elif page == "3. Synthèse":
    st.header("Synthèse clinique")
    render_intro(
        "Vue de contrôle",
        "Vérifiez les données enregistrées et suivez la progression avant la validation humaine.",
    )
    if not st.session_state.thread_id:
        st.warning("Aucune consultation active. Veuillez compléter les étapes précédentes.")
    else:
        render_agent_pipeline()
        st.subheader("1. Cas initial")
        st.write(st.session_state.patient_case)
        st.subheader("2. Questions et réponses du patient")
        qa_html = "".join(
            f'<div class="qa"><div class="q">{item["question"]}</div><div class="a">{item["answer"]}</div></div>'
            for item in st.session_state.patient_answers
        )
        st.markdown(f'<div class="panel record">{qa_html}</div>', unsafe_allow_html=True)
        st.subheader("3. Synthèse clinique préliminaire")
        st.info(st.session_state.diagnostic_summary)
        st.subheader("4. Recommandation intermédiaire")
        st.warning(st.session_state.interim_care)

elif page == "4. Revue médecin":
    st.header("Revue médecin")
    render_hil_banner()
    if not st.session_state.thread_id:
        st.warning("Aucune consultation active. Veuillez compléter les étapes précédentes.")
    else:
        render_agent_pipeline()
        st.subheader("Synthèse actuelle à évaluer")
        st.markdown(f"**Synthèse préliminaire :** {st.session_state.diagnostic_summary}")
        st.markdown(f"**Recommandation intermédiaire :** {st.session_state.interim_care}")
        st.markdown("---")
        physician_input = st.text_area(
            "Entrez votre avis médical et le traitement préconisé :",
            height=150,
            placeholder="Repos, hydratation et surveillance. Consulter si aggravation.",
            key="physician_treatment_input",
        )
        if st.button("Valider l'avis médecin et générer le rapport"):
            if not physician_input.strip():
                st.error("L'avis médecin ne peut pas être vide.")
            elif not api_status:
                st.error("Le service est inaccessible. Veuillez vérifier qu'il est lancé.")
            else:
                payload = {
                    "thread_id": st.session_state.thread_id,
                    "physician_treatment": physician_input.strip(),
                }
                with st.spinner("Génération du rapport final..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/consultation/resume", json=payload, timeout=180
                        )
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.final_report = data.get(
                                "final_report", "Rapport non disponible."
                            )
                            st.session_state.physician_treatment = physician_input.strip()
                            st.success("Avis médecin ajouté et rapport généré.")
                            st.subheader("Avis médecin transmis")
                            st.write(st.session_state.physician_treatment)
                            st.markdown("### Aperçu du rapport final")
                            st.markdown(st.session_state.final_report)
                            display_report_downloads(st.session_state.final_report)
                            st.info("Consultez ou téléchargez le rapport complet sur : Rapport final.")
                        else:
                            st.error(get_error_message(response))
                    except requests.exceptions.RequestException as error:
                        st.error(f"Erreur de communication avec le service : {error}")


elif page == "5. Rapport final":
    st.header("Rapport final")
    render_intro("Document final", "Consultez le rapport structuré et téléchargez-le en TXT ou en PDF.")
    if not st.session_state.final_report:
        st.warning("Aucun rapport final disponible. Veuillez compléter la revue médecin.")
    else:
        st.markdown("---")
        st.markdown(st.session_state.final_report)
        st.markdown("---")
        display_report_downloads(st.session_state.final_report)
        st.error("Ce système ne remplace pas une consultation médicale.")


elif page == "6. Historique":
    st.header("Historique des consultations")
    render_intro(
        "Historique persistant",
        "Chargez une consultation enregistrée et reprenez son suivi.",
    )
    if not api_status:
        st.error("Le service est inaccessible. Impossible de charger l'historique.")
    else:
        try:
            response = requests.get(f"{API_URL}/consultations/history", timeout=60)
            if response.status_code == 200:
                history_data = response.json()
                consultations = history_data.get("consultations", [])
                st.write(
                    f"**Nombre total de consultations :** {history_data.get('total', len(consultations))}"
                )
                if not consultations:
                    st.info("Aucune consultation enregistrée pour le moment.")
                else:
                    for item in consultations:
                        thread_id = item.get("thread_id", "Inconnu")
                        patient_case = item.get("patient_case", "N/A")
                        status = item.get("status", "N/A")
                        with st.expander(f"Consultation {thread_id} — Statut : {status}"):
                            st.write(f"**Cas patient :** {patient_case}")
                            if st.button(
                                "Charger cette consultation",
                                key=f"load_{thread_id}",
                                type="primary",
                            ):
                                try:
                                    detail_response = requests.get(
                                        f"{API_URL}/consultation/{thread_id}", timeout=60
                                    )
                                    if detail_response.status_code == 200:
                                        load_consultation(
                                            detail_response.json(), thread_id, patient_case
                                        )
                                        st.success(
                                            f"Consultation {thread_id} chargée. "
                                            "Naviguez sur les autres pages pour voir les détails."
                                        )
                                    else:
                                        st.error(get_error_message(detail_response))
                                except requests.exceptions.RequestException as error:
                                    st.error(f"Erreur lors du chargement des détails : {error}")
            else:
                st.error(get_error_message(response))
        except requests.exceptions.RequestException as error:
            st.error(f"Erreur lors de la récupération de l'historique : {error}")
