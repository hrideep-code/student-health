import streamlit as st
import pandas as pd
import plotly.express as px
from data_util import load_data

px.defaults.template = "plotly_white"

st.set_page_config(
    page_title="Overview | Student Health",
    page_icon="🏥",
    layout="wide"
)

df = load_data()

df["check_year"] = df["checkup_parsed"].dt.year
df["class"] = (
    df["class"]
    .fillna("Not Available")
    .astype(str)
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
)

st.title("🏥 Student Health Analysis Dashboard")
st.caption("School Health Check-up Data Analysis")

st.subheader("📊 Dataset Overview")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric(
        "Estimated Age Records",
        f"{(df['dob_source'] == 'Estimated').sum():,}"
    )

with col3:
    st.metric(
        "Valid Records",
        f"{(df['age_status'] == 'Valid').sum():,}"
    )

with col4:
    st.metric("Total Columns", len(df.columns))

st.divider()

st.success("Dataset loaded successfully!")

# CLASS ORDER
class_order = [
    "Playgroup", "Nursery", "LKG", "UKG", "KG"
] + [
    str(i) for i in range(1, 13)
] + [
    "BCOM", "Unclassified", "Not Available"
]

# CHECK-UP YEAR DISTRIBUTION

st.subheader("Check-up Year Distribution")

year_data = df.copy()

year_data["Year"] = year_data["checkup_parsed"].dt.year

year_data = year_data[
    year_data["Year"] >= 1990
]
year_data["Year"] = year_data["Year"].astype(int).astype(str)

year_data = (
    year_data.groupby(["Year", "school"])
    .size()
    .reset_index(name="Records")
)

fig_year = px.bar(
    year_data,
    x="Year",
    y="Records",
    color="school",
    barmode="group",
    text="Records",
    title="Number of Check-ups by Year and School",
    category_orders={"Year": sorted(year_data["Year"].unique())}
)

year_selection = st.plotly_chart(
    fig_year,
    use_container_width=True,
    on_select="rerun",
    selection_mode="points",
    key="year_chart"
)

if year_selection.selection.points:

    selected_year = int(float(year_selection.selection.points[0]["x"]))

    selected_data = df[
        df["checkup_parsed"].dt.year == selected_year
    ]

    st.divider()
    st.subheader(f"Check-up Details – {selected_year}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", f"{len(selected_data):,}")

    col2.metric(
        "Male Students",
        f"{(selected_data['sex'].str.lower() == 'male').sum():,}"
    )

    col3.metric(
        "Female Students",
        f"{(selected_data['sex'].str.lower() == 'female').sum():,}"
    )

    # CLASS-WISE DISTRIBUTION FOR SELECTED YEAR

    st.write("**Class-wise Distribution**")

    class_counts = (
        selected_data.groupby(["class", "school"])
        .size()
        .reset_index(name="Students")
    )

    fig_class_selected = px.bar(
        class_counts,
        x="class",
        y="Students",
        color="school",
        barmode="group",
        text="Students",
        title="Class-wise Distribution by School",
        category_orders={"class": class_order}
    )

    fig_class_selected.update_traces(textposition="inside")

    st.plotly_chart(
        fig_class_selected,
        use_container_width=True
    )

    # FILTER RECORDS

    st.write("**Filter Records**")

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:
        selected_class = st.multiselect(
            "Class",
            sorted(selected_data["class"].dropna().astype(str).unique())
        )

    with filter_col2:
        selected_gender = st.multiselect(
            "Gender",
            sorted(selected_data["sex"].dropna().astype(str).unique())
        )

    with filter_col3:
        selected_age = st.multiselect(
            "Age Group",
            sorted(selected_data["age_group"].dropna().astype(str).unique())
        )

    table_data = selected_data.copy()

    if selected_class:
        table_data = table_data[
            table_data["class"].astype(str).isin(selected_class)
        ]

    if selected_gender:
        table_data = table_data[
            table_data["sex"].astype(str).isin(selected_gender)
        ]

    if selected_age:
        table_data = table_data[
            table_data["age_group"].astype(str).isin(selected_age)
        ]

    # FORMAT DATES FOR DISPLAY ONLY

    table_data["dob"] = table_data["dob_parsed"].dt.strftime("%d-%m-%Y")
    table_data["checkup_date"] = table_data["checkup_parsed"].dt.strftime("%d-%m-%Y")
    table_data["check_year"] = table_data["checkup_parsed"].dt.year

    table_data["class"] = (
        table_data["class"]
        .fillna("Not Available")
        .astype(str)
        .str.strip()
    )

    table_data["class"] = pd.Categorical(
        table_data["class"],
        categories=class_order,
        ordered=True
    )

    table_data = table_data.sort_values(
        by="class"
    )

    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True
    )

# GENDER DISTRIBUTION

gender_data = (
    df.assign(
        Gender=df["sex"].astype(str).str.strip().str.lower().map({
            "female": "Female",
            "male": "Male"
        })
    )
    .dropna(subset=["Gender"])
    .groupby(["Gender", "school"])
    .size()
    .reset_index(name="Students")
)

fig_gender = px.pie(
    gender_data,
    names="Gender",
    values="Students",
    color="Gender",
    facet_col="school",
    hole=0.4,
    color_discrete_map={
        "Female": "#18BE05",
        "Male": "#8B5A2B"
    },
    title="Gender Distribution by School"
)

st.plotly_chart(fig_gender, use_container_width=True)

# OVERALL CLASS DISTRIBUTION

st.divider()
st.subheader("Class Distribution")

class_data = (
    df.groupby(["class", "school"])
    .size()
    .reset_index(name="Students")
)

fig_class = px.bar(
    class_data,
    x="class",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Class Distribution by School",
    category_orders={"class": class_order}
)

fig_class.update_traces(textposition="inside")

st.plotly_chart(fig_class, use_container_width=True)

# AGE GROUP DISTRIBUTION

st.divider()
st.subheader("Age Group Distribution")

age_data = (
    df.groupby(["age_group", "school"], observed=False)
    .size()
    .reset_index(name="Students")
)

fig_age = px.bar(
    age_data,
    x="age_group",
    y="Students",
    color="school",
    barmode="group",
    text="Students",
    title="Age Group Distribution by School"
)

st.plotly_chart(fig_age, use_container_width=True)

st.divider()

with st.expander("View Complete Dataset"):
    st.subheader("Complete Student Health Records")

    complete_data = df.copy()

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:
        complete_class = st.multiselect(
            "Filter by Class",
            sorted(df["class"].dropna().astype(str).unique()),
            key="complete_class"
        )

    with filter_col2:
        complete_gender = st.multiselect(
            "Filter by Gender",
            sorted(df["sex"].dropna().astype(str).unique()),
            key="complete_gender"
        )

    with filter_col3:
        complete_age = st.multiselect(
            "Filter by Age Group",
            sorted(df["age_group"].dropna().astype(str).unique()),
            key="complete_age"
        )

    if complete_class:
        complete_data = complete_data[
            complete_data["class"].astype(str).isin(complete_class)
        ]

    if complete_gender:
        complete_data = complete_data[
            complete_data["sex"].astype(str).isin(complete_gender)
        ]

    if complete_age:
        complete_data = complete_data[
            complete_data["age_group"].astype(str).isin(complete_age)
        ]

    complete_data = complete_data.reset_index(drop=True)

    complete_data["stud_id"] = range(1, len(complete_data) + 1)

    st.dataframe(
        complete_data,
        use_container_width=True,
        height=500,
        hide_index=True
    )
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