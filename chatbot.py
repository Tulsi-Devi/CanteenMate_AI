import streamlit as st
from openai import OpenAI
import speech_recognition as sr

# Set your OpenAI API key here
api_key = "your-openai-api-key"  # Replace with your actual API key
client = OpenAI(api_key=api_key) if api_key != "your-openai-api-key" else None

def show_chatbot():
    st.header("AI Chatbot")

    if client is None:
        st.error("Please set your OpenAI API key in chatbot.py to use the chatbot feature.")
        return

    if 'messages' not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("What is up?")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            try:
                for response in client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": m["role"], "content": m["content"]}
                              for m in st.session_state.messages],
                    stream=True,
                ):
                    if response.choices[0].delta.content:
                        full_response += response.choices[0].delta.content
                        message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error communicating with OpenAI: {str(e)}")
