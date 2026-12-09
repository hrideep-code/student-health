import streamlit as st
import pandas as pd
import plotly.express as px

from data_util import load_data

st.title("Eyesight & Colour Vision Analysis")

df = load_data()

st.subheader("Eyesight Distribution by School")

eyesight_columns = {
    "Right Naked Eye": "right_naked_eyesight",
    "Right With Specs": "right_specs_eyesight",
    "Left Naked Eye": "left_naked_eyesight",
    "Left With Specs": "left_spects_eyesight"
}

selected_eye = st.selectbox(
    "Select Eyesight",
    list(eyesight_columns.keys())
)

column = eyesight_columns[selected_eye]

eye_data = df[["school", column]].copy()

eye_data[column] = eye_data[column].astype("string").str.strip()

eye_data = eye_data[
    eye_data[column].notna() &
    (eye_data[column].str.lower() != "not mentioned")
]

eye_counts = (
    eye_data.groupby(["school", column])
    .size()
    .reset_index(name="Records")
)

eye_counts["Percentage"] = (
    eye_counts["Records"] /
    eye_counts.groupby("school")["Records"].transform("sum")
) * 100

fig_eye = px.bar(
    eye_counts,
    x=column,
    y="Percentage",
    color="school",
    barmode="group",
    text=eye_counts["Percentage"].round(2),
    labels={
        column: "Eyesight Value",
        "Percentage": "Percentage of Reported Records",
        "school": "School"
    },
    title=f"{selected_eye} – DPS vs DBS"
)

fig_eye.update_traces(texttemplate="%{text}%", textposition="outside")
fig_eye.update_layout(yaxis_ticksuffix="%")

st.plotly_chart(fig_eye, width="stretch")

st.subheader("Colour Vision Distribution by School")

color_counts = (
    df.groupby(["school", "color_vision"])
    .size()
    .reset_index(name="Students")
)

color_counts["Percentage"] = (
    color_counts["Students"] /
    color_counts.groupby("school")["Students"].transform("sum")
) * 100

fig_color = px.bar(
    color_counts,
    x="color_vision",
    y="Percentage",
    color="school",
    barmode="group",
    text=color_counts["Percentage"].round(2),
    labels={
        "color_vision": "Colour Vision",
        "Percentage": "Percentage of Students",
        "school": "School"
    },
    title="Colour Vision Comparison: DPS vs DBS"
)

fig_color.update_traces(
    texttemplate="%{text}%",
    textposition="outside"
)

fig_color.update_layout(
    yaxis_ticksuffix="%",
    xaxis_title="Colour Vision Category",
    yaxis_title="Percentage of Students"
)

st.plotly_chart(fig_color, width="stretch")

st.write("Go to:")

nav1, nav2, nav3 = st.columns(3)

with nav1:
    st.page_link("app.py", label="Home", icon="🏠")

with nav2:
    st.page_link("pages/1_Overview.py", label="Overview", icon="📊")

with nav3:
    st.page_link("pages/3_Other_Health_Indicators.py", label="Other Health Indicators", icon="🩺")