import streamlit as st

def show_dashboard_card(title, description, button_label, page):

    with st.container(border=True):

        st.subheader(title)

        st.write(description)

        st.write("")

        if st.button(
            button_label,
            use_container_width=True,
            key=button_label
        ):
            st.switch_page(page)
