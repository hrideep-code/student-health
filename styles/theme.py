import streamlit as st

def apply_theme():

    st.markdown("""
    <style>
        .stApp {
            background-color: #F4F7FB;
        }

        [data-testid="stSidebar"] {
            background-color: #142D4E;
        }

        [data-testid="stSidebar"] * {
            color: white;
        }

        h1, h2, h3,
        [data-testid="stMarkdownContainer"] h1,
        [data-testid="stMarkdownContainer"] h2,
        [data-testid="stMarkdownContainer"] h3 {
            color: #142D4E !important;
            font-weight: 650;
        }

        [data-testid="stMetric"] {
            background-color: white;
            padding: 22px;
            border-radius: 14px;
            border: 1px solid #E5EAF1;
            border-left: 5px solid #2878B5;
            box-shadow: 0 3px 10px rgba(0,0,0,0.04);
        }

        [data-testid="stMetricLabel"] {
            color: #718096;
            font-size: 14px;
        }

        [data-testid="stMetricValue"] {
            color: #142D4E;
            font-size: 28px;
            font-weight: 700;
        }

        [data-testid="stPlotlyChart"] {
            background-color: white;
            border-radius: 12px;
            padding: 12px;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)