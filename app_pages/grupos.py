import streamlit as st
import pandas as pd

from copa_data import GRUPOS

st.title("⚽ Simulador da Copa do Mundo 2026")
st.caption("Tabelas de classificação da fase de grupos — 12 grupos, 48 seleções")
st.divider()

grupos_list = list(GRUPOS.items())

for row_start in range(0, 12, 3):
    cols = st.columns(3)
    for col_idx, col in enumerate(cols):
        grupo_idx = row_start + col_idx
        if grupo_idx >= len(grupos_list):
            break
        letra, times = grupos_list[grupo_idx]
        with col:
            with st.container(border=True):
                st.subheader(f"Grupo {letra}")
                df = pd.DataFrame({
                    "Seleção": times,
                    "P":  [0] * 4,
                    "J":  [0] * 4,
                    "V":  [0] * 4,
                    "E":  [0] * 4,
                    "D":  [0] * 4,
                    "GP": [0] * 4,
                    "GC": [0] * 4,
                    "SG": [0] * 4,
                })
                st.dataframe(df, hide_index=True)
