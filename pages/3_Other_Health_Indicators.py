import streamlit as st
import pandas as pd
import plotly.express as px
from auth import require_auth

require_auth()

st.set_page_config(
    page_title="Health Indicators | SmartVitals",
    page_icon="🩺",
    layout="wide"
)

from data_util import load_data
from components.header import show_header, show_footer
from components.metric_cards import show_metric_cards
from components.charts import style_chart
from components.loading import load_with_spinner
from styles.theme import apply_theme

apply_theme()
show_header(
    "Other Health Indicators",
    "Review blood groups, BMI categories, height and weight records across schools."
)

df = load_with_spinner(load_data)

blood_text = df["blood_group"].astype("string").str.strip().str.lower()
blood_recorded = df["blood_group"].notna() & ~blood_text.isin(
    ["not mentioned", "not available", "na", "nan", "<na>"]
)
height_recorded = pd.to_numeric(df["height"], errors="coerce").notna()
weight_recorded = pd.to_numeric(df["weight"], errors="coerce").notna()

show_metric_cards([
    {
        "label": "Blood Group Records",
        "value": f"{int(blood_recorded.sum()):,}",
        "delta": "Valid reported values"
    },
    {
        "label": "Height Records",
        "value": f"{int(height_recorded.sum()):,}",
        "delta": "Available measurements"
    },
    {
        "label": "Weight Records",
        "value": f"{int(weight_recorded.sum()):,}",
        "delta": "Available measurements"
    }
])

st.divider()

school_palette = {
    "DPS": "#159A9C",
    "DBS": "#2878B5"
}

blood_df = df[blood_recorded].copy()
blood_counts = (
    blood_df.groupby(["school", "blood_group"], dropna=False)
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
    color_discrete_map=school_palette,
    labels={
        "blood_group": "Blood Group",
        "Students": "Number of Students",
        "school": "School"
    }
)
fig_blood.update_traces(
    textposition="outside",
    marker_line_width=0,
    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,} students<extra></extra>"
)
fig_blood.update_layout(
    height=390,
    title=dict(
        text="Blood Group Distribution",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    xaxis=dict(title="Blood Group"),
    yaxis=dict(title="Number of Students", rangemode="tozero"),
    bargap=0.25,
    margin=dict(l=20, r=20, t=70, b=45),
    hovermode="x unified"
)
fig_blood = style_chart(fig_blood, height=390)

df["bmi_catagory"] = (
    df["bmi_catagory"]
    .astype("string")
    .str.strip()
    .str.title()
)
invalid_bmi = {
    "Na", "Nan", "<Na>", "Not Available", "Not Mentioned"
}
bmi_df = df[
    df["bmi_catagory"].notna()
    & ~df["bmi_catagory"].isin(invalid_bmi)
].copy()

bmi_counts = (
    bmi_df.groupby(["school", "bmi_catagory"], dropna=False)
    .size()
    .reset_index(name="Students")
)

fig_bmi = px.bar(
    bmi_counts,
    x="school",
    y="Students",
    color="bmi_catagory",
    barmode="group",
    text="Students",
    color_discrete_map={
        "Healthy": "#159A9C",
        "Overweight": "#E9C46A",
        "Underweight": "#2878B5",
        "Obese": "#C95D63"
    },
    labels={
        "school": "School",
        "bmi_catagory": "BMI Category",
        "Students": "Number of Students"
    }
)
fig_bmi.update_traces(
    textposition="outside",
    marker_line_width=0,
    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,} students<extra></extra>"
)
fig_bmi.update_layout(
    height=390,
    title=dict(
        text="BMI Category Distribution",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    xaxis=dict(title="School"),
    yaxis=dict(title="Number of Students", rangemode="tozero"),
    legend=dict(
        title_text="BMI Category",
        orientation="v",
        yanchor="middle",
        y=0.5,
        xanchor="left",
        x=1.02,
        font=dict(size=11, color="#173C50"),
        bgcolor="rgba(255,255,255,0)"
    ),
    bargap=0.25,
    margin=dict(l=20, r=150, t=70, b=45),
    hovermode="x unified"
)
fig_bmi = style_chart(fig_bmi, height=390)

st.markdown(
    "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Blood Group and BMI</h2>",
    unsafe_allow_html=True
)
st.caption("Distribution of categorical health indicators by school.")

chart1, chart2 = st.columns(2, gap="large")
with chart1:
    with st.container(key="health_blood_chart_card"):
        st.plotly_chart(fig_blood, width="stretch")
with chart2:
    with st.container(key="health_bmi_chart_card"):
        st.plotly_chart(fig_bmi, width="stretch")

height_df = df.copy()
height_df["height"] = pd.to_numeric(height_df["height"], errors="coerce")
weight_df = df.copy()
weight_df["weight"] = pd.to_numeric(weight_df["weight"], errors="coerce")

height_gender = (
    height_df.dropna(subset=["height"])
    .groupby(["sex", "school"])
    .size()
    .reset_index(name="Students")
)
weight_gender = (
    weight_df.dropna(subset=["weight"])
    .groupby(["sex", "school"])
    .size()
    .reset_index(name="Students")
)

def build_count_chart(data, x_column, title, y_title, palette):
    fig = px.bar(
        data,
        x=x_column,
        y="Students",
        color="school",
        barmode="group",
        text="Students",
        color_discrete_map=palette,
        labels={
            x_column: "Category",
            "Students": y_title,
            "school": "School"
        }
    )
    fig.update_traces(
        textposition="outside",
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,} students<extra></extra>"
    )
    fig.update_layout(
        height=390,
        title=dict(
            text=title,
            font=dict(size=17, color="#142D4E"),
            x=0.03
        ),
        xaxis=dict(title="Gender" if x_column == "sex" else "Class"),
        yaxis=dict(title=y_title, rangemode="tozero"),
        bargap=0.25,
        margin=dict(l=20, r=20, t=70, b=45),
        hovermode="x unified"
    )
    return style_chart(fig, height=390)

st.markdown(
    "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Height and Weight by Gender</h2>",
    unsafe_allow_html=True
)
st.caption("Number of valid height and weight measurements for each gender.")

gender_chart1, gender_chart2 = st.columns(2, gap="large")
with gender_chart1:
    fig_height_gender = build_count_chart(
        height_gender,
        "sex",
        "Height Records by Gender",
        "Number of Recorded Values",
        school_palette
    )
    with st.container(key="health_height_gender_card"):
        st.plotly_chart(fig_height_gender, width="stretch")

with gender_chart2:
    fig_weight_gender = build_count_chart(
        weight_gender,
        "sex",
        "Weight Records by Gender",
        "Number of Recorded Values",
        school_palette
    )
    with st.container(key="health_weight_gender_card"):
        st.plotly_chart(fig_weight_gender, width="stretch")

height_class = (
    height_df.dropna(subset=["height"])
    .groupby(["class", "school"])
    .size()
    .reset_index(name="Students")
)
weight_class = (
    weight_df.dropna(subset=["weight"])
    .groupby(["class", "school"])
    .size()
    .reset_index(name="Students")
)

available_classes = sorted(
    set(height_class["class"].dropna()).union(set(weight_class["class"].dropna())),
    key=lambda value: (
        0 if str(value).isdigit() else 1,
        int(value) if str(value).isdigit() else str(value)
    )
)

for data in [height_class, weight_class]:
    data["class"] = pd.Categorical(
        data["class"],
        categories=available_classes,
        ordered=True
    )

st.markdown(
    "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Height and Weight by Class</h2>",
    unsafe_allow_html=True
)
st.caption("Number of valid height and weight measurements across class levels.")

class_chart1, class_chart2 = st.columns(2, gap="large")
with class_chart1:
    fig_height_class = build_count_chart(
        height_class,
        "class",
        "Height Records Across Classes",
        "Number of Recorded Values",
        school_palette
    )
    fig_height_class.update_layout(
        xaxis=dict(title="Class", categoryorder="array", categoryarray=available_classes)
    )
    with st.container(key="health_height_class_card"):
        st.plotly_chart(fig_height_class, width="stretch")

with class_chart2:
    fig_weight_class = build_count_chart(
        weight_class,
        "class",
        "Weight Records Across Classes",
        "Number of Recorded Values",
        school_palette
    )
    fig_weight_class.update_layout(
        xaxis=dict(title="Class", categoryorder="array", categoryarray=available_classes)
    )
    with st.container(key="health_weight_class_card"):
        st.plotly_chart(fig_weight_class, width="stretch")

st.divider()
nav_left, nav1, nav2, nav3, nav4, nav_right = st.columns([1, 2, 2, 2, 2, 1])

with nav1:
    st.page_link(
        "app.py",
        label="Back to Home",
        icon=":material/home:",
        use_container_width=True
    )

with nav2:
    st.page_link(
        "pages/1_Overview.py",
        label="Overview",
        icon=":material/analytics:",
        use_container_width=True
    )

with nav3:
    st.page_link(
        "pages/2_Eyesight_Analysis.py",
        label="Eyesight Analysis",
        icon=":material/visibility:",
        use_container_width=True
    )

with nav4:
    st.page_link(
        "pages/4_AI_Health_Assist.py",
        label="AI Health Assist",
        icon=":material/psychology:",
        use_container_width=True
    )

show_footer()