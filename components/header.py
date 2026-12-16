import streamlit as st
import base64
from pathlib import Path

def show_header(title, subtitle):

    logo_path = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "smartvitals_icon.PNG"
    )

    logo_base64 = base64.b64encode(
        logo_path.read_bytes()
    ).decode("utf-8")

    # SMARTVITALS BRAND BANNER
    st.markdown(
        f"""
        <div class="sv-brand-banner">
            <img src="data:image/png;base64,{logo_base64}">
            <span>SMARTVITALS</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # PAGE TITLE AND SUBTITLE
    st.markdown(
        f"""
        <h1 style="
            text-align: center;
            font-size: 40px;
            font-weight: 800;
            text-transform: uppercase;
            color: #16324F;
        ">{title}</h1>

        <p style="
            text-align: center;
            color: #16324F;
            font-size: 19px;
            font-weight: 600;
            margin-bottom: 30px;
        ">{subtitle}</p>
        """,
        unsafe_allow_html=True
    )

def show_footer():
    st.divider()

    st.markdown("""
        <div style="
            color: #000000 !important;
            text-align: center;
            font-size: 14px;
            font-weight: 600;
        ">
            SmartVitals | Student Health Analytics Dashboard
        </div>

        <div style="
            color: #000000 !important;
            text-align: center;
            font-size: 13px;
            margin-top: 5px;
        ">
            Providing insights into student health through data.
        </div>
    """, unsafe_allow_html=True)
