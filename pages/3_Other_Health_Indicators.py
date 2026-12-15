import streamlit as st
import pandas as pd
import plotly.express as px
from data_util import load_data
px.defaults.template = "plotly_white"

df = load_data()

st.divider()
st.subheader("Height & Weight Analysis")

st.title("🩺 Other Health Indicators")
st.caption("Analysis of student health parameters")

height = pd.to_numeric(df["height"], errors="coerce").dropna()
weight = pd.to_numeric(df["weight"], errors="coerce").dropna()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Height Records", f"{len(height):,}")
col2.metric("Average Height", f"{height.mean():.1f} cm")
col3.metric("Weight Records", f"{len(weight):,}")
col4.metric("Average Weight", f"{weight.mean():.1f} kg")

chart1, chart2 = st.columns(2)

with chart1:
    fig_height = px.histogram(
        x=height,
        nbins=20,
        title="Height Distribution",
        labels={"x": "Height (cm)", "y": "Students"}
    )
    st.plotly_chart(fig_height, use_container_width=True)

with chart2:
    fig_weight = px.histogram(
        x=weight,
        nbins=20,
        title="Weight Distribution",
        labels={"x": "Weight (kg)", "y": "Students"}
    )
    st.plotly_chart(fig_weight, use_container_width=True)

st.divider()
st.subheader("Blood Group Distribution")

blood_data = (
    df["blood_group_id"]
    .dropna()
    .astype(str)
    .str.strip()
    .replace("", pd.NA)
    .dropna()
    .value_counts()
    .reset_index()
)

blood_data.columns = ["Blood Group", "Students"]

fig_blood = px.pie(
    blood_data,
    names="Blood Group",
    values="Students",
    hole=0.4,
    title="Student Distribution by Blood Group"
)

st.plotly_chart(fig_blood, use_container_width=True)

st.divider()
st.subheader("Student Hygiene Distribution")

hygiene_data = (
    df["hygiene"]
    .fillna("Not Recorded")
    .astype(str)
    .str.strip()
    .str.title()
    .replace("", "Not Recorded")
    .value_counts()
    .reset_index()
)

hygiene_data.columns = ["Hygiene Status", "Students"]
hygiene_data = hygiene_data.sort_values(
    by="Hygiene Status",
    key=lambda x: x.eq("Not Recorded")
)

fig_hygiene = px.bar(
    hygiene_data,
    x="Hygiene Status",
    y="Students",
    text="Students",
    title="Student Distribution by Hygiene Status"
)

st.plotly_chart(fig_hygiene, use_container_width=True)

st.divider()
st.subheader("Colour Vision Distribution")

colour_data = (
    df["color_vision"]
    .fillna("Not Recorded")
    .astype(str)
    .str.strip()
    .replace("", "Not Recorded")
    .value_counts()
    .reset_index()
)

colour_data.columns = ["Colour Vision", "Students"]
colour_data = colour_data.sort_values(
    by="Colour Vision",
    key=lambda x: x.eq("Not Recorded")
)

fig_colour = px.bar(
    colour_data,
    x="Colour Vision",
    y="Students",
    text="Students",
    title="Student Distribution by Colour Vision"
)

st.plotly_chart(fig_colour, use_container_width=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Family Doctor Availability")

    doctor_data = (
        df["family_doc_status"]
        .fillna("Not Recorded")
        .astype(str)
        .str.strip()
        .replace("", "Not Recorded")
    )

    doctor_summary = pd.Series({
        "Family Doctor Recorded": (doctor_data != "Not Recorded").sum(),
        "No Family Doctor Recorded": (doctor_data == "Not Recorded").sum()
    }).reset_index()

    doctor_summary.columns = ["Status", "Students"]

    fig_doctor = px.pie(
        doctor_summary,
        names="Status",
        values="Students",
        hole=0.4,
        title="Students with Family Doctor Information"
    )

    fig_doctor.update_traces(
        textinfo="none",
        texttemplate="%{label} (%{value})",
        insidetextorientation="horizontal"
    )

    st.plotly_chart(fig_doctor, use_container_width=True)

with col2:
    st.subheader("Medical History Availability")

    history_data = (
        df["history"]
        .fillna("Not Recorded")
        .astype(str)
        .str.strip()
        .replace("", "Not Recorded")
    )

    history_summary = pd.Series({
        "Medical History Recorded": (history_data != "Not Recorded").sum(),
        "No Medical History Recorded": (history_data == "Not Recorded").sum()
    }).reset_index()

    history_summary.columns = ["Status", "Students"]

    fig_history = px.pie(
        history_summary,
        names="Status",
        values="Students",
        hole=0.4,
        title="Medical History Information"
    )

    fig_history.update_traces(
        textinfo="none",
        texttemplate="%{label} (%{value})",
        insidetextorientation="horizontal"
    )

    st.plotly_chart(fig_history, use_container_width=True)

st.markdown("### Go to:")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.page_link("app.py", label="Overview", icon="🏠")

with col2:
    st.page_link("pages/eyesight_analysis.py", label="Eyesight Analysis", icon="👁️")

with col3:
    st.page_link("pages/other_health_indicators.py", label="Other Health Indicators", icon="🩺")

with col4:
    st.page_link("pages/AI_health_assist.py", label="AI Health Assist", icon="🤖")