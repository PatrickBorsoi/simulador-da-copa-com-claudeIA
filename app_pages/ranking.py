import streamlit as st
import pandas as pd

from database import listar_participantes

st.title("🏆 Ranking dos Participantes")

participantes = listar_participantes()

if not participantes:
    st.info("Nenhum participante cadastrado ainda. Seja o primeiro!")
else:
    df = pd.DataFrame(participantes)
    df = df.rename(columns={
        "nome": "Participante",
        "created_at": "Inscrito em",
    })
    st.dataframe(
        df[["Participante", "Inscrito em"]],
        hide_index=True,
        column_config={
            "Inscrito em": st.column_config.DatetimeColumn(
                "Inscrito em",
                format="DD/MM/YYYY HH:mm",
            )
        },
    )
    st.caption(f"Total de participantes: **{len(participantes)}**")
