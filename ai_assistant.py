import streamlit as st
from chatbot import show_chatbot
from voice import show_voice_assistant

def show_ai_assistant():
    st.header("AI Assistant")

    tab1, tab2 = st.tabs(["Chatbot", "Voice Assistant"])

    with tab1:
        show_chatbot()

    with tab2:
        show_voice_assistant()
