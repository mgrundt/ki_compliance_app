"""Verlinkung zum offiziellen EU-KI-VO Explorer."""

EXPLORER_URL = "https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer"
REGULATION_LABEL = "Verordnung (EU) 2024/1689"


def article_url(article: int) -> str:
    return f"https://ai-act-service-desk.ec.europa.eu/de/ai-act/article-{article}"


def annex_url(annex: int) -> str:
    return f"https://ai-act-service-desk.ec.europa.eu/de/ai-act/annex-{annex}"


WIZARD_STEP_SOURCES: dict[int, list[tuple[str, str]]] = {
    0: [
        ("Art. 2 – Anwendungsbereich", article_url(2)),
        ("Art. 3 – Begriffsbestimmungen", article_url(3)),
    ],
    1: [
        ("Art. 3 – Begriffsbestimmungen", article_url(3)),
    ],
    2: [
        ("Art. 5 – Verbotene Praktiken", article_url(5)),
    ],
    3: [
        ("Art. 6 – Hochrisiko-Einstufung", article_url(6)),
        ("Anhang III – Hochrisiko-Bereiche", annex_url(3)),
        ("Art. 71 – EU-Datenbank", article_url(71)),
    ],
    4: [
        ("Art. 50 – Transparenzpflichten", article_url(50)),
        ("Art. 51 – GPAI mit systemischem Risiko", article_url(51)),
        ("Art. 53 – Pflichten GPAI-Anbieter", article_url(53)),
    ],
}

CLASSIFICATION_SOURCES: dict[str, list[tuple[str, str]]] = {
    "Verboten": [("Art. 5 – Verbotene Praktiken", article_url(5))],
    "Hochrisiko": [
        ("Art. 6 – Hochrisiko-Einstufung", article_url(6)),
        ("Anhang III – Hochrisiko-Bereiche", annex_url(3)),
        ("Art. 26 – Pflichten der Betreiber", article_url(26)),
    ],
    "Transparenzpflicht": [("Art. 50 – Transparenzpflichten", article_url(50))],
    "Minimales Risiko": [("AI Act Explorer – Gesamtübersicht", EXPLORER_URL)],
    "Kein KI-System": [
        ("Art. 3 – Begriffsbestimmungen", article_url(3)),
        ("Art. 2 – Anwendungsbereich", article_url(2)),
    ],
    "Vom Anwendungsbereich befreit": [("Art. 2 – Anwendungsbereich", article_url(2))],
}

CORE_ARTICLE_LINKS = [
    ("Art. 2 – Anwendungsbereich", article_url(2)),
    ("Art. 3 – Begriffsbestimmungen", article_url(3)),
    ("Art. 5 – Verbotene Praktiken", article_url(5)),
    ("Art. 6 – Hochrisiko", article_url(6)),
    ("Anhang III", annex_url(3)),
    ("Art. 50 – Transparenz", article_url(50)),
    ("Art. 51 – GPAI", article_url(51)),
    ("Art. 71 – EU-Datenbank", article_url(71)),
    ("Art. 99 – Sanktionen", article_url(99)),
]
