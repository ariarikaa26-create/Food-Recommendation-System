import streamlit as st
import pandas as pd
from sklearn.linear_model import LinearRegression
import os

# ================== PAGE CONFIG ==================
st.set_page_config(
    page_title="Food Recommendation System",
    page_icon="🍽",
    layout="wide"
)

# ================== GLOBAL UI STYLES ==================
st.markdown("""
<style>

/* FULL BACKGROUND */
.stApp {
    background: linear-gradient(135deg, #fbc2eb, #a6c1ee);
    font-family: 'Segoe UI', sans-serif;
}

/* REMOVE WHITE CONTENT BG */
.block-container {
    background: transparent;
    padding-top: 30px;
}

/* HEADINGS */
h1, h2, h3, h4 {
    color: #2c2c2c;
}

/* BUTTONS */
div.stButton > button {
    background: linear-gradient(to right, #ff512f, #dd2476);
    color: white;
    border-radius: 10px;
    padding: 10px 22px;
    font-size: 16px;
    border: none;
}
div.stButton > button:hover {
    opacity: 0.9;
}

/* INPUTS */
input, select {
    border-radius: 8px !important;
}

</style>
""", unsafe_allow_html=True)

# ================= FILE PATH ===================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "restaurantsB.csv")

# ================= USERS =======================
users = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "1234", "role": "user"}
}

# ================= SESSION =====================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = ""

# ================= LOGIN PAGE ==================
def login_page():
    st.markdown("<h1>🔐 Food Recommendation Login</h1>", unsafe_allow_html=True)
    st.markdown("<p>Login to explore the best restaurants 🍽️</p>", unsafe_allow_html=True)

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in users and users[username]["password"] == password:
            st.session_state.logged_in = True
            st.session_state.role = users[username]["role"]
            st.success("Login Successful")
            st.rerun()
        else:
            st.error("Invalid Credentials")

if not st.session_state.logged_in:
    login_page()
    st.stop()

# ================= HEADER ======================
st.markdown("""
<div style="
    background: linear-gradient(to right, #ff512f, #dd2476);
    padding: 25px;
    border-radius: 16px;
    text-align: center;
    color: white;
    font-size: 28px;
    font-weight: bold;
    box-shadow:0 10px 25px rgba(0,0,0,0.2);
">
    🍽 Smart Food Recommendation System
    <div style="font-size:16px; margin-top:6px;">
        Find the best restaurants based on your preferences
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

# ================= LOAD DATA ===================
df = pd.read_csv(DATA_PATH)
df = df[df["rating"] <= 5]

df["avg_cost_for_two"] = pd.to_numeric(df["avg_cost_for_two"], errors="coerce")
df["votes"] = pd.to_numeric(df["votes"], errors="coerce")
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
df = df.dropna()

# ================= ML MODEL ====================
X = df[["avg_cost_for_two", "votes"]]
y = df["rating"]

model = LinearRegression()
model.fit(X, y)

# ================= LOGOUT ======================
if st.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.role = ""
    st.rerun()

# ==================================================
# ================= USER PANEL =====================
# ==================================================
if st.session_state.role == "user":

    st.markdown("<h4 style='opacity:0.8;'>👋 Welcome! Let’s find a great place to eat 🍽️</h4>", unsafe_allow_html=True)
    st.markdown("## 🔍 Find Best Restaurants For You")

    # Glass style preferences card
    st.markdown("""
    <div style="
        background: rgba(255,255,255,0.75);
        backdrop-filter: blur(8px);
        padding:30px;
        border-radius:18px;
        box-shadow:0 10px 25px rgba(0,0,0,0.15);
        margin-bottom:25px;
    ">
    <h3>🔍 Enter Your Preferences</h3>
    <p style="opacity:0.7;">Choose city, budget and votes to get best recommendations</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        city = st.selectbox("📍 City", sorted(df["city"].unique()))
        cost = st.number_input("💰 Budget for Two", min_value=100, step=50)

    with col2:
        votes = st.number_input("⭐ Expected Votes", min_value=1, step=10)

    st.markdown("<p style='opacity:0.7;'>Click below to discover top restaurants 👇</p>", unsafe_allow_html=True)

    if st.button("🍴 Get Recommendations"):
        prediction = model.predict([[cost, votes]])
        rating = round(prediction[0], 2)
        st.success(f"⭐ Expected Restaurant Rating: {rating}")

        city_df = df[df["city"] == city].copy()
        city_df["budget_diff"] = abs(city_df["avg_cost_for_two"] - cost)

        recommended = city_df.sort_values(
            by=["budget_diff", "rating"],
            ascending=[True, False]
        ).head(5)

        st.markdown("### 🍽 Recommended Restaurants")

        for _, row in recommended.iterrows():
            st.markdown(f"""
            <div style="
                background:white;
                padding:22px;
                border-radius:16px;
                margin-bottom:18px;
                box-shadow:0 12px 30px rgba(0,0,0,0.15);
                border-left:6px solid #ff512f;
            ">
                <h4>🍴 {row['restaurant_name']}</h4>
                <p>🍽 <b>Cuisine:</b> {row['cuisines']}</p>
                <p>💰 <b>Cost for Two:</b> ₹{row['avg_cost_for_two']}</p>
                <p>⭐ <b>Rating:</b> {row['rating']}</p>
            </div>
            """, unsafe_allow_html=True)

# ==================================================
# ================= ADMIN PANEL ====================
# ==================================================
elif st.session_state.role == "admin":

    st.markdown("## 🛠 Admin Dashboard")

    st.markdown("""
    <div style="
        background:#fff3e0;
        padding:25px;
        border-radius:16px;
        box-shadow:0 6px 15px rgba(0,0,0,0.15);
        margin-bottom:20px;
    ">
    <h3>➕ Add New Restaurant</h3>
    </div>
    """, unsafe_allow_html=True)

    restaurant_name = st.text_input("Restaurant Name")
    city = st.text_input("City")
    cuisines = st.text_input("Cuisines")

    col1, col2 = st.columns(2)
    with col1:
        avg_cost_for_two = st.number_input("Avg Cost for Two", min_value=100, step=50)
        votes = st.number_input("Votes", min_value=1, step=10)
    with col2:
        rating = st.slider("Rating", 1.0, 5.0, 4.0)
        rest_type = st.selectbox("Restaurant Type", ["Cafe", "Casual Dining", "Fine Dining"])

    price_category = st.selectbox("Price Category", ["Low", "Mid", "Premium"])
    online_order = st.selectbox("Online Order", ["Yes", "No"])
    table_booking = st.selectbox("Table Booking", ["Yes", "No"])

    if st.button("✅ Add Restaurant"):
        df = pd.read_csv(DATA_PATH)
        new_id = df["restaurant_id"].max() + 1

        new_row = {
            "restaurant_id": new_id,
            "restaurant_name": restaurant_name,
            "city": city,
            "cuisines": cuisines,
            "avg_cost_for_two": avg_cost_for_two,
            "rating": rating,
            "votes": votes,
            "rest_type": rest_type,
            "price_category": price_category,
            "online_order": online_order,
            "table_booking": table_booking
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(DATA_PATH, index=False)

        st.success("🎉 Restaurant Added Successfully")
