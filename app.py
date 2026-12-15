from turtle import color

import streamlit as st
from components.dashboard_cards import show_dashboard_card
from auth import require_auth

require_auth()
st.set_page_config(
    page_title="SmartVitals - Providing Insights into Student Health",
    page_icon="🏥",
    layout="wide"
)

from styles.theme import apply_theme
from components.header import show_header

apply_theme()

show_header(
    "Health Data Overview",
    "Monitor student demographics and explore school-wise health records."
)

st.divider()

col1, col2, col3, col4 = st.columns(4)

with col1:
    show_dashboard_card(
        ":material/analytics: Overview",
        "Explore student demographics, gender distribution, class distribution and overall health records.",
        "Explore Overview",
        "pages/1_Overview.py"
    )

with col2:
    show_dashboard_card(
        ":material/visibility: Eyesight Analysis",
        "Analyse eyesight records and colour vision patterns across schools.",
        "Explore Eyesight",
        "pages/2_Eyesight_Analysis.py"
    )

with col3:
    show_dashboard_card(
        ":material/medical_services: Other Health Indicators",
        "Explore blood groups, height, weight, BMI and weight-status distributions.",
        "Explore Health Data",
        "pages/3_Other_Health_Indicators.py"
    )

with col4:
    show_dashboard_card(
        ":material/smart_toy: AI Health Assist",
        "Ask questions and get AI-powered insights from student health records.",
        "Explore AI Assist",
        "pages/4_AI_Health_Assist.py"
    )

st.divider()

st.markdown(
    """
    <p style="color: #173C50; text-align: center; font-weight: 600;">
        Student Health Analytics | DPS & DBS
    </p>
    """,
    unsafe_allow_html=True
)