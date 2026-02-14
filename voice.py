import streamlit as st
import speech_recognition as sr
import pyttsx3

def show_voice_assistant():
    st.header("Voice Assistant")

    if st.button("Start Listening"):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            st.write("Listening...")
            audio = recognizer.listen(source)
            try:
                text = recognizer.recognize_google(audio)
                st.write(f"You said: {text}")

                # Simple response logic
                if "hello" in text.lower():
                    response = "Hello! How can I help you?"
                elif "order" in text.lower():
                    response = "Let's place an order for you."
                else:
                    response = "I'm sorry, I didn't understand that."

                st.write(f"Assistant: {response}")

                # Text-to-speech
                engine = pyttsx3.init()
                engine.say(response)
                engine.runAndWait()

            except sr.UnknownValueError:
                st.error("Sorry, I could not understand the audio.")
            except sr.RequestError:
                st.error("Sorry, there was an error with the speech recognition service.")
