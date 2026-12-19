import streamlit as st

def show_sidebar():

    with st.sidebar:

        st.markdown("""
            <div style="padding: 15px 5px 25px 5px;">
                <h2 style="color: white; margin-bottom: 0;">
                    🏥 Health Analytics
                </h2>
                <p style="color: #B8C7D9; font-size: 13px;">
                    School Health Monitoring Dashboard
                </p>
            </div>
        """, unsafe_allow_html=True)