"""Verlinkung zum offiziellen EU-KI-VO Explorer der Europäischen Kommission."""

from __future__ import annotations

EXPLORER_URL = "https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer"
REGULATION_LABEL = "Verordnung (EU) 2024/1689"


def article_url(article: int) -> str:
    return f"https://ai-act-service-desk.ec.europa.eu/de/ai-act/article-{article}"


def annex_url(annex: int) -> str:
    return f"https://ai-act-service-desk.ec.europa.eu/de/ai-act/annex-{annex}"


def article_link(article: int, label: str | None = None) -> str:
    text = label or f"Art. {article}"
    return f"[{text}]({article_url(article)})"


def annex_link(annex: int, label: str | None = None) -> str:
    text = label or f"Anhang {annex}"
    return f"[{text}]({annex_url(annex)})"


# Häufig genutzte Rechtsgrundlagen im Assessment-Wizard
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


def render_sidebar() -> None:
    """Zeigt Rechtsquellen in der Sidebar auf allen Seiten."""
    import streamlit as st

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Rechtsquellen**")
    st.sidebar.markdown(
        f"[EU KI-VO Explorer]({EXPLORER_URL})  \n"
        f"<small>{REGULATION_LABEL}</small>",
        unsafe_allow_html=True,
    )
    with st.sidebar.expander("Häufige Artikel"):
        for label, url in _CORE_ARTICLE_LINKS:
            st.markdown(f"- [{label}]({url})")


def render_wizard_step_sources(step: int) -> None:
    """Zeigt passende Rechtsquellen unter dem Wizard-Schritt."""
    import streamlit as st

    sources = WIZARD_STEP_SOURCES.get(step, [])
    if not sources:
        return
    links = " · ".join(f"[{label}]({url})" for label, url in sources)
    st.caption(f"Rechtsquellen (für Vertiefung): {links}")


def render_classification_sources(classification: str) -> None:
    """Zeigt zur Einstufung passende Rechtsquellen auf der Ergebnisseite."""
    import streamlit as st

    sources = CLASSIFICATION_SOURCES.get(classification, [])
    if not sources:
        sources = [("AI Act Explorer", EXPLORER_URL)]
    st.markdown("**Rechtsquellen zur Einstufung**")
    for label, url in sources:
        st.markdown(f"- [{label}]({url})")
    st.markdown(f"- [EU KI-VO Explorer (Gesamtübersicht)]({EXPLORER_URL})")


_CORE_ARTICLE_LINKS = [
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
