import random

GRUPOS: dict[str, list[str]] = {
    "A": ["México", "África do Sul", "Coreia do Sul", "Tchéquia"],
    "B": ["Canadá", "Bósnia e Herzegovina", "Qatar", "Suíça"],
    "C": ["Brasil", "Marrocos", "Haiti", "Escócia"],
    "D": ["USA", "Paraguai", "Austrália", "Turquia"],
    "E": ["Alemanha", "Curaçao", "Costa do Marfim", "Equador"],
    "F": ["Países Baixos", "Japão", "Suécia", "Tunísia"],
    "G": ["Bélgica", "Egito", "Irã", "Nova Zelândia"],
    "H": ["Espanha", "Cabo Verde", "Arábia Saudita", "Uruguai"],
    "I": ["França", "Senegal", "Iraque", "Noruega"],
    "J": ["Argentina", "Argélia", "Áustria", "Jordânia"],
    "K": ["Portugal", "DR Congo", "Uzbequistão", "Colômbia"],
    "L": ["Inglaterra", "Croácia", "Gana", "Panamá"],
}

# Round of 32 — matchups defined by FIFA draw
# t1/t2: ("pos", "group") where pos is "1", "2", or "3"
# "3" means best 3rd-place qualifier (cannot be pre-determined)
RODADA_32: list[dict] = [
    {"id": 73,  "t1": ("2", "A"), "t2": ("2", "B"), "r16": 90},
    {"id": 74,  "t1": ("1", "E"), "t2": ("3", "?"), "r16": 89},
    {"id": 75,  "t1": ("1", "F"), "t2": ("2", "C"), "r16": 90},
    {"id": 76,  "t1": ("1", "C"), "t2": ("2", "F"), "r16": 91},
    {"id": 77,  "t1": ("1", "I"), "t2": ("3", "?"), "r16": 89},
    {"id": 78,  "t1": ("2", "E"), "t2": ("2", "I"), "r16": 91},
    {"id": 79,  "t1": ("1", "A"), "t2": ("3", "?"), "r16": 92},
    {"id": 80,  "t1": ("1", "L"), "t2": ("3", "?"), "r16": 92},
    {"id": 81,  "t1": ("1", "D"), "t2": ("3", "?"), "r16": 94},
    {"id": 82,  "t1": ("1", "G"), "t2": ("3", "?"), "r16": 94},
    {"id": 83,  "t1": ("2", "K"), "t2": ("2", "L"), "r16": 93},
    {"id": 84,  "t1": ("1", "H"), "t2": ("2", "J"), "r16": 93},
    {"id": 85,  "t1": ("1", "B"), "t2": ("3", "?"), "r16": 96},
    {"id": 86,  "t1": ("1", "J"), "t2": ("2", "H"), "r16": 95},
    {"id": 87,  "t1": ("1", "K"), "t2": ("3", "?"), "r16": 96},
    {"id": 88,  "t1": ("2", "D"), "t2": ("2", "G"), "r16": 95},
]

OITAVAS: list[dict] = [
    {"id": 89, "t1": "Venc. Jogo 74", "t2": "Venc. Jogo 77", "qf": 97},
    {"id": 90, "t1": "Venc. Jogo 73", "t2": "Venc. Jogo 75", "qf": 97},
    {"id": 91, "t1": "Venc. Jogo 76", "t2": "Venc. Jogo 78", "qf": 99},
    {"id": 92, "t1": "Venc. Jogo 79", "t2": "Venc. Jogo 80", "qf": 99},
    {"id": 93, "t1": "Venc. Jogo 83", "t2": "Venc. Jogo 84", "qf": 98},
    {"id": 94, "t1": "Venc. Jogo 81", "t2": "Venc. Jogo 82", "qf": 98},
    {"id": 95, "t1": "Venc. Jogo 86", "t2": "Venc. Jogo 88", "qf": 100},
    {"id": 96, "t1": "Venc. Jogo 85", "t2": "Venc. Jogo 87", "qf": 100},
]

QUARTAS: list[dict] = [
    {"id": 97,  "t1": "Venc. Jogo 89", "t2": "Venc. Jogo 90", "sf": 101},
    {"id": 98,  "t1": "Venc. Jogo 93", "t2": "Venc. Jogo 94", "sf": 101},
    {"id": 99,  "t1": "Venc. Jogo 91", "t2": "Venc. Jogo 92", "sf": 102},
    {"id": 100, "t1": "Venc. Jogo 95", "t2": "Venc. Jogo 96", "sf": 102},
]

SEMIS: list[dict] = [
    {"id": 101, "t1": "Venc. Jogo 97",  "t2": "Venc. Jogo 98"},
    {"id": 102, "t1": "Venc. Jogo 99",  "t2": "Venc. Jogo 100"},
]

FINAL: dict = {"id": 104, "t1": "Venc. Jogo 101", "t2": "Venc. Jogo 102"}


def gerar_terceiros_sorteados(palpites_grupo: dict) -> dict:
    """
    Randomly assigns 8 third-place teams to the 8 bracket slots in RODADA_32.
    Returns {match_id: team_name}.
    """
    slots = [m["id"] for m in RODADA_32 if m["t1"][0] == "3" or m["t2"][0] == "3"]

    terceiros = []
    for grupo, times in GRUPOS.items():
        p = palpites_grupo.get(grupo, {})
        p1 = p.get("primeiro_lugar", "")
        p2 = p.get("segundo_lugar", "")
        restantes = [t for t in times if t != p1 and t != p2]
        terceiros.append(random.choice(restantes) if restantes else times[2])

    qualificados = random.sample(terceiros, min(8, len(terceiros)))
    return dict(zip(slots, qualificados))


def resolver_slot(
    pos: str,
    grupo: str,
    palpites: dict,
    sorteio: dict | None = None,
    jogo_id: int | None = None,
) -> str:
    if pos == "3":
        if sorteio and jogo_id is not None and jogo_id in sorteio:
            return sorteio[jogo_id]
        return "3º Classificado"
    if grupo not in palpites:
        return f"{pos}º Grupo {grupo}"
    p = palpites[grupo]
    if pos == "1":
        return p.get("primeiro_lugar", f"1º Grupo {grupo}")
    return p.get("segundo_lugar", f"2º Grupo {grupo}")
