import streamlit as st
import pandas as pd
import plotly.express as px

from data_util import load_data

st.title("Health Data Overview")

df = load_data()
# Standardise colour vision labels
df["color_vision"] = (
    df["color_vision"]
    .astype("string")
    .str.strip()
    .str.title()
)
st.success("Datasets loaded successfully!")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Records", len(df))

with col2:
    st.metric("Total Columns", len(df.columns))

with col3:
    st.metric("Schools", df["school"].nunique())

st.subheader("Gender Distribution by School")

gender_counts = (
    df.groupby(["school", "sex"])
    .size()
    .reset_index(name="Students")
)

fig_gender = px.bar(
    gender_counts,
    x="school",
    y="Students",
    color="sex",
    barmode="group",
    text="Students",
    title="Gender Distribution"
)

st.plotly_chart(fig_gender, width="stretch")

st.subheader("Class Distribution by School")

class_counts = (
    df.groupby(["school", "class"])
    .size()
    .reset_index(name="Students")
)

fig_class = px.bar(
    class_counts,
    x="class",
    y="Students",
    color="school",
    barmode="group",
    title="Student Distribution Across Classes"
)

st.plotly_chart(fig_class, width="stretch")

st.subheader("Complete Student Dataset")

# Prepare filter options
filter_columns = ["school", "class", "sex", "color_vision"]

col1, col2, col3, col4 = st.columns(4)

filter_selections = {}

for col, column_name in zip(
    [col1, col2, col3, col4],
    filter_columns
):
    options = sorted(
        df[column_name].fillna("Not Available").astype(str).unique()
    )

    with col:
        filter_selections[column_name] = st.multiselect(
            column_name.replace("_", " ").title(),
            options,
            default=options,
            key=f"filter_{column_name}"
        )
# Apply filters
filtered_df = df.copy()

for column_name, selected_values in filter_selections.items():

    if selected_values:
        filtered_df = filtered_df[
            filtered_df[column_name]
            .fillna("Not Available")
            .astype(str)
            .isin(selected_values)
        ]

st.write(f"Showing {len(filtered_df):,} of {len(df):,} records")

st.dataframe(
    filtered_df,
    width="stretch",
    height=600,
    hide_index=True
)


st.write("Go to:")

nav1, nav2, nav3 = st.columns(3)

with nav1:
    st.page_link("app.py", label="Home", icon="🏠")

with nav2:
    st.page_link("pages/2_Eyesight_Analysis.py", label="Eyesight Analysis", icon="👁️")

with nav3:
    st.page_link("pages/3_Other_Health_Indicators.py", label="Other Health Indicators", icon="🩺")