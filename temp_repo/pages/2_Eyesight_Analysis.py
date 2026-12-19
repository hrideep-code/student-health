import streamlit as st
import pandas as pd
import plotly.express as px

from components.loading import load_with_spinner

st.set_page_config(
    page_title="Eyesight Analysis | SmartVitals",
    page_icon="👁️",
    layout="wide"
)

from auth import require_auth
require_auth()

from data_util import load_data
from components.header import show_header, show_footer
from components.metric_cards import show_metric_cards
from components.charts import style_chart
from styles.theme import apply_theme

apply_theme()

show_header(
    "Eyesight & Colour Vision Analysis",
    "Compare reported eyesight results and colour vision records across schools."
)

df = load_with_spinner(load_data)

eyesight_columns = {
    "Right Naked Eye": "right_naked_eyesight",
    "Right With Specs": "right_specs_eyesight",
    "Left Naked Eye": "left_naked_eyesight",
    "Left With Specs": "left_spects_eyesight"
}

invalid_values = {
    "not mentioned", "not available", "na", "nan", "<na>"
}

class_order = [
    "Playgroup", "Nursery", "LKG", "UKG"
] + [
    str(i) for i in range(1, 13)
] + [
    "Unclassified", "Not Available"
]

# --------------------------------------------------
# CLEAN EYESIGHT DATA
# --------------------------------------------------

for column in eyesight_columns.values():
    df[column] = df[column].astype("string").str.strip()

df["color_vision"] = (
    df["color_vision"]
    .astype("string")
    .str.strip()
    .str.title()
)

# --------------------------------------------------
# METRIC CALCULATIONS
# --------------------------------------------------

eye_report_count = 0

for column in eyesight_columns.values():

    valid = (
        df[column].notna()
        & (df[column] != "")
        & ~df[column].str.lower().isin(invalid_values)
    )

    eye_report_count += int(valid.sum())

all_eyesight_values = pd.concat(
    [df[column] for column in eyesight_columns.values()],
    ignore_index=True
).dropna().astype(str).str.strip()

valid_eyesight = all_eyesight_values[
    (all_eyesight_values != "")
    & ~all_eyesight_values.str.lower().isin(invalid_values)
]

normal_count = int(
    valid_eyesight.str.replace(" ", "").str.lower().eq("6/6").sum()
)

normal_rate = (
    normal_count / len(valid_eyesight) * 100
    if len(valid_eyesight) > 0 else 0
)

show_metric_cards([
    {
        "label": "Total Students",
        "value": f"{len(df):,}",
        "delta": "Combined records"
    },
    {
        "label": "Eyesight Results Reported",
        "value": f"{eye_report_count:,}",
        "delta": "Across 4 eyesight fields"
    },
    {
        "label": "Normal Eyesight Rate",
        "value": f"{normal_rate:.1f}%",
        "delta": "Of valid reported measurements"
    }
])

st.divider()

# --------------------------------------------------
# EXISTING DISTRIBUTION CHARTS
# --------------------------------------------------

chart1, chart2 = st.columns(2, gap="large")

# EYESIGHT DISTRIBUTION

with chart1:

    st.markdown(
        """
        <div class="analysis-section eyesight-distribution-card">
            <h2>Eyesight Distribution</h2>
            <p>Review reported eyesight values for the left and right eyes.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_eye = st.selectbox(
        "Select eyesight measurement",
        list(eyesight_columns.keys()),
        key="eyesight_measurement"
    )

    column = eyesight_columns[selected_eye]

    eye_data = df[["school", column]].copy()

    eye_data[column] = (
        eye_data[column].astype("string").str.strip()
    )

    eye_data = eye_data[
        eye_data[column].notna()
        & (eye_data[column] != "")
        & ~eye_data[column].str.lower().isin(invalid_values)
    ]

    eye_counts = (
        eye_data.groupby(["school", column])
        .size()
        .reset_index(name="Records")
    )

    if not eye_counts.empty:

        eye_counts["Percentage"] = (
            eye_counts["Records"]
            / eye_counts.groupby("school")["Records"].transform("sum")
            * 100
        )

        fig_eye = px.bar(
            eye_counts,
            x=column,
            y="Percentage",
            color="school",
            barmode="group",
            text=eye_counts["Percentage"].round(1),
            color_discrete_map={
                "DPS": "#159A9C",
                "DBS": "#2878B5"
            },
            labels={
                column: "Eyesight Value",
                "Percentage": "Percentage of Reported Records",
                "school": "School"
            }
        )

        fig_eye.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "%{fullData.name}: %{y:.1f}%<extra></extra>"
            )
        )

        fig_eye.update_layout(
            height=420,
            title=dict(
                text=f"{selected_eye} – DPS vs DBS",
                font=dict(size=17, color="#142D4E"),
                x=0.03
            ),
            yaxis=dict(
                title="Percentage of Reported Records",
                ticksuffix="%",
                rangemode="tozero"
            ),
            xaxis=dict(title="Eyesight Value"),
            bargap=0.25,
            margin=dict(l=20, r=20, t=70, b=50),
            hovermode="closest"
        )

        fig_eye = style_chart(fig_eye, height=420)

        with st.container(key="eyesight_distribution_chart_card"):
            st.plotly_chart(
                fig_eye,
                width="stretch"
            )

    else:
        st.info("No valid eyesight records available.")


# --------------------------------------------------
# COLOUR VISION DISTRIBUTION
# --------------------------------------------------

with chart2:

    st.markdown(
        """
        <div class="analysis-section colour-vision-distribution-card">
            <h2>Colour Vision Distribution</h2>
            <p>Compare colour vision categories by school.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    color_data = df[
        ["school", "color_vision", "sex", "class"]
    ].copy()

    color_data["color_vision"] = (
        color_data["color_vision"]
        .fillna("Not Available")
        .astype(str)
        .str.strip()
    )

    unavailable_mask = (
        color_data["color_vision"].str.lower().isin(invalid_values)
        | (color_data["color_vision"] == "")
    )

    color_data.loc[
        unavailable_mask,
        "color_vision"
    ] = "Not Available"

    for column in ["sex", "class"]:

        color_data[column] = (
            color_data[column]
            .fillna("Not Available")
            .astype(str)
            .str.strip()
        )

        color_data.loc[
            color_data[column].str.lower().isin(invalid_values)
            | (color_data[column] == ""),
            column
        ] = "Not Available"

    color_data["sex"] = color_data["sex"].str.title()

    color_counts = (
        color_data.groupby(["school", "color_vision"])
        .size()
        .reset_index(name="Students")
    )

    color_counts["Percentage"] = (
        color_counts["Students"]
        / color_counts.groupby("school")["Students"].transform("sum")
        * 100
    )

    fig_color = px.bar(
        color_counts,
        x="color_vision",
        y="Percentage",
        color="school",
        barmode="group",
        text=color_counts["Percentage"].round(2),
        color_discrete_map={
            "DPS": "#159A9C",
            "DBS": "#2878B5"
        },
        labels={
            "color_vision": "Colour Vision Category",
            "Percentage": "Percentage of Students",
            "school": "School"
        }
    )

    fig_color.update_traces(
        opacity=1,
        marker=dict(opacity=1),
        texttemplate="%{text:.2f}%",
        textposition="outside",
        marker_line_width=0,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "%{fullData.name}: %{y:.2f}%<extra></extra>"
        )
    )

    fig_color.update_layout(
        height=420,
        title=dict(
            text="Colour Vision Comparison",
            font=dict(size=17, color="#142D4E"),
            x=0.03
        ),
        yaxis=dict(
            title="Percentage of Students",
            ticksuffix="%",
            rangemode="tozero"
        ),
        xaxis=dict(title="Colour Vision Category"),
        bargap=0.25,
        margin=dict(l=20, r=20, t=70, b=50),
        hovermode="closest"
    )

    fig_color = style_chart(fig_color, height=420)

    with st.container(key="eyesight_color_chart_card"):

        color_selection = st.plotly_chart(
            fig_color,
            width="stretch",
            on_select="rerun",
            selection_mode="points",
            key="color_vision_selection"
        )


# --------------------------------------------------
# COLOUR VISION DRILL-DOWN
# --------------------------------------------------

st.markdown(
    """
    <div class="analysis-section color-detail-heading">
        <h2>Selected Category Breakdown</h2>
        <p>Click a bar in the Colour Vision Comparison chart to explore its gender, school and class distribution.</p>
    </div>
    """,
    unsafe_allow_html=True
)

selected_category = None
selected_school = None

if color_selection and color_selection.selection.points:

    selected_point = color_selection.selection.points[-1]

    selected_category = selected_point.get("x")

    curve_number = selected_point.get("curve_number")

    if (
        curve_number is not None
        and int(curve_number) < len(fig_color.data)
    ):
        selected_school = fig_color.data[
            int(curve_number)
        ].name

    if selected_category is not None and selected_school is not None:

        st.session_state["selected_color_category"] = selected_category
        st.session_state["selected_color_school"] = selected_school

if selected_category is None:
    selected_category = st.session_state.get(
        "selected_color_category"
    )

if selected_school is None:
    selected_school = st.session_state.get(
        "selected_color_school"
    )


# --------------------------------------------------
# SELECTED COLOUR VISION DETAILS
# --------------------------------------------------

with st.container(key="color_detail_card"):

    if selected_category is None or selected_school is None:

        st.info(
            "Select a bar from the Colour Vision Comparison chart "
            "to view its detailed breakdown."
        )

    else:

        detail_data = color_data[
            (color_data["color_vision"] == selected_category)
            & (color_data["school"] == selected_school)
        ].copy()

        school_category_total = len(detail_data)

        selected_school_total = len(
            color_data[
                color_data["school"] == selected_school
            ]
        )

        school_share = (
            school_category_total / selected_school_total * 100
            if selected_school_total else 0
        )

        gender_counts = (
            detail_data[
                detail_data["sex"].isin(["Male", "Female"])
            ]
            .groupby("sex")
            .size()
            .reindex(["Male", "Female"], fill_value=0)
            .rename("Students")
            .reset_index()
        )

        class_counts = (
            detail_data.groupby("class")
            .size()
            .rename("Students")
            .reset_index()
        )

        school_counts = (
            color_data[
                color_data["color_vision"] == selected_category
            ]
            .groupby("school")
            .size()
            .rename("Students")
            .reset_index()
        )

        st.markdown("#### Selected Result")

        st.title(selected_category)
        st.caption(f"{selected_school} School")

        kpi1, kpi2, kpi3 = st.columns(3)

        kpi1.metric(
            "Students in Selection",
            f"{school_category_total:,}"
        )

        kpi2.metric(
            "Share of Selected School",
            f"{school_share:.2f}%"
        )

        kpi3.metric(
            "Distinct Classes",
            f"{class_counts.shape[0]:,}"
        )

        st.divider()

        if not class_counts.empty:

            class_counts["_sort"] = class_counts["class"].apply(
                lambda value: (
                    class_order.index(value)
                    if value in class_order
                    else len(class_order)
                )
            )

            class_counts = (
                class_counts.sort_values("_sort")
                .drop(columns="_sort")
            )

        gender_col, school_col, class_col = st.columns(
            3,
            gap="medium"
        )

        # GENDER DISTRIBUTION

        with gender_col:

            st.markdown("#### Gender Distribution")

            gender_total = int(gender_counts["Students"].sum())

            if gender_total > 0:

                fig_gender = px.pie(
                    gender_counts,
                    names="sex",
                    values="Students",
                    hole=0.5,
                    color="sex",
                    color_discrete_map={
                        "Male": "#2878B5",
                        "Female": "#159A9C"
                    },
                    category_orders={
                        "sex": ["Male", "Female"]
                    }
                )

                fig_gender.update_traces(
                    textposition="inside",
                    texttemplate="%{label} (%{value:,})<br>%{percent:.2%}",
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Students: %{value:,}<br>"
                        "Percentage: %{percent:.2%}<extra></extra>"
                    ),
                    marker=dict(
                        line=dict(color="white", width=2)
                    ),
                    textfont=dict(
                        color="white",
                        size=12,
                        family="Inter"
                    )
                )

                fig_gender.update_layout(
                    height=360,
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        y=-0.08,
                        x=0.5,
                        xanchor="center"
                    ),
                    margin=dict(l=5, r=5, t=25, b=45)
                )

                st.plotly_chart(
                    style_chart(fig_gender, height=360),
                    width="stretch"
                )

            else:
                st.info("No Male/Female records available.")

        # SCHOOL COMPARISON

        with school_col:

            st.markdown("#### School Comparison")

            fig_school_detail = px.bar(
                school_counts,
                x="school",
                y="Students",
                color="school",
                text="Students",
                color_discrete_map={
                    "DPS": "#159A9C",
                    "DBS": "#2878B5"
                },
                labels={
                    "school": "School",
                    "Students": "Students"
                }
            )

            fig_school_detail.update_traces(
                textposition="outside",
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Students: %{y:,}<extra></extra>"
                )
            )

            fig_school_detail.update_layout(
                height=360,
                showlegend=False,
                yaxis=dict(
                    title="Students",
                    rangemode="tozero"
                ),
                margin=dict(l=5, r=5, t=25, b=35)
            )

            st.plotly_chart(
                style_chart(fig_school_detail, height=360),
                width="stretch"
            )

        # CLASS DISTRIBUTION

        with class_col:

            st.markdown("#### Class Distribution")

            if not class_counts.empty:

                fig_class_detail = px.bar(
                    class_counts,
                    x="class",
                    y="Students",
                    text="Students",
                    color_discrete_sequence=["#159A9C"],
                    labels={
                        "class": "Class",
                        "Students": "Students"
                    }
                )

                fig_class_detail.update_traces(
                    textposition="outside",
                    hovertemplate=(
                        "<b>Class %{x}</b><br>"
                        "Students: %{y:,}<extra></extra>"
                    )
                )

                fig_class_detail.update_layout(
                    height=360,
                    showlegend=False,
                    xaxis=dict(
                        title="Class",
                        tickangle=-45,
                        categoryorder="array",
                        categoryarray=class_counts["class"].tolist()
                    ),
                    yaxis=dict(
                        title="Students",
                        rangemode="tozero"
                    ),
                    margin=dict(l=5, r=5, t=25, b=65)
                )

                st.plotly_chart(
                    style_chart(fig_class_detail, height=360),
                    width="stretch"
                )

            else:
                st.info("No class data available.")

st.divider()

# --------------------------------------------------
# OVERALL EYESIGHT STATUS DISTRIBUTION
# --------------------------------------------------

st.markdown(
    """
    <div class="analysis-section">
        <h2>Overall Eyesight Status Distribution</h2>
        <p>Normal vs non-normal results across all four eyesight measurements.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# CREATE A LONG DATAFRAME WITH ONE ROW PER VALID MEASUREMENT

eye_detail_data = df[
    ["school", "sex", "class"] + list(eyesight_columns.values())
].copy()

eye_detail_data = eye_detail_data.melt(
    id_vars=["school", "sex", "class"],
    value_vars=list(eyesight_columns.values()),
    var_name="Measurement",
    value_name="Eyesight Value"
)

eye_detail_data["Eyesight Value"] = (
    eye_detail_data["Eyesight Value"]
    .astype("string")
    .str.strip()
)

eye_detail_data = eye_detail_data[
    eye_detail_data["Eyesight Value"].notna()
    & (eye_detail_data["Eyesight Value"] != "")
    & ~eye_detail_data["Eyesight Value"].str.lower().isin(invalid_values)
].copy()

# NORMAL / NON-NORMAL CLASSIFICATION

eye_detail_data["Eyesight Status"] = eye_detail_data[
    "Eyesight Value"
].apply(
    lambda value: (
        "Normal"
        if value.replace(" ", "").lower() == "6/6"
        else "Non-Normal"
    )
)

# CLEAN BREAKDOWN CATEGORIES

for column in ["school", "sex", "class"]:

    eye_detail_data[column] = (
        eye_detail_data[column]
        .fillna("Not Available")
        .astype(str)
        .str.strip()
    )

    eye_detail_data.loc[
        eye_detail_data[column].str.lower().isin(invalid_values)
        | (eye_detail_data[column] == ""),
        column
    ] = "Not Available"

eye_detail_data["sex"] = eye_detail_data["sex"].str.title()

# MAIN INTERACTIVE STATUS CHART

eye_status_counts = (
    eye_detail_data["Eyesight Status"]
    .value_counts()
    .reindex(["Normal", "Non-Normal"], fill_value=0)
    .rename_axis("Eyesight Status")
    .reset_index(name="Records")
)

eye_status_counts["Percentage"] = (
    eye_status_counts["Records"]
    / eye_status_counts["Records"].sum() * 100
    if eye_status_counts["Records"].sum() > 0
    else 0
)

fig_eye_status = px.bar(
    eye_status_counts,
    x="Eyesight Status",
    y="Records",
    color="Eyesight Status",
    text="Percentage",
    color_discrete_map={
        "Normal": "#159A9C",
        "Non-Normal": "#2878B5"
    },
    category_orders={
        "Eyesight Status": ["Normal", "Non-Normal"]
    },
    labels={
        "Eyesight Status": "Eyesight Status",
        "Records": "Measurement Records"
    }
)

fig_eye_status.update_traces(
    texttemplate="%{text:.1f}%",
    textposition="outside",
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Records: %{y:,}<br>"
        "Share: %{text:.2f}%<extra></extra>"
    )
)

fig_eye_status.update_layout(
    height=380,
    title=dict(
        text="Normal vs Non-Normal Eyesight",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    showlegend=False,
    yaxis=dict(
        title="Measurement Records",
        rangemode="tozero"
    ),
    margin=dict(l=20, r=20, t=70, b=30)
)

fig_eye_status = style_chart(fig_eye_status, height=380)

eye_left, eye_center, eye_right = st.columns([1, 2, 1])

with eye_center:

    with st.container(key="overall_eyesight_status_chart_card"):

        eyesight_event = st.plotly_chart(
            fig_eye_status,
            width="stretch",
            on_select="rerun",
            selection_mode="points",
            key="eyesight_status_selection"
        )

# --------------------------------------------------
# OVERALL EYESIGHT STATUS DRILL-DOWN
# --------------------------------------------------

st.markdown(
    """
    <div class="analysis-section">
        <h2>Eyesight Status Breakdown</h2>
        <p>Click Normal or Non-Normal in the chart above to explore its gender, school and class distribution.</p>
    </div>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# IDENTIFY SELECTED STATUS
# --------------------------------------------------

selected_eye_status = None

if eyesight_event and eyesight_event.selection.points:

    selected_point = eyesight_event.selection.points[-1]

    selected_eye_status = selected_point.get("x")

    if selected_eye_status in ["Normal", "Non-Normal"]:

        st.session_state["selected_eye_status"] = selected_eye_status

# RESTORE PREVIOUS SELECTION

if selected_eye_status not in ["Normal", "Non-Normal"]:

    selected_eye_status = st.session_state.get(
        "selected_eye_status"
    )
# --------------------------------------------------
# SELECTED EYESIGHT STATUS DETAILS
# --------------------------------------------------

with st.container(
    key="overall_eyesight_detail_card"
):

    if selected_eye_status not in ["Normal", "Non-Normal"]:

        st.info(
            "Select Normal or Non-Normal from the Overall Eyesight "
            "Status Distribution chart to view its detailed breakdown."
        )

    else:

        status_detail = eye_detail_data[
            eye_detail_data["Eyesight Status"] == selected_eye_status
        ].copy()

        status_total = len(status_detail)

        total_valid_measurements = len(eye_detail_data)

        status_share = (
            status_total / total_valid_measurements * 100
            if total_valid_measurements else 0
        )

        # GENDER COUNTS

        status_gender_counts = (
            status_detail[
                status_detail["sex"].isin(["Male", "Female"])
            ]
            .groupby("sex")
            .size()
            .reindex(["Male", "Female"], fill_value=0)
            .rename("Records")
            .reset_index()
        )

        # SCHOOL COUNTS

        status_school_counts = (
            status_detail.groupby("school")
            .size()
            .rename("Records")
            .reset_index()
        )

        # CLASS COUNTS

        status_class_counts = (
            status_detail.groupby("class")
            .size()
            .rename("Records")
            .reset_index()
        )

        # SELECTED RESULT

        st.markdown("#### Selected Result")

        st.title(selected_eye_status)
        st.caption("Across all four eyesight measurements")

        # SUMMARY METRICS

        kpi1, kpi2, kpi3 = st.columns(3)

        kpi1.metric(
            "Selected Records",
            f"{status_total:,}"
        )

        kpi2.metric(
            "Share of Valid Measurements",
            f"{status_share:.2f}%"
        )

        kpi3.metric(
            "Distinct Classes",
            f"{status_class_counts.shape[0]:,}"
        )

        st.divider()

        # CLASS ORDERING

        if not status_class_counts.empty:

            status_class_counts["_sort"] = (
                status_class_counts["class"].apply(
                    lambda value: (
                        class_order.index(value)
                        if value in class_order
                        else len(class_order)
                    )
                )
            )

            status_class_counts = (
                status_class_counts
                .sort_values("_sort")
                .drop(columns="_sort")
            )

        # THREE CHARTS SIDE BY SIDE

        gender_col, school_col, class_col = st.columns(
            3,
            gap="medium"
        )

        # GENDER DISTRIBUTION

        with gender_col:

            st.markdown("#### Gender Distribution")

            gender_total = int(
                status_gender_counts["Records"].sum()
            )

            if gender_total > 0:

                fig_status_gender = px.pie(
                    status_gender_counts,
                    names="sex",
                    values="Records",
                    hole=0.5,
                    color="sex",
                    color_discrete_map={
                        "Male": "#2878B5",
                        "Female": "#159A9C"
                    },
                    category_orders={
                        "sex": ["Male", "Female"]
                    }
                )

                fig_status_gender.update_traces(
                    textposition="inside",
                    texttemplate="%{label} (%{value:,})<br>%{percent:.1%}",
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Records: %{value:,}<br>"
                        "Percentage: %{percent:.2%}<extra></extra>"
                    ),
                    marker=dict(
                        line=dict(color="white", width=2)
                    ),
                    textfont=dict(
                        color="white",
                        size=12,
                        family="Inter"
                    )
                )

                fig_status_gender.update_layout(
                    height=360,
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        y=-0.08,
                        x=0.5,
                        xanchor="center"
                    ),
                    margin=dict(
                        l=5,
                        r=5,
                        t=25,
                        b=45
                    )
                )

                st.plotly_chart(
                    style_chart(fig_status_gender, height=360),
                    width="stretch"
                )

            else:

                st.info("No Male/Female records available.")

        # SCHOOL COMPARISON

        with school_col:

            st.markdown("#### School Comparison")

            fig_status_school = px.bar(
                status_school_counts,
                x="school",
                y="Records",
                color="school",
                text="Records",
                color_discrete_map={
                    "DPS": "#159A9C",
                    "DBS": "#2878B5"
                },
                labels={
                    "school": "School",
                    "Records": "Measurement Records"
                }
            )

            fig_status_school.update_traces(
                textposition="outside",
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Records: %{y:,}<extra></extra>"
                )
            )

            fig_status_school.update_layout(
                height=360,
                showlegend=False,
                yaxis=dict(
                    title="Measurement Records",
                    rangemode="tozero"
                ),
                margin=dict(
                    l=5,
                    r=5,
                    t=25,
                    b=35
                )
            )

            st.plotly_chart(
                style_chart(fig_status_school, height=360),
                width="stretch"
            )

        # CLASS DISTRIBUTION

        with class_col:

            st.markdown("#### Class Distribution")

            if not status_class_counts.empty:

                fig_status_class = px.bar(
                    status_class_counts,
                    x="class",
                    y="Records",
                    text="Records",
                    color_discrete_sequence=["#159A9C"],
                    labels={
                        "class": "Class",
                        "Records": "Measurement Records"
                    }
                )

                fig_status_class.update_traces(
                    textposition="outside",
                    hovertemplate=(
                        "<b>Class %{x}</b><br>"
                        "Records: %{y:,}<extra></extra>"
                    )
                )

                fig_status_class.update_layout(
                    height=360,
                    showlegend=False,
                    xaxis=dict(
                        title="Class",
                        tickangle=-45,
                        categoryorder="array",
                        categoryarray=status_class_counts["class"].tolist()
                    ),
                    yaxis=dict(
                        title="Measurement Records",
                        rangemode="tozero"
                    ),
                    margin=dict(
                        l=5,
                        r=5,
                        t=25,
                        b=65
                    )
                )

                st.plotly_chart(
                    style_chart(fig_status_class, height=360),
                    width="stretch"
                )

            else:

                st.info("No class data available.")

        # MEASUREMENT-WISE BREAKDOWN

        st.divider()
        st.markdown("#### Measurement-wise Breakdown")

        measurement_counts = (
            status_detail.groupby("Measurement")
            .size()
            .reindex(
                list(eyesight_columns.values()),
                fill_value=0
            )
            .rename("Records")
            .reset_index()
        )

        measurement_names = {
            value: label
            for label, value in eyesight_columns.items()
        }

        measurement_counts["Measurement"] = (
            measurement_counts["Measurement"]
            .map(measurement_names)
        )

        measurement_counts["Percentage"] = (
            measurement_counts["Records"]
            / status_total * 100
            if status_total > 0
            else 0
        )

        fig_measurement = px.bar(
            measurement_counts,
            x="Measurement",
            y="Records",
            text="Records",
            color="Measurement",
            color_discrete_sequence=[
                "#159A9C", "#2878B5", "#42B9A5", "#8B9CC7"
            ],
            labels={
                "Measurement": "Eyesight Measurement",
                "Records": "Measurement Records"
            }
        )

        fig_measurement.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Records: %{y:,}<extra></extra>"
            )
        )

        fig_measurement.update_layout(
            height=380,
            showlegend=False,
            yaxis=dict(
                title="Measurement Records",
                rangemode="tozero"
            ),
            xaxis=dict(title="Measurement"),
            margin=dict(l=20, r=20, t=30, b=50)
        )

        st.plotly_chart(
            style_chart(fig_measurement, height=380),
            width="stretch"
        )

# --------------------------------------------------
# NAVIGATION CARDS
# --------------------------------------------------

nav_left, nav1, nav2, nav3, nav4, nav_right = st.columns(
    [1, 2, 2, 2, 2, 1]
)

with nav1:

    st.page_link(
        "app.py",
        label="Home",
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
        "pages/3_Other_Health_Indicators.py",
        label="Health Indicators",
        icon=":material/medical_services:",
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