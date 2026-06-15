import streamlit as st

from copa_data import GRUPOS
from database import criar_participante, salvar_palpites, buscar_participante_por_email

st.title("Participar do Bolão")

# ── Identificação ─────────────────────────────────────────────
if st.session_state.participante_id is None:

    opcao = st.radio(
        "Como deseja continuar?",
        ["Novo cadastro", "Já tenho cadastro"],
        horizontal=True,
    )

    if opcao == "Novo cadastro":
        with st.form("registro"):
            nome     = st.text_input("Nome completo")
            telefone = st.text_input("Telefone")
            email    = st.text_input("Email")
            submitted = st.form_submit_button("Cadastrar", type="primary")

        if submitted:
            if not nome.strip() or not telefone.strip() or not email.strip():
                st.error("Preencha todos os campos.")
            else:
                try:
                    participante = criar_participante(nome.strip(), telefone.strip(), email.strip())
                    st.session_state.participante_id   = participante["id"]
                    st.session_state.participante_nome = participante["nome"]
                    st.rerun()
                except Exception as e:
                    if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                        st.error("Este email já está cadastrado. Use a opção **Já tenho cadastro**.")
                    else:
                        st.error(f"Erro ao cadastrar: {e}")

    else:  # Já tenho cadastro
        with st.form("login"):
            email     = st.text_input("Seu email de cadastro")
            submitted = st.form_submit_button("Entrar", type="primary")

        if submitted:
            if not email.strip():
                st.error("Informe seu email.")
            else:
                participante = buscar_participante_por_email(email.strip())
                if participante:
                    st.session_state.participante_id   = participante["id"]
                    st.session_state.participante_nome = participante["nome"]
                    st.rerun()
                else:
                    st.error("Email não encontrado. Verifique ou faça um novo cadastro.")

# ── Palpites ──────────────────────────────────────────────────
else:
    st.success(f"Olá, **{st.session_state.participante_nome}**! Faça seus palpites abaixo.")

    col_sair, _ = st.columns([1, 5])
    with col_sair:
        if st.button("Sair", icon=":material/logout:"):
            st.session_state.participante_id   = None
            st.session_state.participante_nome = None
            st.rerun()

    st.subheader("Seus palpites")
    st.caption("Escolha os dois times que vão se classificar em cada grupo.")
    st.divider()

    grupos_list = list(GRUPOS.items())

    with st.form("palpites"):
        for row_start in range(0, 12, 3):
            cols = st.columns(3)
            for col_idx, col in enumerate(cols):
                grupo_idx = row_start + col_idx
                if grupo_idx >= len(grupos_list):
                    break
                letra, times = grupos_list[grupo_idx]
                with col:
                    with st.container(border=True):
                        st.markdown(f"**Grupo {letra}**")
                        st.selectbox("1º Lugar", times, key=f"g{letra}_1")
                        st.selectbox("2º Lugar", times, key=f"g{letra}_2")

        st.divider()
        submitted = st.form_submit_button("Salvar palpites", type="primary")

    if submitted:
        erros = []
        palpites = {}
        for letra, times in grupos_list:
            p1 = st.session_state[f"g{letra}_1"]
            p2 = st.session_state[f"g{letra}_2"]
            if p1 == p2:
                erros.append(f"Grupo {letra}: 1º e 2º lugar não podem ser o mesmo time.")
            else:
                palpites[letra] = {"primeiro": p1, "segundo": p2}

        if erros:
            for msg in erros:
                st.error(msg)
        else:
            try:
                salvar_palpites(st.session_state.participante_id, palpites)
                st.success("Palpites salvos com sucesso! Boa sorte! 🎉")
            except Exception as e:
                st.error(f"Erro ao salvar palpites: {e}")
