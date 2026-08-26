"""
KI-Compliance-Assessment Application

Haupteinstiegspunkt der Streamlit-App.

Architektur:
- app.py: Routing zwischen Seiten (dashboard, wizard, result)
- ui/: Seiten-Module (dashboard.py, wizard.py, result.py)
- logic/: Geschäftslogik (ai_act.py, dsgvo.py, models.py)
- utils/: Hilfsfunktionen (helpers.py)
"""

import streamlit as st
from ui import dashboard, wizard, result
from utils import helpers, legal_sources

# ============================================================================
# SESSION STATE & INITIALIZATION
# ============================================================================

# Initialisiere Session State (wird nur einmal ausgeführt)
helpers.initialize_session_state()


# === HEADER ===
st.set_page_config(
    page_title="KI-System Klassifizierung",
    page_icon="⚖️",
    layout="wide"
    )

legal_sources.render_sidebar()

# ============================================================================
# PAGE ROUTING
# ============================================================================

def navigate(page: str) -> None:
    """
    Navigiert zu einer anderen Seite.
    
    Args:
        page: Name der Seite ("dashboard", "wizard", "result")
    """
    st.session_state.page = page
    st.rerun()


# Rendern der aktuellen Seite
page = st.session_state.page

if page == "dashboard":
    dashboard.show(navigate)

elif page == "wizard":
    wizard.show(navigate)

elif page == "result":
    result.show(navigate)

else:
    st.error(f"Unknown page: {page}")
    if st.button("Zurück zum Dashboard"):
        navigate("dashboard")
