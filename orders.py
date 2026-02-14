import streamlit as st
import sqlite3

def init_orders_db():
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS orders
                 (id INTEGER PRIMARY KEY, user_id INTEGER, items TEXT, total REAL, status TEXT, payment_method TEXT)''')
    # Add column if not exist
    try:
        c.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()
def show_orders():
    st.header("Order & Payment Status")
    if st.session_state.user:
        user_id = st.session_state.user['id']
        conn = sqlite3.connect('orders.db')
        c = conn.cursor()
        c.execute("SELECT * FROM orders WHERE user_id=?", (user_id,))
        orders = c.fetchall()
        conn.close()

        if orders:
            for order in orders:
                st.subheader(f"Order ID: {order[0]}")
                st.write(f"Items: {order[2]}")
                st.write(f"Total: ${order[3]}")
                st.write(f"Status: {order[4]}")
        else:
            st.write("No orders found.")
    else:
        st.error("Please log in to view your orders.")

init_orders_db()
