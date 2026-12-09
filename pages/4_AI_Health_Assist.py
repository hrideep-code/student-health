import streamlit as st
import pandas as pd
from google import genai

from data_util import load_data

st.title("AI Health Assist")
st.write(
    "Ask questions, explore school health statistics "
    "and gain insights from the available health records."
)

# PAGE NAVIGATION
st.write("Go to:")

nav1, nav2, nav3, nav4 = st.columns(4)

with nav1:
    st.page_link("app.py", label="Home", icon="🏠")

with nav2:
    st.page_link("pages/1_Overview.py", label="📊 Overview")

with nav3:
    st.page_link("pages/2_Eyesight_Analysis.py", label="👁️ Eyesight Analysis")

with nav4:
    st.page_link("pages/3_Other_Health_Indicators.py", label="🩺 Other Health Indicators")

st.divider()

st.info(
    "You can ask about aggregate school health statistics "
    "or general health-related topics. Do not enter student names "
    "or personal medical details."
)

# LOAD DATA
df = load_data()

# CREATE AGGREGATED HEALTH SUMMARY
def build_health_summary(df):

    summary = []

    summary.append(f"Total student records: {len(df)}")

    # Categorical summaries
    categories = [
        "sex",
        "class",
        "blood_group",
        "color_vision",
        "bmi_catagory",
        "right_naked_eyesight",
        "right_specs_eyesight",
        "left_naked_eyesight",
        "left_specs_eyesight"
    ]

    for column in categories:

        if column in df.columns:

            temp = df[["school", "class", "sex"]].copy()
            temp["value"] = df[column].astype("string").str.strip()

            temp = temp.dropna(subset=["value"])

            temp = temp[
                ~temp["value"].str.lower().isin(
                    ["", "na", "nan", "not available", "not mentioned"]
                )
            ]

            counts = (
                temp.groupby(["school", "class", "sex", "value"])
                .size()
                .reset_index(name="students")
            )

            summary.append(f"\n{column.upper()} DISTRIBUTION:")
            summary.append(counts.to_string(index=False))

        # BMI CATEGORY COUNTS BY SCHOOL
    if "bmi_catagory" in df.columns:

        bmi_data = df[["school", "bmi_catagory"]].copy()

        bmi_data["bmi_catagory"] = (
            bmi_data["bmi_catagory"]
            .astype("string")
            .str.strip()
            .str.title()
        )

        bmi_data = bmi_data[
            bmi_data["bmi_catagory"].isin(
                ["Healthy", "Underweight", "Overweight"]
            )
        ]

        bmi_counts = (
            bmi_data.groupby(["school", "bmi_catagory"])
            .size()
            .reset_index(name="students")
        )

        summary.append("\nBMI CATEGORY COUNTS BY SCHOOL:")
        summary.append(bmi_counts.to_string(index=False))
    # Numeric summaries by school, class and gender
    for column in ["height", "weight", "bmi"]:

        if column in df.columns:

            temp = df[["school", "class", "sex"]].copy()

            temp["value"] = pd.to_numeric(
                df[column], errors="coerce"
            )

            temp = temp.dropna(subset=["value"])

            grouped = (
                temp.groupby(["school", "class", "sex"])["value"]
                .agg(
                    count="count",
                    average="mean",
                    median="median",
                    maximum="max"
                )
                .round(2)
                .reset_index()
            )

            summary.append(f"\n{column.upper()} SUMMARY:")
            summary.append(grouped.to_string(index=False))

    return "\n".join(summary)

health_context = build_health_summary(df)

# CHAT HISTORY
if "messages" not in st.session_state:
    st.session_state.messages = []

# DISPLAY PREVIOUS MESSAGES
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# CHAT INPUT
user_prompt = st.chat_input("Ask a health-related question...")

if user_prompt:

    st.session_state.messages.append(
        {"role": "user", "content": user_prompt}
    )

    with st.chat_message("user"):
        st.markdown(user_prompt)

    # GEMINI API
    try:

        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        instructions = """
        You are AI Health Assist for a school health analytics dashboard.

        Your responsibilities:
        1. Answer questions about the provided aggregated DPS and DBS data.
        2. Explain health statistics in simple language.
        3. Help users understand patterns and comparisons.
        4. Answer general school-health and wellness questions.
        5. Never invent statistics or claim unavailable data exists.
        6. Never diagnose students or provide individual medical assessments.
        7. Explain that BMI categories in this dashboard use user-defined
           thresholds and are not clinical classifications for children.
        8. Do not reveal or attempt to reconstruct individual student records.
        9. For questions about the tallest or shortest students, use the maximum or minimum height values provided in the aggregated data. 
        Report the school, class and gender. If the school is unspecified, compare both schools.
        10. When asked which school has better BMI results, compare the
        number of students in the "Healthy" bmi_catagory category
        for DPS and DBS. Report the counts and identify the school
        with the higher Healthy count. Also mention the Underweight
        and Overweight counts for context. These are user-defined
        categories, not clinical classifications for children.

        Use the aggregated dataset context for questions about DPS and DBS.
        If a statistic is unavailable, clearly say so.
        """

        history = "\n".join(
            [
                f"{msg['role']}: {msg['content']}"
                for msg in st.session_state.messages[-8:]
            ]
        )

        prompt = f"""
        {instructions}

        AGGREGATED SCHOOL HEALTH DATA:
        {health_context}

        CONVERSATION:
        {history}

        Answer the latest user question clearly and accurately.
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or (
            "I couldn't generate a response. Please try again."
        )

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        with st.chat_message("assistant"):
            st.markdown(answer)

    except Exception as e:

        st.error(f"AI response error: {e}")
