import streamlit as st
import requests
import random
import pandas as pd
import plotly.express as px
from datetime import datetime
import time
import re

st.set_page_config(page_title="Fraud Intelligence Platform", layout="wide")

# ======================================================
# PASSWORD VALIDATION
# ======================================================
def is_strong_password(password):
    if (len(password) >= 8 and
        re.search(r"[A-Z]", password) and
        re.search(r"[a-z]", password) and
        re.search(r"[0-9]", password) and
        re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)):
        return True
    return False

# ======================================================
# SESSION STATE INITIALIZATION
# ======================================================
if "users" not in st.session_state:
    st.session_state.users = {
        "admin": {
            "password": "Admin@123",
            "role": "admin",
            "first_login": False
        }
    }

if "transactions" not in st.session_state:
    st.session_state.transactions = []

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

if "role" not in st.session_state:
    st.session_state.role = None

if "live_running" not in st.session_state:
    st.session_state.live_running = False

if "force_password_change" not in st.session_state:
    st.session_state.force_password_change = False

# ======================================================
# LOGIN
# ======================================================
def login():
    st.title("🔐 Fraud Intelligence System Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        users = st.session_state.users

        if username in users and users[username]["password"] == password:

            if users[username]["first_login"]:
                st.session_state.username = username
                st.session_state.force_password_change = True
                st.warning("⚠ First login detected. Please change your password.")
                st.rerun()

            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.role = users[username]["role"]
            st.success("Login Successful")
            st.rerun()

        else:
            st.error("Invalid Credentials")

# ======================================================
# PASSWORD CHANGE
# ======================================================
def change_password_page():
    st.title("🔐 Change Your Password")

    new_password = st.text_input("New Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")

    if st.button("Update Password"):

        if new_password != confirm_password:
            st.error("Passwords do not match")
            return

        if not is_strong_password(new_password):
            st.error("""
Password must contain:
• At least 8 characters  
• 1 uppercase letter  
• 1 lowercase letter  
• 1 number  
• 1 special character  
""")
            return

        st.session_state.users[st.session_state.username]["password"] = new_password
        st.session_state.users[st.session_state.username]["first_login"] = False

        st.session_state.force_password_change = False
        st.session_state.logged_in = True
        st.session_state.role = st.session_state.users[st.session_state.username]["role"]

        st.success("Password updated successfully!")
        st.rerun()

# ======================================================
# USER CREATION (ADMIN ONLY)
# ======================================================
def create_user_page():
    st.subheader("➕ Create New User")

    new_username = st.text_input("New Username")
    new_password = st.text_input("Temporary Password", type="password")
    role = st.selectbox("Select Role", ["user", "admin"])

    if st.button("Create User"):
        if new_username in st.session_state.users:
            st.error("User already exists!")
        else:
            st.session_state.users[new_username] = {
                "password": new_password,
                "role": role,
                "first_login": True
            }
            st.success(f"User '{new_username}' created successfully!")

    st.divider()

    st.subheader("👥 Existing Users")
    user_df = pd.DataFrame([
        {"Username": u, "Role": info["role"]}
        for u, info in st.session_state.users.items()
    ])
    st.dataframe(user_df)

# ======================================================
# LIVE TRANSACTION GENERATOR
# ======================================================
def generate_transaction():
    amount = random.uniform(100, 50000)
    time_value = random.uniform(0, 100000)

    features = [time_value]
    for _ in range(28):
        features.append(random.uniform(-2, 2))
    features.append(amount)

    response = requests.post(
        "http://127.0.0.1:8000/predict",
        json={"features": features}
    )

    result = response.json()

    return {
        "Time": datetime.now(),
        "User": "LIVE_STREAM",
        "Amount": amount,
        "Status": result["Fraud Status"],
        "Risk Score": result["Risk Score"]
    }

# ======================================================
# ADMIN DASHBOARD
# ======================================================
def admin_dashboard():

    st.title("👑 Admin Fraud Monitoring Control Room")

    page = st.sidebar.radio("Admin Menu", [
        "📊 Monitoring Dashboard",
        "➕ Create User"
    ])

    if page == "➕ Create User":
        create_user_page()
        return

    colA, colB = st.sidebar.columns(2)

    if colA.button("▶ Start Live"):
        st.session_state.live_running = True

    if colB.button("⏹ Stop Live"):
        st.session_state.live_running = False

    if st.session_state.live_running:
        new_txn = generate_transaction()
        st.session_state.transactions.append(new_txn)
        time.sleep(1)
        st.rerun()

    df = pd.DataFrame(st.session_state.transactions)

    col1, col2, col3 = st.columns(3)

    total_txn = len(df)
    total_fraud = len(df[df["Status"] == "High Risk Fraud"]) if not df.empty else 0
    fraud_rate = (total_fraud / total_txn * 100) if total_txn > 0 else 0

    col1.metric("Total Transactions", total_txn)
    col2.metric("High Risk Fraud", total_fraud)
    col3.metric("Fraud Rate %", f"{fraud_rate:.2f}")

    if not df.empty:
        colX, colY = st.columns(2)

        with colX:
            fig1 = px.line(df, x="Time", y="Risk Score", title="Risk Score Trend")
            st.plotly_chart(fig1, use_container_width=True)

        with colY:
            fig2 = px.pie(df, names="Status", title="Fraud Distribution")
            st.plotly_chart(fig2, use_container_width=True)

        st.subheader("🚨 Fraud Alerts")
        fraud_df = df[df["Status"] == "High Risk Fraud"]
        st.dataframe(fraud_df.tail(10))

# ======================================================
# USER PAGE
# ======================================================
def user_page():

    st.title(f"💳 Welcome {st.session_state.username}")

    amount = st.number_input("Transaction Amount (₹)", min_value=0.0)
    time_val = st.number_input("Transaction Time (seconds)", min_value=0.0)

    if st.button("Analyze Risk"):

        features = [time_val]
        for _ in range(28):
            features.append(random.uniform(-2, 2))
        features.append(amount)

        response = requests.post(
            "http://127.0.0.1:8000/predict",
            json={"features": features}
        )

        result = response.json()

        risk = result["Risk Score"]
        status = result["Fraud Status"]

        if status == "High Risk Fraud":
            st.error("🚨 HIGH RISK FRAUD")
        elif status == "Medium Risk":
            st.warning("⚠ Medium Risk")
        else:
            st.success("✅ Safe Transaction")

        st.progress(risk / 100)

        st.session_state.transactions.append({
            "Time": datetime.now(),
            "User": st.session_state.username,
            "Amount": amount,
            "Status": status,
            "Risk Score": risk
        })

# ======================================================
# MAIN
# ======================================================
if st.session_state.force_password_change:
    change_password_page()
    st.stop()

if not st.session_state.logged_in:
    login()
else:

    st.sidebar.title("🏦 Fraud Intelligence Platform")
    st.sidebar.write(f"👤 {st.session_state.username}")
    st.sidebar.write(f"Role: {st.session_state.role}")

    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.role = None
        st.rerun()

    if st.session_state.role == "admin":
        admin_dashboard()
    else:
        user_page()