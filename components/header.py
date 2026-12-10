
import streamlit as st


def show_header(title, subtitle):

    st.markdown(
        f"""
        <div style="margin-bottom: 25px;">
            <h1 style="color: #142D4E; font-size: 30px; margin-bottom: 5px;">
                {title}
            </h1>
            <p style="color: #718096; font-size: 15px; margin-top: 0;">
                {subtitle}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
