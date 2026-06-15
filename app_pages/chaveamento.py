import streamlit as st

from copa_data import (
    RODADA_32, OITAVAS, QUARTAS, SEMIS, FINAL,
    resolver_slot, gerar_terceiros_sorteados,
)
from database import (
    buscar_palpites,
    buscar_sorteio_terceiros, salvar_sorteio_terceiros,
    buscar_palpites_bracket, salvar_palpites_bracket,
)

st.title("🗺️ Chaveamento — Copa do Mundo 2026")

pid  = st.session_state.get("participante_id")
nome = st.session_state.get("participante_nome")

# ── Load data ──────────────────────────────────────────────────
palpites_grupo: dict = {}
sorteio: dict = {}
bracket_picks: dict = {}

if pid:
    palpites_grupo = buscar_palpites(pid)

    if palpites_grupo:
        sorteio = buscar_sorteio_terceiros(pid)
        if not sorteio:
            sorteio = gerar_terceiros_sorteados(palpites_grupo)
            salvar_sorteio_terceiros(pid, {str(k): v for k, v in sorteio.items()})

    bracket_picks = buscar_palpites_bracket(pid)

    # Seed session_state from saved picks (only when key not yet set)
    for jid, vencedor in bracket_picks.items():
        if f"bk_{jid}" not in st.session_state:
            st.session_state[f"bk_{jid}"] = vencedor

# ── Banner ─────────────────────────────────────────────────────
if pid and palpites_grupo:
    st.info(
        f"Chaveamento de **{nome}** — escolha os vencedores de cada jogo até o 🏆 Campeão!"
    )
elif pid:
    st.warning("Faça seus palpites de grupos na aba **Participar** primeiro.")
else:
    st.caption("Entre na aba **Participar** para ver e editar seu chaveamento personalizado.")

st.divider()

# ── Bracket flow lookups ───────────────────────────────────────
# next_round_id → [prev_match1_id, prev_match2_id]
r32_feeds: dict[int, list[int]] = {}
for m in RODADA_32:
    r32_feeds.setdefault(m["r16"], []).append(m["id"])

r16_feeds: dict[int, list[int]] = {}
for m in OITAVAS:
    r16_feeds.setdefault(m["qf"], []).append(m["id"])

qf_feeds: dict[int, list[int]] = {}
for m in QUARTAS:
    qf_feeds.setdefault(m["sf"], []).append(m["id"])

can_pick = bool(pid and palpites_grupo)


def cur_pick(jid: int) -> str:
    return st.session_state.get(f"bk_{jid}", bracket_picks.get(jid, ""))


def venc(jid: int) -> str:
    p = cur_pick(jid)
    return p if p else f"Venc. Jogo {jid}"


def render_match(col, jid: int, t1: str, t2: str) -> None:
    with col:
        with st.container(border=True):
            st.caption(f"Jogo {jid}")
            if can_pick:
                options = [t1, t2]
                saved = cur_pick(jid)
                idx = options.index(saved) if saved in options else 0
                st.radio(
                    f"jogo_{jid}",
                    options,
                    index=idx,
                    key=f"bk_{jid}",
                    label_visibility="collapsed",
                )
            else:
                st.markdown(f"**{t1}**")
                st.markdown("**— vs —**")
                st.markdown(f"**{t2}**")


# ── Tabs ───────────────────────────────────────────────────────
tab_r32, tab_r16, tab_qf, tab_sf, tab_final = st.tabs([
    "⚔️ Rodada de 32",
    "🔥 Oitavas de Final",
    "💥 Quartas de Final",
    "🌟 Semifinais",
    "🏆 Final",
])

# Rodada de 32
with tab_r32:
    st.subheader("Rodada de 32")
    st.caption(
        "24 classificados (1º e 2º de cada grupo) + 8 melhores 3ºs colocados "
        "(sorteados aleatoriamente entre os 12 grupos)."
    )
    st.write("")
    for i in range(0, len(RODADA_32), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j < len(RODADA_32):
                m = RODADA_32[i + j]
                t1 = resolver_slot(m["t1"][0], m["t1"][1], palpites_grupo, sorteio, m["id"])
                t2 = resolver_slot(m["t2"][0], m["t2"][1], palpites_grupo, sorteio, m["id"])
                render_match(col, m["id"], t1, t2)

# Oitavas de Final
with tab_r16:
    st.subheader("Oitavas de Final")
    st.caption("Os 16 vencedores da Rodada de 32 se enfrentam.")
    st.write("")
    for i in range(0, len(OITAVAS), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            if i + j < len(OITAVAS):
                m = OITAVAS[i + j]
                feeders = r32_feeds.get(m["id"], [])
                t1 = venc(feeders[0]) if len(feeders) > 0 else m["t1"]
                t2 = venc(feeders[1]) if len(feeders) > 1 else m["t2"]
                render_match(col, m["id"], t1, t2)

# Quartas de Final
with tab_qf:
    st.subheader("Quartas de Final")
    st.caption("Os 8 times restantes decidem as vagas para a semifinal.")
    st.write("")
    cols = st.columns(2)
    for i, m in enumerate(QUARTAS):
        feeders = r16_feeds.get(m["id"], [])
        t1 = venc(feeders[0]) if len(feeders) > 0 else m["t1"]
        t2 = venc(feeders[1]) if len(feeders) > 1 else m["t2"]
        render_match(cols[i % 2], m["id"], t1, t2)

# Semifinais
with tab_sf:
    st.subheader("Semifinais")
    st.caption("Os 4 semifinalistas disputam as vagas para a grande final.")
    st.write("")
    cols = st.columns(2)
    for i, m in enumerate(SEMIS):
        feeders = qf_feeds.get(m["id"], [])
        t1 = venc(feeders[0]) if len(feeders) > 0 else m["t1"]
        t2 = venc(feeders[1]) if len(feeders) > 1 else m["t2"]
        render_match(cols[i], m["id"], t1, t2)

# Final
with tab_final:
    st.subheader("Final — 19 de julho de 2026")
    st.caption("MetLife Stadium · East Rutherford, Nova Jersey")
    st.write("")

    sf_t1 = venc(SEMIS[0]["id"])
    sf_t2 = venc(SEMIS[1]["id"])

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.markdown("### 🏆 Final 🏆")
            if can_pick:
                options = [sf_t1, sf_t2]
                saved = cur_pick(FINAL["id"])
                idx = options.index(saved) if saved in options else 0
                campeao = st.radio(
                    "Campeão",
                    options,
                    index=idx,
                    key=f"bk_{FINAL['id']}",
                )
                if campeao:
                    st.success(f"🥇 Seu campeão: **{campeao}**")
            else:
                st.markdown(f"### {sf_t1}")
                st.markdown("vs")
                st.markdown(f"### {sf_t2}")

# ── Save button ────────────────────────────────────────────────
st.divider()
if can_pick:
    col_btn, _ = st.columns([1, 4])
    with col_btn:
        if st.button("💾 Salvar Chaveamento", type="primary"):
            new_picks: dict = {}
            all_matches = RODADA_32 + OITAVAS + QUARTAS + SEMIS + [{"id": FINAL["id"]}]
            for m in all_matches:
                val = st.session_state.get(f"bk_{m['id']}", "")
                if val:
                    new_picks[m["id"]] = val
            try:
                salvar_palpites_bracket(pid, new_picks)
                st.success("Chaveamento salvo! Boa sorte! 🎉")
            except Exception as e:
                st.error(f"Erro ao salvar: {e}")
