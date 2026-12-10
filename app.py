import streamlit as st
from components.dashboard_cards import show_dashboard_card
st.set_page_config(
    page_title="SmartVitals - Providing Insights into Student Health",
    page_icon="🏥",
    layout="wide"
)

from styles.theme import apply_theme
from components.header import show_header

apply_theme()
show_header(
    "SmartVitals",
    "An integrated platform for analysing and monitoring student health records across schools."
)

st.divider()

st.subheader("Explore Dashboard")

col1, col2, col3, col4 = st.columns(4)

with col1:
    show_dashboard_card(
        "📊 Overview",
        "Explore student demographics, gender distribution, class distribution and overall health records.",
        "Explore Overview",
        "pages/1_Overview.py"
    )

with col2:
    show_dashboard_card(
        "👁️ Eyesight Analysis",
        "Analyse eyesight records and colour vision patterns across schools.",
        "Explore Eyesight",
        "pages/2_Eyesight_Analysis.py"
    )

with col3:
    show_dashboard_card(
        "🩺 Other Health Indicators",
        "Explore blood groups, height, weight, BMI and weight-status distributions.",
        "Explore Health Data",
        "pages/3_Other_Health_Indicators.py"
    )

with col4:
    show_dashboard_card(
        "🤖 AI Health Assist",
        "Ask questions and get AI-powered insights from student health records.",
        "Explore AI Assist",
        "pages/4_AI_Health_Assist.py"
    )

st.divider()

st.caption(
    "Student Health Analytics | DPS & DBS"
)
