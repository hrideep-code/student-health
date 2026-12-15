import streamlit as st
import pandas as pd
import plotly.express as px
from data_util import load_data
px.defaults.template = "plotly_white"


df = load_data()

eyesight_columns = [
    "right_naked_eyesight",
    "right_specs_eyesight",
    "left_naked_eyesight",
    "left_spects_eyesight"
]

missing_values = [
    "", "not mentioned", "not available",
    "null", "nan", "none"
]

for column in eyesight_columns:
    if column in df.columns:
        df[column] = df[column].astype("string").str.strip()

        df.loc[
            df[column].str.lower().isin(missing_values),
            column
        ] = pd.NA

# EYESIGHT ANALYSIS

st.divider()
st.title("👁️ Eyesight Analysis")

total_students = len(df)

spec_available = (
    df["right_specs_eyesight"].notna() |
    df["left_spects_eyesight"].notna()
)

naked_available = (
    df["right_naked_eyesight"].notna() |
    df["left_naked_eyesight"].notna()
)

spec_records = spec_available.sum()

no_spec_records = (
    ~spec_available & naked_available
).sum()

no_eyesight_records = (
    ~spec_available & ~naked_available
).sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", f"{total_students:,}")
col2.metric("With Spectacles", f"{spec_records:,}")
col3.metric("Without Spectacles", f"{no_spec_records:,}")
col4.metric("No Eyesight Records", f"{no_eyesight_records:,}")

tab_class, tab_gender, tab_overall = st.tabs([
    "Class Analysis",
    "Gender Analysis",
    "Overall Analysis"
])

with tab_overall:

    eyesight_charts = [
        ("right_naked_eyesight", "Right Eye — Without Spectacles"),
        ("right_specs_eyesight", "Right Eye — With Spectacles"),
        ("left_naked_eyesight", "Left Eye — Without Spectacles"),
        ("left_spects_eyesight", "Left Eye — With Spectacles")
    ]

    for column, heading in eyesight_charts:

        st.subheader(heading)

        chart_data = (
            df.dropna(subset=[column])
            .groupby(["school", column])
            .size()
            .reset_index(name="Students")
        )

        if not chart_data.empty:
            fig = px.bar(
                chart_data,
                x=column,
                y="Students",
                color="school",
                barmode="group",
                text="Students",
                title=heading,
                labels={
                    column: "Eyesight Value",
                    "school": "School"
                }
            )

            fig.update_traces(textposition="outside")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(f"No records available for {heading}")

with tab_gender:

    st.divider()
    st.subheader("Eyesight Comparison by Gender")

    gender_charts = [
        ("right_naked_eyesight", "Right Eye Vision by Gender (Without Spectacles)"),
        ("left_naked_eyesight", "Left Eye Vision by Gender (Without Spectacles)"),
        ("right_specs_eyesight", "Right Eye Vision by Gender (With Spectacles)"),
        ("left_spects_eyesight", "Left Eye Vision by Gender (With Spectacles)")
    ]

    for column, heading in gender_charts:

        chart_data = (
            df.dropna(subset=[column, "sex"])
            .groupby(["school", column, "sex"])
            .size()
            .reset_index(name="Students")
        )

        if not chart_data.empty:
            fig = px.bar(
                chart_data,
                x=column,
                y="Students",
                color="sex",
                barmode="group",
                text="Students",
                facet_col="school",
                title=heading,
                labels={
                    column: "Eyesight Value",
                    "sex": "Gender"
                }
            )

            fig.update_traces(textposition="outside")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(f"No records available for {heading}")

# EYESIGHT COMPARISON BY CLASS
with tab_class:

    st.write("LEFT EYE DATA BY SCHOOL")

    st.write(
        df.groupby("school")[
            ["left_naked_eyesight", "left_spects_eyesight"]
        ].count()
    )

    st.divider()
    st.subheader("Eyesight Comparison by Class")

    class_order = (
        ["Playgroup", "Nursery", "LKG", "UKG", "KG"]
        + [str(i) for i in range(1, 13)]
        + ["BCOM", "Unclassified", "Not Available"]
    )

    # PREPARE CLASS DATA
    class_naked = df.melt(
        id_vars=["school", "class"],
        value_vars=[
            "right_naked_eyesight",
            "left_naked_eyesight"
        ],
        var_name="Eye",
        value_name="Eyesight Value"
    )

    class_naked["Eye"] = class_naked["Eye"].map({
        "right_naked_eyesight": "Right Eye",
        "left_naked_eyesight": "Left Eye"
    })

    class_naked["Eyesight Value"] = (
        class_naked["Eyesight Value"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", "", regex=True)
    )

    class_naked["class"] = (
        class_naked["class"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )

    class_naked["class"] = class_naked["class"].replace({
        "nan": "Not Available",
        "": "Not Available"
    })

    # REMOVE MISSING EYESIGHT VALUES
    class_naked = class_naked.dropna(
        subset=["Eyesight Value"]
    )

    # IDENTIFY 6/6 VISION
    is_normal = class_naked["Eyesight Value"].str.contains(
        r"6/6", regex=True, na=False
    )

    # 6/6 COUNTS
    normal_counts = (
        class_naked[is_normal]
        .groupby(["class", "school", "Eye"], observed=True)
        .size()
        .reset_index(name="Students")
    )

    normal_table = normal_counts.pivot_table(
        index=["class", "school"],
        columns="Eye",
        values="Students",
        fill_value=0,
        aggfunc="sum"
    )

    normal_table = normal_table.reindex(
        columns=["Right Eye", "Left Eye"],
        fill_value=0
    ).astype(int)

    # SORT CLASSES
    normal_table = normal_table.reset_index()

    normal_table["class"] = pd.Categorical(
        normal_table["class"],
        categories=class_order,
        ordered=True
    )

    normal_table = (
        normal_table
        .sort_values(["class", "school"])
        .set_index(["class", "school"])
    )

    st.markdown("**Students with 6/6 Vision (Without Spectacles)**")
    st.dataframe(normal_table, use_container_width=True)

    # GRAPH DATA: EXCLUDE 6/6
    class_naked_graph = class_naked[~is_normal]

    class_naked_graph = (
        class_naked_graph.groupby(
            ["school", "class", "Eyesight Value", "Eye"],
            observed=True
        )
        .size()
        .reset_index(name="Students")
    )

    class_naked_graph["class"] = pd.Categorical(
        class_naked_graph["class"],
        categories=class_order,
        ordered=True
    )

    fig_class_naked = px.bar(
        class_naked_graph,
        x="class",
        y="Students",
        color="Eyesight Value",
        facet_col="Eye",
        facet_row="school",
        barmode="group",
        category_orders={
            "class": class_order,
            "Eye": ["Right Eye", "Left Eye"],
            "school": ["DPS", "DBS"]
        },
        title="Class-wise Eyesight (Without Spectacles)"
    )

    fig_class_naked.update_layout(height=750)

    st.plotly_chart(fig_class_naked, use_container_width=True)

    
# CLASS-WISE EYESIGHT WITH SPECTACLES

    st.divider()
    st.subheader("Eyesight Comparison by Class (With Spectacles)")

    class_specs = df.melt(
        id_vars=["school", "class"],
        value_vars=[
            "right_specs_eyesight",
            "left_spects_eyesight"
        ],
        var_name="Eye",
        value_name="Eyesight Value"
    )

    class_specs["Eye"] = class_specs["Eye"].map({
        "right_specs_eyesight": "Right Eye",
        "left_spects_eyesight": "Left Eye"
    })

    class_specs["Eyesight Value"] = (
        class_specs["Eyesight Value"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", "", regex=True)
    )

    class_specs["class"] = (
        class_specs["class"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )

    class_specs["class"] = class_specs["class"].replace({
        "nan": "Not Available",
        "": "Not Available"
    })

    class_specs = class_specs.dropna(
        subset=["Eyesight Value"]
    )

    # IDENTIFY 6/6 AND 6/9 VISION
    is_6_6 = class_specs["Eyesight Value"].str.contains(
        r"6/6", regex=True, na=False
    )

    is_6_9 = class_specs["Eyesight Value"].str.contains(
        r"6/9", regex=True, na=False
    )

    # CREATE VISION TABLES
    def make_vision_table(data):

        counts = (
            data.groupby(
                ["class", "school", "Eye"],
                observed=True
            )
            .size()
            .reset_index(name="Students")
        )

        table = counts.pivot_table(
            index=["class", "school"],
            columns="Eye",
            values="Students",
            fill_value=0,
            aggfunc="sum"
        )

        table = table.reindex(
            columns=["Right Eye", "Left Eye"],
            fill_value=0
        ).astype(int)

        table = table.reset_index()

        table["class"] = pd.Categorical(
            table["class"],
            categories=class_order,
            ordered=True
        )

        return (
            table
            .sort_values(["class", "school"])
            .set_index(["class", "school"])
        )

    normal_table_specs = make_vision_table(
        class_specs[is_6_6]
    )

    vision_6_9_table_specs = make_vision_table(
        class_specs[is_6_9]
    )

    # DISPLAY TABLES
    st.markdown("**Students with 6/6 Vision (With Spectacles)**")
    st.dataframe(normal_table_specs, use_container_width=True)

    st.markdown("**Students with 6/9 Vision (With Spectacles)**")
    st.dataframe(vision_6_9_table_specs, use_container_width=True)

    # GRAPH: EXCLUDE 6/6 AND 6/9
    class_specs_graph = class_specs[~(is_6_6 | is_6_9)]

    class_specs_graph = (
        class_specs_graph.groupby(
            ["school", "class", "Eyesight Value", "Eye"],
            observed=True
        )
        .size()
        .reset_index(name="Students")
    )

    class_specs_graph["class"] = pd.Categorical(
        class_specs_graph["class"],
        categories=class_order,
        ordered=True
    )

    fig_class_specs = px.bar(
        class_specs_graph,
        x="class",
        y="Students",
        color="Eyesight Value",
        facet_col="Eye",
        facet_row="school",
        barmode="group",
        category_orders={
            "class": class_order,
            "Eye": ["Right Eye", "Left Eye"],
            "school": ["DPS", "DBS"]
        },
        title="Class-wise Eyesight (With Spectacles)"
    )

    fig_class_specs.update_layout(height=750)

    st.plotly_chart(fig_class_specs, use_container_width=True)


# NAVIGATION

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