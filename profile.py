import streamlit as st
import sqlite3
import base64
from PIL import Image, ImageDraw
import io

def generate_default_profile_image(size=(100, 100), color=(128, 128, 128)):
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, size[0], size[1]), fill=color)
    return img

def show_profile():
    st.header("User Profile")
    if st.session_state.user:
        user = st.session_state.user
        user_id = user['id']

        # Display current profile
        col1, col2 = st.columns([1, 3])
        with col1:
            if user.get('photo'):
                try:
                    img_data = base64.b64decode(user['photo'])
                    img = Image.open(io.BytesIO(img_data))
                    st.image(img, width=100)
                except:
                    st.write("Profile Photo")
            else:
                default_img = generate_default_profile_image()
                st.image(default_img, width=100)
        with col2:
            st.write(f"**Username:** {user['username']}")
            st.write(f"**Email:** {user['email']}")

        # Edit Profile Section
        st.subheader("Edit Profile")
        with st.form("edit_profile"):
            new_username = st.text_input("Username", value=user['username'])
            new_email = st.text_input("Email", value=user['email'])
            new_mobile = st.text_input("Mobile", value=user.get('mobile', ''))
            uploaded_file = st.file_uploader("Upload Profile Photo", type=['png', 'jpg', 'jpeg'])
            remove_photo = st.checkbox("Remove current photo")
            submitted = st.form_submit_button("Update Profile")
            if submitted:
                photo_data = None
                if uploaded_file:
                    img = Image.open(uploaded_file)
                    img = img.resize((100, 100))  # Resize for storage
                    buf = io.BytesIO()
                    img.save(buf, format='PNG')
                    photo_data = base64.b64encode(buf.getvalue()).decode('utf-8')
                elif remove_photo:
                    photo_data = None  # Remove photo

                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                c.execute("UPDATE users SET username=?, email=?, mobile=?, photo=? WHERE id=?",
                          (new_username, new_email, new_mobile, photo_data if photo_data is not None else (user.get('photo') if not remove_photo else None), user_id))
                conn.commit()
                conn.close()

                # Update session state
                st.session_state.user['username'] = new_username
                st.session_state.user['email'] = new_email
                st.session_state.user['mobile'] = new_mobile
                if photo_data is not None:
                    st.session_state.user['photo'] = photo_data
                elif remove_photo:
                    st.session_state.user['photo'] = None
                st.success("Profile updated!")
                st.rerun()

        # Settings Section
        st.subheader("Settings")
        with st.form("settings"):
            languages = ["English", "Spanish"]
            current_lang = user.get('language', 'English')
            lang_index = languages.index(current_lang) if current_lang in languages else 0
            language = st.selectbox("Language", languages, index=lang_index)

            themes = ["light", "dark"]
            current_theme = user.get('theme', 'light')
            theme_index = themes.index(current_theme) if current_theme in themes else 0
            theme = st.selectbox("Theme", themes, index=theme_index)
            settings_submitted = st.form_submit_button("Save Settings")
            if settings_submitted:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                c.execute("UPDATE users SET language=?, theme=? WHERE id=?", (language, theme, user_id))
                conn.commit()
                conn.close()

                # Update session state
                st.session_state.user['language'] = language
                st.session_state.user['theme'] = theme
                st.success("Settings saved!")
                st.rerun()

        # Logout Section
        st.subheader("Account")
        if st.button("Logout"):
            st.session_state.user = None
            st.success("Logged out successfully!")
            st.rerun()
    else:
        st.error("Please log in to view your profile.")
