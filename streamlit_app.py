import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Bolão Copa do Mundo 2026",
    page_icon="⚽",
    layout="wide",
)

# Validate credentials (env var or Streamlit Cloud secrets)
def _get_credential(key: str) -> str | None:
    val = os.getenv(key)
    if val:
        return val
    try:
        return st.secrets[key]
    except Exception:
        return None

if not _get_credential("SUPABASE_URL") or not _get_credential("SUPABASE_KEY"):
    st.error(
        "**Credenciais do Supabase não configuradas.**\n\n"
        "Para rodar localmente, crie um arquivo `.env` na raiz do projeto:\n"
        "```\n"
        "SUPABASE_URL=https://seu-projeto.supabase.co\n"
        "SUPABASE_KEY=sua-chave-anon\n"
        "```\n\n"
        "Para o Streamlit Cloud, configure em **Settings → Secrets**."
    )
    st.stop()

if "participante_id" not in st.session_state:
    st.session_state.participante_id = None
if "participante_nome" not in st.session_state:
    st.session_state.participante_nome = None

page = st.navigation(
    [
        st.Page("app_pages/grupos.py",       title="Grupos",        icon=":material/public:"),
        st.Page("app_pages/chaveamento.py",  title="Chaveamento",   icon=":material/account_tree:"),
        st.Page("app_pages/participar.py",   title="Participar",    icon=":material/sports_soccer:"),
        st.Page("app_pages/ranking.py",      title="Ranking",       icon=":material/leaderboard:"),
        st.Page("app_pages/estatisticas.py", title="Estatísticas",  icon=":material/bar_chart:"),
    ],
    position="top",
)

page.run()
