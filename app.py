import streamlit as st

st.set_page_config(
    page_title="SmartVitals - Providing Insights into Student Health",
    page_icon="🏥",
    layout="wide"
)

# HEADER
st.title("SmartVitals - Providing Insights into Student Health")
st.write(
    "An integrated platform for analysing and monitoring "
    "student health records across schools."
)

st.divider()

st.subheader("Explore Dashboard")

col1, col2, col3, col4 = st.columns(4)

# OVERVIEW CARD
with col1:
    with st.container(border=True):
        st.subheader("📊 Overview")
        st.write(
            "Explore student demographics, gender distribution, "
            "class distribution and overall health records."
        )
        if st.button("Explore Overview", key="overview", use_container_width=True):
            st.switch_page("pages/1_Overview.py")

# EYESIGHT CARD
with col2:
    with st.container(border=True):
        st.subheader("👁️ Eyesight Analysis")
        st.write(
            "Analyse eyesight records and colour vision "
            "patterns across schools."
        )
        if st.button("Explore Eyesight", key="eyesight", use_container_width=True):
            st.switch_page("pages/2_Eyesight_Analysis.py")

# OTHER HEALTH INDICATORS CARD
with col3:
    with st.container(border=True):
        st.subheader("🩺 Other Health Indicators")
        st.write(
            "Explore blood groups, height, weight, BMI "
            "and weight-status distributions."
        )
        if st.button("Explore Health Data", key="health", use_container_width=True):
            st.switch_page("pages/3_Other_Health_Indicators.py")

with col4:
    with st.container(border=True):
        st.subheader("🤖 AI Health Assist")
        st.write(
            "Ask questions and get AI-powered insights "
            "from student health records."
        )
        if st.button("Explore AI Assist", key="ai", use_container_width=True):
            st.switch_page("pages/4_AI_Health_Assist.py")

st.divider()

st.caption(
    "Student Health Analytics | DPS & DBS"
)