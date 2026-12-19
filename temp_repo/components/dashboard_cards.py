import streamlit as st


def show_dashboard_card(title, description, button_label, page):

    card_key = button_label.lower().replace(" ", "_")

    with st.container(border=True, key=f"dashboard_card_{card_key}"):

        st.subheader(title)

        st.write(description)

        st.write("")

        st.page_link(
            page,
            label=button_label,
            use_container_width=True
        )