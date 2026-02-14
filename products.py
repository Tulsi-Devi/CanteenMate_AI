'' 
import streamlit as st
import sqlite3
from chatbot import show_chatbot
from voice import show_voice_assistant

# Sample products data
products = [
    {"name": "Burger", "price": 5.99, "description": "Delicious beef burger", "image": "https://via.placeholder.com/150?text=Burger", "category": "Lunch"},
    {"name": "Pizza", "price": 8.99, "description": "Cheesy pizza with toppings", "image": "https://via.placeholder.com/150?text=Pizza", "category": "Lunch"},
    {"name": "Salad", "price": 4.99, "description": "Fresh green salad", "image": "https://via.placeholder.com/150?text=Salad", "category": "Lunch"},
    {"name": "Pasta", "price": 7.99, "description": "Creamy Alfredo pasta", "image": "https://via.placeholder.com/150?text=Pasta", "category": "Lunch"},
    {"name": "Soda", "price": 2.99, "description": "Refreshing cola soda", "image": "https://via.placeholder.com/150?text=Soda", "category": "Beverages"},
    {"name": "Coffee", "price": 3.49, "description": "Hot brewed coffee", "image": "https://via.placeholder.com/150?text=Coffee", "category": "Beverages"},
    {"name": "Juice", "price": 2.49, "description": "Fresh orange juice", "image": "https://via.placeholder.com/150?text=Juice", "category": "Beverages"},
    {"name": "Chips", "price": 1.99, "description": "Crispy potato chips", "image": "https://via.placeholder.com/150?text=Chips", "category": "Snacks"},
    {"name": "Nuts", "price": 3.49, "description": "Mixed roasted nuts", "image": "https://via.placeholder.com/150?text=Nuts", "category": "Snacks"},
    {"name": "Chocolate Bar", "price": 2.49, "description": "Sweet chocolate snack", "image": "https://via.placeholder.com/150?text=Chocolate+Bar", "category": "Desserts"},
    {"name": "Cookies", "price": 3.99, "description": "Baked chocolate chip cookies", "image": "https://via.placeholder.com/150?text=Cookies", "category": "Desserts"},
    {"name": "Ice Cream", "price": 4.99, "description": "Vanilla ice cream scoop", "image": "https://via.placeholder.com/150?text=Ice+Cream", "category": "Desserts"},
    {"name": "Sandwich", "price": 4.49, "description": "Fresh turkey sandwich", "image": "https://via.placeholder.com/150?text=Sandwich", "category": "Breakfast"},
    {"name": "Pancakes", "price": 5.99, "description": "Fluffy pancakes with syrup", "image": "https://via.placeholder.com/150?text=Pancakes", "category": "Breakfast"},
    {"name": "Eggs", "price": 3.99, "description": "Scrambled eggs", "image": "https://via.placeholder.com/150?text=Eggs", "category": "Breakfast"}
]

# Group products by category
categories = {}
for product in products:
    cat = product['category']
    if cat not in categories:
        categories[cat] = []
    categories[cat].append(product)

def show_products():
    st.header("Product Details")

    # Top buttons for Chatbot, Voice
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🤖 Chatbot", key="chatbot_button"):
            st.session_state.page = "Chatbot"
            st.rerun()
    with col2:
        if st.button("🎤 Voice", key="voice_button"):
            st.session_state.page = "Voice"
            st.rerun()

    # Create tabs for each category
    tab_names = list(categories.keys())
    tabs = st.tabs(tab_names)

    for tab, cat in zip(tabs, tab_names):
        with tab:
            st.subheader(f"{cat} Menu")
            cat_products = categories[cat]
            cols = st.columns(2)
            for i, product in enumerate(cat_products):
                with cols[i % 2]:
                    st.image(product["image"], width=150)
                    st.subheader(product["name"])
                    st.write(f"Price: ${product['price']}")
                    st.write(product["description"])
                    if st.button(f"Add {product['name']} to Cart", key=f"{cat}_{product['name']}"):
                        if 'cart' not in st.session_state:
                            st.session_state.cart = []
                        # Check if product already in cart
                        found = False
                        for item in st.session_state.cart:
                            if item['name'] == product['name']:
                                item['quantity'] += 1
                                found = True
                                break
                        if not found:
                            st.session_state.cart.append({**product, 'quantity': 1})
                        st.success(f"{product['name']} added to cart!")

    # View Cart below products
    if 'cart' in st.session_state and st.session_state.cart:
        st.header("Your Cart")
        for i, item in enumerate(st.session_state.cart):
            col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
            with col1:
                st.write(item['name'])
            with col2:
                quantity = st.number_input(f"Qty {item['name']}", min_value=1, value=item['quantity'], key=f"qty_{i}")
                st.session_state.cart[i]['quantity'] = quantity
            with col3:
                st.write(f"${item['price'] * quantity:.2f}")
            with col4:
                if st.button("Remove", key=f"remove_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()
            with col5:
                st.write("")  # Spacer

        total = sum(item['price'] * item['quantity'] for item in st.session_state.cart)
        st.write(f"**Total: ${total:.2f}**")

        # Payment method selection
        payment_method = st.selectbox("Select Payment Method", ["GPay", "PhonePe", "Phone Number", "Scan QR", "Cash on Delivery"], key="payment_method")

        if st.button("Place Order", key="place_order"):
            # Save order to database
            if st.session_state.user:
                user_id = st.session_state.user['id']
                items = ', '.join([f"{item['name']} x{item['quantity']}" for item in st.session_state.cart])
                total = sum(item['price'] * item['quantity'] for item in st.session_state.cart)
                conn = sqlite3.connect('orders.db')
                c = conn.cursor()
                c.execute("INSERT INTO orders (user_id, items, total, status, payment_method) VALUES (?, ?, ?, ?, ?)",
                          (user_id, items, total, "Pending", payment_method))
                conn.commit()
                conn.close()
                st.success("Order placed successfully!")
                st.session_state.cart = []
            else:
                st.error("Please log in to place an order.")
    else:
        st.info("Cart is empty")


