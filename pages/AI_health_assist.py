from google import genai
from health_statistics import get_chatbot_context
import streamlit as st
from data_util import load_data
from dynamic_analysis import execute_analysis, analyse_data
import json

st.set_page_config(
    page_title="AI Health Assistant",
    page_icon="🤖",
    layout="wide"
)

df = load_data()
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

MODEL_NAME = "gemini-3.5-flash-lite"

st.title("AI Health Assistant")
st.caption("Your school health data assistant")

st.divider()
def make_json_safe(obj):
    if isinstance(obj, dict):
        return {
            str(k.item() if hasattr(k, "item") else k): make_json_safe(v)
            for k, v in obj.items()
        }
    elif isinstance(obj, list):
        return [make_json_safe(v) for v in obj]
    elif hasattr(obj, "item"):
        return obj.item()
    return obj


def generate_ai_response(question, chat_history):

    df = analyse_data()
    available_columns = df.columns.tolist()

    conversation = "\n".join([
        f"{message['role']}: {message['content']}"
        for message in chat_history
    ])

    # STEP 1: Plan the question
    planner_prompt = f"""
    You are an intelligent school health data assistant.

    Available dataset columns:
    {available_columns}

    Previous conversation:
    {conversation}

    Current question:
    {question}

    Classify the question using one of these intents:
    - dataset
    - general_health
    - unsupported
    - closing

    For dataset questions, return a calculation plan.

    Available metrics:
    - count: count records
    - count_non_null: count records with a value in a column
    - distribution: count each category
    - average
    - median
    - min
    - max
    - sum
    - summary: numerical summary

    Return ONLY valid JSON using this structure:

    {{
        "intent": "dataset",
        "metric": "count",
        "column": null,
        "group_by": null,
        "filters": []
    }}

    Planning rules:
    - Use only actual available column names.
    - Never invent columns, categories or values.
    - Use count for total students or records.
    - Use count_non_null when asked how many records have a value.
    - Use distribution for category-wise counts.
    - Use group_by when results must be separated by a category.
    - Use summary for numerical summaries.
    - Use average, median, min, max or sum when specifically requested.
    - Use a list in column when multiple numerical columns are requested.
    - Apply all conditions through filters before calculating.
    - Each filter must contain column, operator and value.
    - Supported filter operators: eq, ne, in, not_in, gt, gte, lt, lte, not_null, is_null.
    - For estimated-age questions, filter dob_source using eq and value Estimated.
    - Never use age_status or age_group to identify estimated ages.
    - For female students with recorded weights, use count_non_null on weight
      and filter sex using eq and value Female.
    - For height and weight comparisons across classes, use summary,
      column as ["height", "weight"], and group_by as class.
    - Use general_health for educational health questions, not dataset statistics.
    - Use closing for thanks, acknowledgements or conversation endings.
    - Use unsupported for unrelated questions.
    """

    plan_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=planner_prompt,
        config={"response_mime_type": "application/json"}
    )

    plan = json.loads(plan_response.text)
    intent = plan.get("intent")

    # STEP 2: General health questions
    if intent == "general_health":

        health_response = client.models.generate_content(
            model=MODEL_NAME,
            contents=f"""
            You are a friendly and knowledgeable school health
            education assistant.

            Previous conversation:
            {conversation}

            User question:
            {question}

            Answer using reliable general health knowledge.

            Rules:
            - Answer the exact question immediately.
            - Be clear, informative and conversational.
            - Give practical, age-appropriate guidance.
            - Do not diagnose medical conditions.
            - Do not claim advice can cure diseases.
            - Recommend a qualified healthcare professional
              for symptoms or medical concerns.
            - Do not invent scientific facts.
            - Do not unnecessarily mention the dataset.
            - Avoid irrelevant introductions and reassurance.
            """
        )

        return health_response.text

    # STEP 3: Closing messages
    if intent == "closing":

        closing_response = client.models.generate_content(
            model=MODEL_NAME,
            contents=f"""
            You are a friendly school health assistant.

            Previous conversation:
            {conversation}

            User's latest message:
            {question}

            Give a short, natural closing response.
            Add one useful health tip related to the previous topic.
            Do not repeat the previous answer.
            Do not introduce unrelated topics.
            Do not ask another question.
            """
        )

        return closing_response.text

    # STEP 4: Unsupported questions
    if intent != "dataset":
        return (
            "I can help with school health data and general "
            "health-related questions. Please ask me something "
            "related to those topics."
        )

    # STEP 5: Calculate using Python
    result = execute_analysis(
        operation="analyze",
        metric=plan.get("metric", "count"),
        column=plan.get("column"),
        group_by=plan.get("group_by"),
        filters=plan.get("filters", [])
    )

    # STEP 6: Explain the calculated result
    final_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=f"""
        Calculated result:
        {json.dumps(make_json_safe(result), default=str)}

        Previous conversation:
        {conversation}

        User question:
        {question}

        Explain the calculated result.

        Rules:
        - Use only the supplied calculation results.
        - Never display raw JSON or internal analysis.
        - Never invent or estimate numbers.
        - Preserve the order of supplied categories.
        - Explain suppressed values as unavailable for privacy.
        - Never identify individual students.
        - Do not diagnose medical conditions.
        - Answer only what the user asked.
        - Do not introduce unrelated statistics or totals.
        - If the result does not answer the question,
          clearly explain the limitation.
        - Keep the response concise and natural.
        - Never claim a number unless it is supported
          by the calculation results.
        """
    )

    return final_response.text


tab1, tab2 = st.tabs([
    "💬 Health Chatbot",
    "📊 Health Report Summarizer"
])

with tab1:
    st.subheader("Chat with AI")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! I'm your AI Health Assistant. How can I help you today?"
            }
        ]

    for message in st.session_state.messages:
        if message["role"] == "assistant":
            with st.chat_message("assistant", avatar="assets/med_robot.jpg"):
                st.write(message["content"])
        else:
            with st.chat_message("user"):
                st.write(message["content"])

    prompt = st.chat_input("Ask something about the health data...")

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.spinner("Analysing health statistics..."):
            try:
                ai_response = generate_ai_response(
                    prompt,
                    st.session_state.messages[:-1]
                )

            except Exception as e:
                ai_response = f"Sorry, something went wrong: {e}"

        st.session_state.messages.append(
            {"role": "assistant", "content": ai_response}
        )

        st.rerun()

with tab2:
    st.subheader("Health Report Summarizer")
    st.info("Report summarization will be added here.")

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