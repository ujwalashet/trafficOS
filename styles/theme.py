import streamlit as st

def load_css():

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #0E1117;
            color: white;
        }

        .metric-card {
            background-color: #1A1D24;
            padding: 20px;
            border-radius: 15px;
            text-align: center;
        }

        </style>
        """,
        unsafe_allow_html=True
    )