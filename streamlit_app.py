import streamlit as st


home_page = st.Page("pages/landingpage.py", title="Home", default=True)
dashboard_page = st.Page(
    "pages/dashboard.py",
    title="Dashboard",
    visibility="hidden",
)

page = st.navigation([home_page, dashboard_page], position="hidden")
page.run()
