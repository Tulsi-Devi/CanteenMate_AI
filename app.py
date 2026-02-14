
import streamlit as st
from auth import login, register
from profile import show_profile
from products import show_products
from orders import show_orders
from chatbot import show_chatbot
from voice import show_voice_assistant
import sqlite3
import pandas as pd
from datetime import datetime
from products import categories

def show_dashboard():
    st.header("Dashboard")
    if st.session_state.user:
        user = st.session_state.user
        user_id = user['id']

        tab1, tab2, tab3, tab4 = st.tabs(["User Statistics", "Recent Orders", "Quick Actions", "Notifications"])

        with tab1:
            st.subheader("User Statistics")
            st.write(f"Username: {user['username']}")
            st.write(f"Email: {user['email']}")
            # Add more stats if needed

        with tab2:
            st.subheader("Recent Orders")
            conn = sqlite3.connect('orders.db')
            c = conn.cursor()
            c.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 5", (user_id,))
            orders = c.fetchall()
            conn.close()

            if orders:
                for order in orders:
                    st.write(f"Order ID: {order[0]} - Items: {order[2]} - Total: ${order[3]} - Status: {order[4]}")
            else:
                st.write("No recent orders.")

        with tab3:
            st.subheader("Quick Actions")
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("View Products"):
                    st.session_state.page = "Products"
                    st.rerun()
            with col2:
                if st.button("Place Order"):
                    st.session_state.page = "Orders"
                    st.rerun()
            with col3:
                if st.button("View Profile"):
                    st.session_state.page = "Profile"
                    st.rerun()

        with tab4:
            st.subheader("Notifications")
            st.write("No new notifications.")
    else:
        st.error("Please log in to view the dashboard.")

def main():
    st.title("CanteenMate AI")

    if 'user' not in st.session_state:
        st.session_state.user = None

    if st.session_state.user is None:
        menu = ["Login", "Register"]
        choice = st.sidebar.selectbox("Menu", menu)

        if choice == "Login":
            login()
        elif choice == "Register":
            register()
    else:
        user = st.session_state['user']

        # Apply user theme
        theme = user.get('theme', 'light')
        if theme == 'dark':
            st.markdown("""
            <style>
            body {background-color: #333; color: white;}
            .stApp {background-color: #333; color: white;}
            </style>
            """, unsafe_allow_html=True)
        # For light, use default

        st.sidebar.success(f"Welcome {user['username']}")
        page = st.sidebar.radio("Navigation", ["Dashboard", "Profile", "Products", "Orders", "AI Assistant"])

        st.markdown("<div class='main-card'>", unsafe_allow_html=True)

        products = pd.DataFrame([{'Product': p['name'], 'Price': p['price']} for cat in categories.values() for p in cat])
        conn = sqlite3.connect('orders.db')
        c = conn.cursor()

        if page == "Dashboard":
            st.title("📊 Dashboard Overview")
            col1, col2 = st.columns(2)
            col1.metric("Total Products", len(products))

            c.execute("SELECT COUNT(*) FROM orders WHERE user_id=?", (user['id'],))
            total_orders = c.fetchone()[0]
            col2.metric("My Orders", total_orders)

        elif page == "Profile":
            show_profile()

        elif page == "Products":
            show_products()

        elif page == "Orders":
            st.title("📦 My Orders")
            c.execute("SELECT items, total, status FROM orders WHERE user_id=?", (user['id'],))
            orders = c.fetchall()
            if orders:
                df = pd.DataFrame(orders, columns=["Product", "Price", "Payment Status"])
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No orders yet.")

        elif page == "Chatbot":
            show_chatbot()

        elif page == "Voice":
            show_voice_assistant()

        elif page == "AI Assistant":
            show_ai_assistant()

        st.markdown("</div>", unsafe_allow_html=True)
        conn.close()

if __name__ == "__main__":
    main()
