import streamlit as st
from collections import Counter, defaultdict

from copa_data import GRUPOS, RODADA_32, OITAVAS, QUARTAS, SEMIS, FINAL
from database import stats_grupos, stats_bracket

st.title("📊 Estatísticas do Bolão")

tab_grupos, tab_bracket = st.tabs(["⚽ Classificação por Grupos", "🏆 Chaveamento"])

# ─────────────────────────────────────────────────────────────────
# TAB 1 — Classificação por grupos
# ─────────────────────────────────────────────────────────────────
with tab_grupos:
    rows = stats_grupos()

    if not rows:
        st.info("Nenhum palpite de grupo registrado ainda.")
    else:
        votos_1: dict[str, Counter] = defaultdict(Counter)
        votos_2: dict[str, Counter] = defaultdict(Counter)
        n_grupo: dict[str, int] = defaultdict(int)

        for r in rows:
            g = r["grupo"]
            votos_1[g][r["primeiro_lugar"]] += 1
            votos_2[g][r["segundo_lugar"]] += 1
            n_grupo[g] += 1

        subtabs = st.tabs(["🌍 Geral"] + [f"Grupo {g}" for g in GRUPOS])

        # ── Geral: ranking de todos os 48 times ───────────────────
        with subtabs[0]:
            st.caption("Times com maior % de palpites para se classificar (1º ou 2º no grupo), entre todos os participantes.")
            st.write("")

            ranking = []
            for grupo, times in GRUPOS.items():
                n = n_grupo.get(grupo, 0) or 1
                for time in times:
                    pct = round((votos_1[grupo][time] + votos_2[grupo][time]) / n * 100, 1)
                    ranking.append({"time": time, "grupo": grupo, "pct": pct})

            ranking.sort(key=lambda x: x["pct"], reverse=True)

            medals = {1: "🥇", 2: "🥈", 3: "🥉"}
            for pos, d in enumerate(ranking, 1):
                label = medals.get(pos, f"{pos}.")
                col_rank, col_bar, col_pct = st.columns([1, 7, 2])
                with col_rank:
                    st.write(label)
                with col_bar:
                    st.progress(
                        d["pct"] / 100,
                        text=f"**{d['time']}** — Grupo {d['grupo']}",
                    )
                with col_pct:
                    st.write(f"**{d['pct']}%**")

        # ── Por grupo ─────────────────────────────────────────────
        for tab, (grupo, times) in zip(subtabs[1:], GRUPOS.items()):
            with tab:
                n = n_grupo.get(grupo, 0)
                if n == 0:
                    st.info("Sem palpites para este grupo ainda.")
                    continue

                st.caption(f"Baseado em **{n}** palpite(s)")
                st.write("")

                data = sorted(
                    [
                        {
                            "time": t,
                            "pct_1": round(votos_1[grupo][t] / n * 100, 1),
                            "pct_2": round(votos_2[grupo][t] / n * 100, 1),
                            "pct_av": round(
                                (votos_1[grupo][t] + votos_2[grupo][t]) / n * 100, 1
                            ),
                        }
                        for t in times
                    ],
                    key=lambda x: x["pct_av"],
                    reverse=True,
                )

                for i, d in enumerate(data):
                    badge = "🟢" if i < 2 else "🔴"
                    col_time, col_bar, col_pct = st.columns([4, 5, 2])
                    with col_time:
                        st.write(f"{badge} **{d['time']}**")
                        st.caption(f"1º lugar: {d['pct_1']}%  ·  2º lugar: {d['pct_2']}%")
                    with col_bar:
                        st.progress(d["pct_av"] / 100)
                    with col_pct:
                        st.write(f"**{d['pct_av']}%**")
                    st.write("")

# ─────────────────────────────────────────────────────────────────
# TAB 2 — Chaveamento
# ─────────────────────────────────────────────────────────────────
with tab_bracket:
    rows_b = stats_bracket()

    if not rows_b:
        st.info("Nenhum palpite de chaveamento registrado ainda.")
    else:
        votos_jogo: dict[int, Counter] = defaultdict(Counter)
        for r in rows_b:
            votos_jogo[r["jogo_id"]][r["vencedor"]] += 1

        # ── Destaque: Campeão ──────────────────────────────────────
        final_picks = votos_jogo.get(FINAL["id"], Counter())
        if final_picks:
            st.subheader("🏆 Campeão mais votado")
            total_f = sum(final_picks.values())
            top_campeoes = final_picks.most_common(4)
            medals_f = ["🥇", "🥈", "🥉", "4º"]
            cols = st.columns(len(top_campeoes))
            for col, medal, (time, v) in zip(cols, medals_f, top_campeoes):
                with col:
                    st.metric(
                        label=f"{medal} {time}",
                        value=f"{round(v / total_f * 100, 1)}%",
                        delta=f"{v} voto(s)",
                        delta_color="off",
                    )
            st.divider()

        # ── Abas por fase ──────────────────────────────────────────
        round_tabs = st.tabs([
            "⚔️ Rodada de 32",
            "🔥 Oitavas",
            "💥 Quartas",
            "🌟 Semis",
            "🏆 Final",
        ])
        rounds = [RODADA_32, OITAVAS, QUARTAS, SEMIS, [FINAL]]

        for rtab, matches in zip(round_tabs, rounds):
            with rtab:
                has_data = any(votos_jogo.get(m["id"]) for m in matches)
                if not has_data:
                    st.info("Nenhum palpite registrado para esta fase ainda.")
                    continue

                for m in matches:
                    jid = m["id"]
                    picks = votos_jogo.get(jid, Counter())
                    if not picks:
                        continue

                    total_j = sum(picks.values())
                    with st.container(border=True):
                        st.caption(f"Jogo {jid} — {total_j} palpite(s)")
                        for time, v in picks.most_common():
                            pct = round(v / total_j * 100, 1)
                            col_time, col_bar, col_pct = st.columns([4, 5, 2])
                            with col_time:
                                st.write(f"**{time}**")
                            with col_bar:
                                st.progress(pct / 100)
                            with col_pct:
                                st.write(f"**{pct}%**")
                    st.write("")
