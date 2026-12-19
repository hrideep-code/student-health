import streamlit as st


def load_with_spinner(load_function):
    with st.spinner("🏥 Preparing SmartVitals..."):
        return load_function()