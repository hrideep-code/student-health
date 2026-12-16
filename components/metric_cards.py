import streamlit as st

def show_metric_cards(metrics):

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    columns = st.columns(len(metrics), gap="medium")

    for column, metric in zip(columns, metrics):

        with column:
            st.metric(
                label=metric["label"],
                value=metric["value"],
                delta=metric.get("delta")
            )