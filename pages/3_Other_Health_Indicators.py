import streamlit as st
import pandas as pd
import plotly.express as px

from data_util import load_data

st.title("Other Health Indicators")

df = load_data()

# Prepare summary counts
blood_recorded = df["blood_group"].notna() & (
    df["blood_group"].astype(str).str.strip().str.lower()
    .ne("not mentioned")
) & (
    df["blood_group"].astype(str).str.strip().str.lower()
    .ne("na")
)

height_recorded = pd.to_numeric(
    df["height"], errors="coerce"
).notna()

weight_recorded = pd.to_numeric(
    df["weight"], errors="coerce"
).notna()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Blood Group Records", f"{blood_recorded.sum():,}")

with col2:
    st.metric("Height Records", f"{height_recorded.sum():,}")

with col3:
    st.metric("Weight Records", f"{weight_recorded.sum():,}")

st.success("Datasets loaded successfully!")
st.subheader("Blood Group Distribution by School")

blood_counts = (
    df.groupby(["school", "blood_group"])
    .size()
    .reset_index(name="Students")
)

fig_blood = px.bar(
    blood_counts,
    x="blood_group",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Blood Group Distribution"
)

st.plotly_chart(fig_blood, width="stretch")

st.subheader("Body Mass Index data by School")

# Clean weight status values
df["bmi_catagory"] = (
    df["bmi_catagory"]
    .astype("string")
    .str.strip()
    .str.title()
)

# Exclude unavailable values
bmi_df = df[
    ~df["bmi_catagory"].isin(["Na", "Not Available", "Not Mentioned"])
    & df["bmi_catagory"].notna()
]

weight_counts = (
    bmi_df.groupby(["school", "bmi_catagory"])
    .size()
    .reset_index(name="Students")
)

fig_weight = px.bar(
    weight_counts,
    x="school",
    y="Students",
    color="bmi_catagory",
    barmode="group",
    text="Students",
    title="Body Mass Index data",
    color_discrete_map={
        "Healthy": "#006C34",
        "Overweight": "#E9C916",
        "Underweight": "#C92727"
    }
)

st.plotly_chart(fig_weight, width="stretch")

st.subheader("Height Distribution by Gender")

height_df = df.copy()
height_df["height"] = pd.to_numeric(height_df["height"], errors="coerce")

height_gender = (
    height_df.groupby(["sex", "school"])["height"]
    .count()
    .reset_index(name="Students")
)

fig_height_gender = px.bar(
    height_gender,
    x="sex",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Height Records by Gender and School"
)

st.plotly_chart(fig_height_gender, width="stretch")

st.subheader("Weight Distribution by Gender")

weight_df = df.copy()
weight_df["weight"] = pd.to_numeric(weight_df["weight"], errors="coerce")

weight_gender = (
    weight_df.groupby(["sex", "school"])["weight"]
    .count()
    .reset_index(name="Students")
)

fig_weight_gender = px.bar(
    weight_gender,
    x="sex",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Weight Records by Gender and School"
)

st.plotly_chart(fig_weight_gender, width="stretch")

st.subheader("Height Records by Class")

height_class = (
    height_df.groupby(["class", "school"])["height"]
    .count()
    .reset_index(name="Students")
)

fig_height_class = px.bar(
    height_class,
    x="class",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Height Records Across Classes"
)

st.plotly_chart(fig_height_class, width="stretch")

st.subheader("Weight Records by Class")

weight_class = (
    weight_df.groupby(["class", "school"])["weight"]
    .count()
    .reset_index(name="Students")
)

fig_weight_class = px.bar(
    weight_class,
    x="class",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Weight Records Across Classes"
)

st.plotly_chart(fig_weight_class, width="stretch")

st.write("Go to:")

nav1, nav2, nav3 = st.columns(3)

with nav1:
    st.page_link("app.py", label="Home", icon="🏠")

with nav2:
    st.page_link("pages/1_Overview.py", label="Overview", icon="📊")

with nav3:
    st.page_link("pages/2_Eyesight_Analysis.py", label="Eyesight Analysis", icon="👁️")