import os

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


def _secret(key: str) -> str:
    val = os.getenv(key)
    if val:
        return val
    try:
        return st.secrets[key]
    except Exception:
        raise RuntimeError(f"Variável '{key}' não encontrada no .env nem nos secrets.")


@st.cache_resource
def get_client() -> Client:
    return create_client(_secret("SUPABASE_URL"), _secret("SUPABASE_KEY"))


def criar_participante(nome: str, telefone: str, email: str) -> dict:
    result = get_client().table("participantes").insert(
        {"nome": nome, "telefone": telefone, "email": email.strip().lower()}
    ).execute()
    return result.data[0]


def salvar_palpites(participante_id: str, palpites: dict) -> None:
    rows = [
        {
            "participante_id": participante_id,
            "grupo": grupo,
            "primeiro_lugar": times["primeiro"],
            "segundo_lugar": times["segundo"],
        }
        for grupo, times in palpites.items()
    ]
    get_client().table("palpites").upsert(
        rows, on_conflict="participante_id,grupo"
    ).execute()


def listar_participantes() -> list:
    result = (
        get_client()
        .table("participantes")
        .select("nome, email, telefone, created_at")
        .order("created_at", desc=True)
        .execute()
    )
    return result.data


def buscar_participante_por_email(email: str) -> dict | None:
    result = (
        get_client()
        .table("participantes")
        .select("id, nome, email")
        .ilike("email", email.strip())
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


def buscar_palpites(participante_id: str) -> dict:
    result = (
        get_client()
        .table("palpites")
        .select("grupo, primeiro_lugar, segundo_lugar")
        .eq("participante_id", participante_id)
        .execute()
    )
    return {row["grupo"]: row for row in result.data}


def salvar_sorteio_terceiros(participante_id: str, sorteio: dict) -> None:
    get_client().table("sorteio_terceiros").upsert(
        {"participante_id": participante_id, "sorteio": sorteio},
        on_conflict="participante_id",
    ).execute()


def buscar_sorteio_terceiros(participante_id: str) -> dict:
    result = (
        get_client()
        .table("sorteio_terceiros")
        .select("sorteio")
        .eq("participante_id", participante_id)
        .limit(1)
        .execute()
    )
    if result.data:
        return {int(k): v for k, v in result.data[0]["sorteio"].items()}
    return {}


def salvar_palpites_bracket(participante_id: str, bracket: dict) -> None:
    if not bracket:
        return
    rows = [
        {"participante_id": participante_id, "jogo_id": jid, "vencedor": venc}
        for jid, venc in bracket.items()
    ]
    get_client().table("palpites_bracket").upsert(
        rows, on_conflict="participante_id,jogo_id"
    ).execute()


def buscar_palpites_bracket(participante_id: str) -> dict:
    result = (
        get_client()
        .table("palpites_bracket")
        .select("jogo_id,vencedor")
        .eq("participante_id", participante_id)
        .execute()
    )
    return {row["jogo_id"]: row["vencedor"] for row in result.data}
