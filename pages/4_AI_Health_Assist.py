import hashlib
import streamlit as st
import pandas as pd
from google import genai
from voice_assistant import process_voice_question
from speech_service import transcribe_audio, text_to_speech

from auth import require_auth
from components.loading import load_with_spinner
from data_util import load_data
from components.header import show_header, show_footer
from components.metric_cards import show_metric_cards
from styles.theme import apply_theme


# AUTHENTICATION
require_auth()


# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Health Assist | SmartVitals",
    page_icon="🤖",
    layout="wide"
)


# PAGE DESIGN
apply_theme()

show_header(
    "AI Health Assist",
    "Ask about aggregated student health trends across DPS and DBS."
)


# LOAD DATA
df = load_with_spinner(load_data)


# METRIC CARDS
show_metric_cards([
    {
        "label": "Student Records",
        "value": f"{len(df):,}",
        "delta": "Combined dataset"
    },
    {
        "label": "Schools",
        "value": df["school"].nunique(),
        "delta": "Available for comparison"
    },
    {
        "label": "Health Fields",
        "value": len(df.columns),
        "delta": "Aggregated context"
    }
])


st.divider()


# INFORMATION
st.info(
    "Use this assistant for school-level trends and general wellness "
    "questions. Do not enter names or personal medical details."
)


# LANGUAGE SELECTION
st.markdown("### 🌐 Choose your language")

response_language = st.radio(
    "AI response language",
    ["English", "অসমীয়া"],
    horizontal=True,
    key="response_language"
)

if response_language == "অসমীয়া":
    chat_placeholder = "স্বাস্থ্য সম্পৰ্কীয় প্ৰশ্ন সোধক..."
    loading_text = "স্বাস্থ্যৰ তথ্য বিশ্লেষণ কৰি থকা হৈছে..."
    error_text = "উত্তৰ সৃষ্টি কৰিব পৰা নগ'ল। অনুগ্ৰহ কৰি পুনৰ চেষ্টা কৰক।"
    conversation_title = "কথোপকথন"
    clear_button = "আলোচনা মচি পেলাওক"
    voice_heading = "কণ্ঠস্বৰযোগে প্ৰশ্ন"
    voice_prompt = "আপোনাৰ প্ৰশ্নটো কওক"
else:
    chat_placeholder = "Ask a health-related question..."
    loading_text = "Analyzing the health records..."
    error_text = "I couldn't generate a response. Please try again."
    conversation_title = "Conversation"
    clear_button = "Clear chat"
    voice_heading = "Voice Input"
    voice_prompt = "Record your question"

# BUILD AGGREGATED HEALTH SUMMARY
def build_health_summary(data):

    summary = [
        f"Total student records: {len(data):,}"
    ]

    # AUTHORITATIVE SCHOOL-WISE RECORD COUNTS
    school_record_counts = (
        data.groupby("school")
        .size()
        .sort_index()
    )

    summary.append(
        "\nAUTHORITATIVE SCHOOL-WISE RECORD COUNTS:"
    )

    for school, count in school_record_counts.items():
        summary.append(
            f"{school}: {count:,} student records"
        )

    summary.append(
        "\nIMPORTANT: These are the actual row counts in the loaded dataset. "
        "Use these counts whenever asked about total students or school-wise "
        "record counts. Never calculate totals by adding overlapping "
        "class-wise, gender-wise, age-wise or other category distributions."
    )

    # YEAR-WISE SCHOOL CHECKUP COUNTS
    if "check_year" in data.columns:

        year_data = data[["school", "check_year"]].copy()

        year_data["check_year"] = pd.to_numeric(
            year_data["check_year"],
            errors="coerce"
        )

        year_data = year_data.dropna(
            subset=["check_year"]
        )

        year_data["check_year"] = (
            year_data["check_year"].astype(int)
        )

        year_counts = (
            year_data.groupby(["school", "check_year"])
            .size()
            .reset_index(name="students")
            .sort_values(["school", "check_year"])
        )

        summary.append(
            "\nYEAR-WISE SCHOOL CHECKUP COUNTS:"
        )

        summary.append(
            year_counts.to_string(index=False)
        )

        summary.append(
            "\nIMPORTANT: Use these actual year-wise counts when answering "
            "questions about school checkups in a particular year. "
            "These represent checkup records, not necessarily unique students."
        )

    # CATEGORICAL DISTRIBUTIONS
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
        "",
        "na",
        "nan",
        "not available",
        "not mentioned",
        "<na>"
    }

    for column in categorical_columns:

        if column not in data.columns:
            continue

        temp = data[["school", "class", "sex"]].copy()

        temp["value"] = (
            data[column]
            .astype("string")
            .str.strip()
        )

        temp = temp[
            temp["value"].notna()
            & ~temp["value"].str.lower().isin(invalid_values)
        ]

        counts = (
            temp.groupby(["school", "value"])
            .size()
            .reset_index(name="count")
            .sort_values(["school", "value"])
        )

        summary.append(
            f"\n{column.upper()} DISTRIBUTION BY SCHOOL:"
        )

        summary.append(
            counts.to_string(index=False)
        )
        # NUMERICAL HEALTH SUMMARIES
    for column in ["height", "weight", "bmi"]:

        if column not in data.columns:
            continue

        temp = data[["school", "class", "sex"]].copy()

        temp["value"] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        temp = temp.dropna(
            subset=["value"]
        )

        grouped = (
            temp.groupby(
                ["school", "class", "sex"]
            )["value"]
            .agg(
                count="count",
                average="mean",
                median="median",
                maximum="max"
            )
            .round(2)
            .reset_index()
        )

        summary.append(
            f"\n{column.upper()} SUMMARY:"
        )

        summary.append(
            grouped.to_string(index=False)
        )

    return "\n".join(summary)


# GENERATE DATASET CONTEXT
health_context = build_health_summary(df)


# CHAT SESSION
if "messages" not in st.session_state:
    st.session_state.messages = []


# CONVERSATION HEADER
header_col, clear_col = st.columns([5, 1])

with header_col:
    st.markdown(
        "<h2 style='color:#16324F; font-size:28px; "
        f"margin-bottom:2px;'>{conversation_title}</h2>",
        unsafe_allow_html=True
    )

with clear_col:
    if st.button(
        clear_button,
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


# DISPLAY CHAT HISTORY
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])
# GENERATE GEMINI HEALTH RESPONSE
def generate_health_response(user_question):

    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    # BASE AI INSTRUCTIONS
    instructions = """
    You are AI Health Assist for the SmartVitals school health
    analytics dashboard.

    You have two responsibilities:

    1. DATASET-BASED ANALYSIS:

    - Answer questions about DPS and DBS student records using
      only the provided aggregated dataset context.
    - Explain trends, distributions and comparisons clearly.
    - Never invent statistics or assume missing values.
    - Never reveal or reconstruct individual student records.
    - For BMI comparisons, compare Healthy, Underweight and
      Overweight counts by school.
    - Explain that dashboard BMI categories are user-defined
      and are not clinical classifications for children.
    - Use actual year-wise school checkup counts when answering
      questions about a particular year.
    - Distinguish checkup records from unique students.

    2. GENERAL HEALTH EDUCATION:

    - Answer general questions about health, eyesight,
      colour blindness, nutrition, hygiene, fitness,
      sleep and wellness using general health knowledge.
    - Do not refuse general health questions simply because
      their answers are absent from the dashboard dataset.
    - Provide accurate, clear explanations with examples.
    - Do not diagnose medical conditions.
    - Recommend consulting qualified healthcare professionals
      when appropriate.

    IMPORTANT RULES:

    - Clearly distinguish dataset findings from general
      health knowledge.
    - Never present general knowledge as a finding from
      DPS or DBS data.
    - If a requested dataset statistic is unavailable,
      state that clearly.
    - Maintain conversational context and answer follow-ups.
    - Never disclose sensitive or identifiable student information.
    - For total student counts, use only the AUTHORITATIVE
      SCHOOL-WISE RECORD COUNTS.
    - Never derive total student counts by summing overlapping
      class-wise, gender-wise, age-wise or other distributions.
    """

    # STRICT LANGUAGE CONTROL
    if response_language == "অসমীয়া":

        language_instruction = """
        STRICT LANGUAGE RULE:

        - Respond ONLY in Assamese.
        - Use proper Assamese script throughout.
        - Always use Assamese ৰ (U+ৰ), never Bengali র (U+র).
        - Never use Romanized Assamese.
        - Never write Assamese using English letters.
        - Do not switch to Bengali.
        - Use natural Assamese vocabulary and grammar.
        - Translate headings, explanations and numbered lists
          into Assamese.
        - Retain English medical terms only when necessary.
        - Maintain a polite, professional tone suitable for doctors.
        - Keep all dataset statistics accurate.
        """

    else:

        language_instruction = """
        STRICT LANGUAGE RULE:

        - Respond ONLY in English.
        - Use English for every sentence, heading and explanation.
        - Do not use Assamese or Bengali words or scripts.
        - Do not follow the language used in previous messages.
        - Maintain a clear, professional tone suitable for doctors.
        - Keep all dataset statistics accurate.
        """

    # CONVERSATION HISTORY
    history_messages = st.session_state.messages[-8:]

    # Avoid duplicating the latest question in the history
    if (
        history_messages
        and history_messages[-1]["role"] == "user"
        and history_messages[-1]["content"] == user_question
    ):
        history_messages = history_messages[:-1]

    history = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in history_messages
    )

    # FINAL PROMPT
    prompt = f"""
    HIGHEST PRIORITY LANGUAGE INSTRUCTION:

    The user has selected: {response_language}.

    You MUST respond exclusively in this selected language,
    regardless of the language used in previous messages
    or the language of the latest question.

    {language_instruction}

    {instructions}

    AGGREGATED SCHOOL HEALTH DATA:

    {health_context}

    CONVERSATION HISTORY:

    The following conversation is provided only for context.
    Previous assistant responses must not override the
    currently selected response language.

    {history}

    LATEST USER QUESTION:

    {user_question}

    Answer the latest user question clearly and accurately.
    Follow the selected response language strictly.
    """

    # GEMINI RESPONSE
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or error_text

# USER INPUT
user_prompt = st.chat_input(chat_placeholder)
# VOICE INPUT
st.markdown(f"### 🎙️ {voice_heading}")

audio_value = st.audio_input(
    voice_prompt,
    sample_rate=16000,
    key="health_assistant_audio"
)

if audio_value:
    st.audio(audio_value)

# PROCESS USER QUESTION

question = None
voice_question = False
audio_response = None

# Check whether a new voice recording is available
audio_hash = None

if audio_value:
    audio_hash = hashlib.sha256(
        audio_value.getvalue()
    ).hexdigest()

# Typed input takes priority
if user_prompt:
    question = user_prompt

# Otherwise, process a new voice recording
elif (
    audio_value
    and audio_hash != st.session_state.get("last_processed_audio_hash")
):
    voice_question = True
    st.session_state.last_processed_audio_hash = audio_hash

if question or voice_question:

    try:

        with st.spinner(loading_text):

            if voice_question:

                result = process_voice_question(
                    audio_value,
                    generate_health_response,
                    response_language_code=(
                        "as-IN"
                        if response_language == "অসমীয়া"
                        else "en-IN"
                    )
                )

                question = result["user_text"]
                answer = result["response_text"]
                audio_response = result["audio_response"]

            else:

                answer = generate_health_response(question)

        # SAVE CONVERSATION
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        # DISPLAY USER QUESTION
        with st.chat_message("user"):
            st.markdown(question)

        # DISPLAY AI RESPONSE
        with st.chat_message("assistant"):
            st.markdown(answer)

            # AUTOMATIC SPOKEN RESPONSE
            if voice_question and audio_response:
                st.audio(
                    audio_response,
                    format="audio/mp3"
                )

    except Exception as e:

        error_message = f"AI Error: {str(e)}"

        if question:
            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })

        with st.chat_message("assistant"):
            st.error(error_message)
            
# PAGE NAVIGATION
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
        "pages/2_Eyesight_Analysis.py",
        label="Eyesight Analysis",
        icon=":material/visibility:",
        use_container_width=True
    )


# FOOTER
show_footer()