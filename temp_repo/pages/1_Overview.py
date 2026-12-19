import streamlit as st
import pandas as pd
import plotly.express as px
from auth import require_auth
from components.loading import load_with_spinner

require_auth()

st.set_page_config(
    page_title="Overview | SmartVitals",
    page_icon="📊",
    layout="wide"
)

from components.header import show_header, show_footer
from components.metric_cards import show_metric_cards
from components.charts import style_chart
from styles.theme import apply_theme

from data_util import load_data, save_edited_data

apply_theme()

show_header(
    "Health Data Overview",
    "<span style='color:#FFFFFF !important;'>Monitor student demographics and explore school-wise health records.</span>"
)

df = load_with_spinner(load_data)

# Standardise colour vision labels
df["color_vision"] = (
    df["color_vision"]
    .astype("string")
    .str.strip()
    .str.title()
)

show_metric_cards([
    {
        "label": "Total Records",
        "value": f"{len(df):,}",
        "delta": "Combined dataset"
    },
    {
        "label": "Total Columns",
        "value": len(df.columns),
        "delta": "Standardized fields"
    },
    {
        "label": "Schools",
        "value": df["school"].nunique(),
        "delta": "Participating schools"
    },
    {
        "label": "Data Availability",
        "value": f"{(df.notna().sum().sum() / df.size * 100):.1f}%",
        "delta": "Across all fields"
    }
])

summary1, summary2 = st.columns(2, gap="medium")

valid_check_years = pd.to_numeric(df["check_year"], errors="coerce").dropna()
latest_year = int(valid_check_years.max()) if not valid_check_years.empty else None

school_record_counts = df["school"].value_counts()
top_school = (
    school_record_counts.index[0]
    if not school_record_counts.empty
    else "Not Available"
)
top_school_records = (
    int(school_record_counts.iloc[0])
    if not school_record_counts.empty
    else 0
)

with summary1:
    st.metric(
        "Latest Data Year",
        str(latest_year) if latest_year is not None else "Not Available"
    )

with summary2:
    st.metric(
        "Largest School Dataset",
        top_school,
        f"{top_school_records:,} records"
    )

st.divider()

st.markdown(
    "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Student Demographics</h2>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='color:#FFFFFF !important; font-size:14px;'>Explore the distribution of students across schools, gender and classes.</p>",
    unsafe_allow_html=True
)

# YEAR-WISE DATA COLLECTION
collection_years = (
    pd.to_numeric(df["check_year"], errors="coerce")
    .dropna()
    .astype(int)
)

first_year = int(collection_years.min()) if not collection_years.empty else 1998
last_year = 2026
all_years = list(range(first_year, last_year + 1))

year_counts = (
    df.assign(
        check_year=pd.to_numeric(df["check_year"], errors="coerce")
    )
    .dropna(subset=["check_year"])
    .groupby(["check_year", "school"])
    .size()
    .reset_index(name="Records")
)
year_counts["check_year"] = year_counts["check_year"].astype(int)
year_counts = (
    year_counts.set_index(["check_year", "school"])
    .reindex(
        pd.MultiIndex.from_product(
            [all_years, sorted(df["school"].dropna().unique())],
            names=["check_year", "school"]
        ),
        fill_value=0
    )
    .reset_index()
)

fig_year = px.bar(
    year_counts,
    x="check_year",
    y="Records",
    color="school",
    barmode="group",
    color_discrete_map={
        "DPS": "#159A9C",
        "DBS": "#2878B5"
    }
)
fig_year.update_traces(
    marker_line_width=0,
    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,} records<extra></extra>"
)
fig_year.update_layout(
    height=380,
    title=dict(
        text="Year-wise Data Collection",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    xaxis=dict(
        title="Collection Year",
        tickmode="array",
        tickvals=[
            year for year in all_years
            if year == first_year
            or year == last_year
            or (year - first_year) % 2 == 0
        ],
        ticktext=[
            str(year) for year in all_years
            if year == first_year
            or year == last_year
            or (year - first_year) % 2 == 0
        ],
        tickangle=-45
    ),
    yaxis=dict(
        title="Number of Records",
        rangemode="tozero"
    ),
    legend_title_text="School",
    bargap=0.18,
    margin=dict(l=20, r=20, t=70, b=70),
    uniformtext_minsize=8,
    uniformtext_mode="hide",
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor="white",
        bordercolor="#CBD5E1",
        font=dict(color="#334155", size=12)
    )
)
fig_year = style_chart(fig_year, height=380)

with st.container(key="overview_year_collection_card"):
    st.plotly_chart(fig_year, width="stretch")

# YEAR-WISE HEALTH CHECK-UP TREND

trend_data = (
    year_counts.groupby("check_year", as_index=False)["Records"]
    .sum()
)

fig_trend = px.line(
    trend_data,
    x="check_year",
    y="Records",
    markers=True,
    color_discrete_sequence=["#159A9C"]
)

fig_trend.update_traces(
    line=dict(width=3),
    marker=dict(size=8),
    hovertemplate="<b>Year %{x}</b><br>%{y:,} health check-ups<extra></extra>"
)

fig_trend.update_layout(
    height=380,
    title=dict(
        text="Year-wise Health Check-up Trend",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    xaxis_title="Check-up Year",
    yaxis_title="Number of Health Check-ups",
    yaxis=dict(rangemode="tozero"),
    margin=dict(l=20, r=20, t=70, b=50),
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor="white",
        bordercolor="#CBD5E1",
        font=dict(color="#334155", size=12)
    )
)

fig_trend = style_chart(fig_trend, height=380)

# MONTHLY HEALTH CHECK-UP DISTRIBUTION

checkup_dates = pd.to_datetime(
    df["checkup_date"],
    dayfirst=True,
    errors="coerce"
)

month_counts = (
    checkup_dates.dt.month
    .value_counts()
    .reindex(range(1, 13), fill_value=0)
    .rename_axis("Month")
    .reset_index(name="Records")
)

month_names = {
    1: "January", 2: "February", 3: "March",
    4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September",
    10: "October", 11: "November", 12: "December"
}

month_counts["Month"] = month_counts["Month"].map(month_names)

fig_month = px.bar(
    month_counts,
    x="Month",
    y="Records",
    text="Records",
    color_discrete_sequence=["#2878B5"],
    category_orders={"Month": list(month_names.values())}
)

fig_month.update_traces(
    textposition="outside",
    marker_line_width=0,
    hovertemplate="<b>%{x}</b><br>%{y:,} check-ups<extra></extra>"
)

fig_month.update_layout(
    height=380,
    title=dict(
        text="Monthly Health Check-up Distribution",
        font=dict(size=17, color="#142D4E"),
        x=0.03
    ),
    xaxis_title="Month",
    yaxis_title="Number of Check-ups",
    yaxis=dict(rangemode="tozero"),
    margin=dict(l=20, r=20, t=70, b=50),
    hovermode="x unified"
)

fig_month = style_chart(fig_month, height=380)

# DISPLAY BOTH GRAPHS SIDE BY SIDE

col1, col2 = st.columns(2, gap="small")

with col1:
    with st.container(key="overview_trend_card"):
        st.plotly_chart(fig_trend, width="stretch")

with col2:
    with st.container(key="overview_month_card"):
        st.plotly_chart(fig_month, width="stretch")

st.write("")

chart1, chart2 = st.columns(2, gap="small")

gender_counts = (
    df.groupby(["school", "sex"])
    .size()
    .reset_index(name="Students")
)

# GENDER DISTRIBUTION
with chart1:

    fig_gender = px.bar(
        gender_counts,
        x="school",
        y="Students",
        color="sex",
        barmode="group",
        text="Students",
        color_discrete_sequence=["#2878B5", "#20A39E"]
    )

    fig_gender.update_traces(
        textposition="outside",
        textfont=dict(size=11),
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:,} students<extra></extra>"
    )

    fig_gender.update_layout(
        height=420,
        title=dict(
            text="Gender Distribution",
            font=dict(size=17, color="#142D4E"),
            x=0.03
        ),
        xaxis_title="School",
        yaxis_title="Number of Students",
        legend_title_text="Gender",
        bargap=0.3,
        margin=dict(l=20, r=20, t=85, b=40),
        uniformtext_minsize=9,
        uniformtext_mode="hide",
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#CBD5E1",
            font=dict(color="#334155", size=12)
        )
    )

    fig_gender = style_chart(fig_gender, height=420)

    with st.container(key="overview_gender_card"):
        st.plotly_chart(fig_gender, width="stretch")

# CLASS DISTRIBUTION
with chart2:

    class_counts = (
        df.groupby(["school", "class"])
        .size()
        .reset_index(name="Students")
    )

    available_classes = (
        df["class"].fillna("Not Available").astype(str).unique().tolist()
    )

    preschool = ["Playgroup", "Nursery", "LKG", "UKG"]

    numeric_classes = sorted(
        [value for value in available_classes if value.isdigit()],
        key=int
    )

    other_classes = sorted(
        [
            value for value in available_classes
            if value not in preschool
            and not value.isdigit()
        ]
    )

    class_order = (
        [value for value in preschool if value in available_classes]
        + numeric_classes
        + other_classes
    )

    fig_class = px.bar(
        class_counts,
        x="class",
        y="Students",
        color="school",
        barmode="group",
        category_orders={"class": class_order},
        color_discrete_map={
            "DPS": "#159A9C",
            "DBS": "#2878B5"
        }
    )

    fig_class.update_traces(
        marker_line_width=0,
        hovertemplate="<b>Class %{x}</b><br>%{fullData.name}: %{y:,} students<extra></extra>"
    )

    fig_class.update_layout(
        height=420,
        title=dict(
            text="Class-wise Student Distribution",
            font=dict(size=17, color="#142D4E"),
            x=0.03
        ),
        xaxis_title="Class",
        yaxis_title="Number of Students",
        legend_title_text="School",
        bargap=0.25,
        margin=dict(l=20, r=20, t=85, b=40),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#CBD5E1",
            font=dict(color="#334155", size=12)
        )
    )

    fig_class = style_chart(fig_class, height=420)

    with st.container(key="overview_class_card"):
        st.plotly_chart(fig_class, width="stretch")

st.divider()

st.markdown(
    "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Student Records</h2>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='color:#FFFFFF !important; font-size:14px;'>Explore and filter the combined student health dataset.</p>",
    unsafe_allow_html=True
)

filter_columns = ["school", "class", "sex", "color_vision"]

with st.expander("View and filter student records", expanded=False):

    st.markdown("**Filter Records**")
    st.caption("Use the filters below to narrow down the displayed records.")

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    filter_selections = {}

    for col, column_name in zip(
        [col1, col2, col3, col4],
        filter_columns
    ):

        options = (
            df[column_name]
            .fillna("Not Available")
            .astype(str)
            .unique()
            .tolist()
        )

        if column_name == "class":

            preschool = ["Playgroup", "Nursery", "LKG", "UKG"]

            numeric_classes = sorted(
                [x for x in options if x.isdigit()],
                key=int
            )

            special = ["Unclassified", "Not Available"]

            options = (
                [x for x in preschool if x in options]
                + numeric_classes
                + sorted([
                    x for x in options
                    if x not in preschool
                    and not x.isdigit()
                    and x not in special
                ])
                + [x for x in special if x in options]
            )

        else:
            options = sorted(options)

        with col:
            filter_selections[column_name] = st.multiselect(
                column_name.replace("_", " ").title(),
                options,
                default=[],
                key=f"filter_{column_name}"
            )

    # APPLY FILTERS
    filtered_df = df.copy()

    for column_name, selected_values in filter_selections.items():

        if selected_values:
            filtered_df = filtered_df[
                filtered_df[column_name]
                .fillna("Not Available")
                .astype(str)
                .isin(selected_values)
            ]

    # RECORD COUNT
    st.write("")

    active_filter_count = sum(
        1
        for column_name, selected_values in filter_selections.items()
        if len(selected_values) > 0
    )

    selected_percentage = (
        len(filtered_df) / len(df) * 100
        if len(df) > 0
        else 0
    )

    count_col, percent_col, download_col = st.columns([2, 2, 1])

    with count_col:
        st.metric(
            "Records Matching Selected Filters",
            f"{len(filtered_df):,}",
            f"{active_filter_count} active filters"
        )

    with percent_col:
        st.metric(
            "Share of Full Dataset",
            f"{selected_percentage:.2f}%"
        )

    with download_col:
        st.write("")
        st.download_button(
            "Download CSV",
            data=filtered_df.to_csv(index=False).encode("utf-8"),
            file_name="smartvitals_filtered_records.csv",
            mime="text/csv",
            use_container_width=True
        )

    # EDITABLE DATA TABLE
    with st.container(border=True):

        st.markdown("**Student Health Records**")

        st.caption(
            "Edit records directly in the table. "
            "You can also add or delete rows."
        )

        editor_df = filtered_df.copy().reset_index(drop=True)

        editor_df["height"] = pd.to_numeric(
            editor_df["height"], errors="coerce"
        ).astype("Float64")

        editor_df["weight"] = pd.to_numeric(
            editor_df["weight"], errors="coerce"
        ).astype("Float64")

        editor_df["class"] = editor_df["class"].astype("string")
        editor_df["age"] = editor_df["age"].astype("string")

        for column_name in editor_df.columns:
            if isinstance(editor_df[column_name].dtype, pd.StringDtype):
                editor_df[column_name] = editor_df[column_name].astype(
                    "string[python]"
                )

        st.data_editor(
            editor_df,
            use_container_width=True,
            height=520,
            hide_index=True,
            key="student_records_editor"
        )

        
        if st.button(
            "💾 Save Changes to Excel",
            type="primary",
            use_container_width=True,
            key="save_student_records"
        ):
            try:
                edited_rows = st.session_state.get(
                    "student_records_editor", {}
                ).get("edited_rows", {})

                (
                    updated_count,
                    saved_files,
                    skipped_columns,
                    skipped_rows
                ) = save_edited_data(editor_df, edited_rows)

                if not edited_rows:
                    st.warning(
                        "No changes detected. Edit a cell before saving."
                    )

                elif updated_count:
                    st.success(
                        f"{updated_count} cell(s) updated successfully!"
                    )

                    st.info(
                        "Updated files: "
                        + ", ".join(sorted(saved_files))
                    )

                    if skipped_columns:
                        st.warning(
                            "These fields are not stored in the matching "
                            "Excel file: "
                            + ", ".join(sorted(skipped_columns))
                        )

                    if skipped_rows:
                        st.warning(
                            f"{skipped_rows} row(s) could not be matched "
                            "to an existing Excel row and were not saved."
                        )

                    st.rerun()

                elif skipped_columns:
                    st.warning(
                        "These edited fields have no matching column in "
                        "the original Excel file: "
                        + ", ".join(sorted(skipped_columns))
                    )

                elif skipped_rows:
                    st.warning(
                        f"{skipped_rows} row(s) could not be matched "
                        "to an existing Excel row and were not saved."
                    )
                else:
                    st.warning(
                        "No edited cells matched writable columns in the "
                        "original Excel files."
                    )

            except Exception as e:
                st.error(f"Error saving changes: {e}")

# NAVIGATION CARDS

st.divider()

nav_left, nav1, nav2, nav3, nav4, nav_right = st.columns(
    [1, 2, 2, 2, 2, 1]
)

with nav1:
    st.page_link(
        "app.py",
        label="Back to Home",
        icon=":material/home:",
        use_container_width=True
    )

with nav2:
    st.page_link(
        "pages/2_Eyesight_Analysis.py",
        label="Eyesight Analysis",
        icon=":material/visibility:",
        use_container_width=True
    )

with nav3:
    st.page_link(
        "pages/3_Other_Health_Indicators.py",
        label="Other Health Indicators",
        icon=":material/health_and_safety:",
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