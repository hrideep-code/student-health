import streamlit as st
import pandas as pd
from google import genai
from auth import require_auth
from components.loading import load_with_spinner

require_auth()

st.set_page_config(
    page_title="AI Health Assist | SmartVitals",
    page_icon="🤖",
    layout="wide"
)

from data_util import load_data
from components.header import show_header, show_footer
from components.metric_cards import show_metric_cards
from styles.theme import apply_theme

apply_theme()
show_header(
    "AI Health Assist",
    "Ask about aggregated student health trends across DPS and DBS."
)

df = load_with_spinner(load_data)

show_metric_cards([
    {"label": "Student Records", "value": f"{len(df):,}", "delta": "Combined dataset"},
    {"label": "Schools", "value": df["school"].nunique(), "delta": "Available for comparison"},
    {"label": "Health Fields", "value": len(df.columns), "delta": "Aggregated context"}
])

st.divider()

st.info(
    "Use this assistant for school-level trends and general wellness questions. "
    "Do not enter names or personal medical details."
)
st.markdown("### 🌐 Choose your language")

response_language = st.radio(
    "AI response language",
    ["English", "অসমীয়া"],
    horizontal=True,
    key="response_language"
)

def build_health_summary(data):
    summary = [f"Total student records: {len(data):,}"]

    # AUTHORITATIVE SCHOOL-WISE RECORD COUNTS
    school_record_counts = (
        data.groupby("school")
        .size()
        .sort_index()
    )

    summary.append("\nAUTHORITATIVE SCHOOL-WISE RECORD COUNTS:")
    for school, count in school_record_counts.items():
        summary.append(f"{school}: {count:,} student records")

    summary.append(
        "\nIMPORTANT: These are the actual row counts in the loaded dataset. "
        "Use these counts whenever asked about total students or school-wise "
        "record counts. Never calculate totals by adding overlapping "
        "class-wise, gender-wise, age-wise or other category distributions."
    )
        # YEAR-WISE SCHOOL CHECKUP COUNTS
    if "check_year" in data.columns:
        year_counts = (
            data.dropna(subset=["check_year"])
            .groupby(["school", "check_year"])
            .size()
            .reset_index(name="students")
            .sort_values(["school", "check_year"])
        )

        summary.append("\nYEAR-WISE SCHOOL CHECKUP COUNTS:")
        summary.append(year_counts.to_string(index=False))

    categorical_columns = [
        "sex",
        "class",
        "blood_group",
        "color_vision",
        "bmi_catagory",
        "right_naked_eyesight",
        "right_specs_eyesight",
        "left_naked_eyesight",
        "left_spects_eyesight"
    ]

    invalid_values = {
        "", "na", "nan", "not available",
        "not mentioned", "<na>"
    }

    for column in categorical_columns:
        if column not in data.columns:
            continue

        temp = data[["school", "class", "sex"]].copy()
        temp["value"] = data[column].astype("string").str.strip()

        temp = temp[
            temp["value"].notna()
            & ~temp["value"].str.lower().isin(invalid_values)
        ]

        counts = (
            temp.groupby(["school", "class", "sex", "value"])
            .size()
            .reset_index(name="students")
        )

        summary.append(f"\n{column.upper()} DISTRIBUTION:")
        summary.append(counts.to_string(index=False))

    for column in ["height", "weight", "bmi"]:
        if column not in data.columns:
            continue

        temp = data[["school", "class", "sex"]].copy()
        temp["value"] = pd.to_numeric(
            data[column], errors="coerce"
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

if "messages" not in st.session_state:
    st.session_state.messages = []

header_col, clear_col = st.columns([5, 1])
with header_col:
    st.markdown(
        "<h2 style='color:#16324F; font-size:28px; margin-bottom:2px;'>Conversation</h2>",
        unsafe_allow_html=True
    )
with clear_col:
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_prompt = st.chat_input("Ask a health-related question...")

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    with st.chat_message("user"):
        st.markdown(user_prompt)

    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

        instructions = """
        You are AI Health Assist for the SmartVitals school health analytics dashboard.

        You have two responsibilities:

        1. DATASET-BASED ANALYSIS:
        - Answer questions about DPS and DBS student records using only the provided aggregated dataset context.
        - Explain trends, distributions and comparisons in simple, clear language.
        - Never invent statistics or assume missing values.
        - Never reveal or reconstruct individual student records.
        - For BMI comparisons, compare Healthy, Underweight and Overweight counts by school.
        - Explain that dashboard BMI categories are user-defined and are not clinical classifications for children.

        2. GENERAL HEALTH EDUCATION:
        - Answer general questions about health, eyesight, colour blindness, nutrition, hygiene, fitness, sleep and wellness using your general medical and health knowledge.
        - Do not refuse a general health question simply because its answer is absent from the dashboard dataset.
        - Provide clear, accurate, beginner-friendly explanations with relevant examples.
        - For medical concerns, explain general information without diagnosing anyone.
        - Recommend consulting a qualified healthcare professional when appropriate.

        IMPORTANT RULES:
        - Clearly distinguish dataset-derived findings from general health knowledge.
        - Never present general knowledge as a finding from DPS or DBS data.
        - If a requested dataset statistic is unavailable, state that clearly.
        - Maintain conversational context and answer follow-up questions naturally.
        - Never disclose sensitive or identifiable student information.
        - For total student counts, use only the AUTHORITATIVE SCHOOL-WISE RECORD COUNTS.
        - Never derive total student counts by summing class-wise, gender-wise,
        age-wise or other overlapping distributions.
        """
        if response_language == "অসমীয়া":
            instructions += """

            LANGUAGE REQUIREMENTS:
            - Respond entirely in natural Assamese (অসমীয়া).
            - Write every Assamese response entirely in Assamese script (অসমীয়া লিপি).
            - NEVER use Romanized Assamese or Assamese written in English letters.
            - Do not mix Assamese sentences with Romanized Assamese.
            - Use standard Assamese vocabulary and natural Assamese grammar.
            - Keep unavoidable technical and medical terms in English only when necessary, preferably in parentheses after their Assamese equivalents.
            - Translate headings, explanations, examples and numbered points into Assamese script too.
            - Explain medical and technical terminology clearly.
            - Retain standard English medical terms where an Assamese translation may be unclear.
            - You may include important English medical terms in parentheses.
            - Maintain a polite, professional tone suitable for doctors.
            - Keep all dataset statistics accurate.
            """
        else:
            instructions += """

            LANGUAGE REQUIREMENTS:
            - Respond in clear, professional English.
            - Maintain a polite tone suitable for doctors.
            - Keep all dataset statistics accurate.
            """
        history = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in st.session_state.messages[-8:]
        )
        prompt = f"""
        {instructions}

        AGGREGATED SCHOOL HEALTH DATA:
        {health_context}

        CONVERSATION:
        {history}

        Answer the latest user question clearly and accurately.
        """

        with st.chat_message("assistant"):
            with st.spinner("Analyzing the health records..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
            answer = response.text or "I couldn't generate a response. Please try again."
            st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})

    except Exception as e:
        error_message = f"AI Error: {str(e)}"

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })

        with st.chat_message("assistant"):
            st.error(error_message)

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