import streamlit as st
import sqlite3
import hashlib
import os
import base64

def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, email TEXT, mobile TEXT, photo TEXT, language TEXT DEFAULT 'English', theme TEXT DEFAULT 'light')''')
    # Add columns if not exist (for migration)
    try:
        c.execute("ALTER TABLE users ADD COLUMN mobile TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN photo TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN language TEXT DEFAULT 'English'")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE users ADD COLUMN theme TEXT DEFAULT 'light'")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()

def hash_password(password):
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return base64.b64encode(salt + key).decode('utf-8')

def check_password(password, hashed):
    decoded = base64.b64decode(hashed)
    salt = decoded[:32]
    key = decoded[32:]
    new_key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return key == new_key

def register():
    st.subheader("Register")
    username = st.text_input("Username")
    password = st.text_input("Password", type='password')
    email = st.text_input("Email")
    mobile = st.text_input("Mobile Number")
    if st.button("Register"):
        if username and password and email and mobile:
            hashed = hash_password(password)
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            try:
                c.execute("INSERT INTO users (username, password, email, mobile) VALUES (?, ?, ?, ?)",
                          (username, hashed, email, mobile))
                conn.commit()
                st.success("Registration successful!")
            except sqlite3.IntegrityError:
                st.error("Username already exists!")
            conn.close()
        else:
            st.error("Please fill all fields!")

def login():
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type='password')
    if st.button("Login"):
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()
        if user and check_password(password, user[2]):
            st.session_state.user = {'id': user[0], 'username': user[1], 'email': user[3], 'mobile': user[4], 'photo': user[5], 'language': user[6], 'theme': user[7]}
            st.success("Login successful!")
            st.rerun()
        else:
            st.error("Invalid credentials!")

init_db()
