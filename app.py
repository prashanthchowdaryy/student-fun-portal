import streamlit as st
import mysql.connector
import random
from gtts import gTTS
from io import BytesIO

# ---------------- DB CONFIG ----------------
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "PK12345678",
    "database": "college",
    "auth_plugin": "mysql_native_password"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# ---------------- SESSION STATE ----------------
if "role" not in st.session_state:
    st.session_state.role = "student"   # student | admin

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Student Fun Portal",
    page_icon="😄",
    layout="centered"
)

# ---------------- STYLE ----------------
st.markdown("""
<style>
.stButton > button {
    border-radius: 12px;
    padding: 8px 25px;
    font-weight: bold;
}
.title-box {
    background: linear-gradient(135deg,#0f172a,#1e293b);
    padding: 1rem;
    border-radius: 14px;
    border: 1px solid #334155;
}
</style>
""", unsafe_allow_html=True)

# ---------------- JOKES ----------------
JOKES = [
    "Hey {name}, even Python executes faster than your assignments.",
    "{name}, your code runs… but only because the compiler feels bad.",
    "Breaking news: {name} just debugged the wrong bug again.",
    "{name}, your coffee works harder than your brain today.",
    "Legend says {name} still thinks semicolon is optional in Python.",
    "If bugs gave marks, {name} would top the university."
]

# ---------------- SIDEBAR (ADMIN LOGIN) ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

with st.sidebar:
    st.title("🔐 Admin Panel")

    if st.session_state.role == "student":
        if st.checkbox("Admin login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.button("Login"):
                if u == ADMIN_USER and p == ADMIN_PASS:
                    st.session_state.role = "admin"
                    st.success("Logged in as admin ✅")
                else:
                    st.error("Invalid credentials")
    else:
        st.success("Admin mode ✅")
        if st.button("Logout"):
            st.session_state.role = "student"

# ---------------- MAIN TITLE ----------------
st.markdown("""
<div class="title-box">
<h2>🎓 Student Fun Portal</h2>
<p>Enter student details → Store in MySQL → Get roasted 😄</p>
</div>
""", unsafe_allow_html=True)

# ---------------- TABS ----------------
tabs = ["✨ New Entry"]
if st.session_state.role == "admin":
    tabs.append("📜 History")

tab_objects = st.tabs(tabs)

# ================= TAB 1: NEW ENTRY =================
with tab_objects[0]:
    st.subheader("Add Student")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=100, value=18)
    with col2:
        branch = st.text_input("Branch (CSE / IT / ECE)")

    if st.button("Submit ✅"):
        if name.strip() == "" or branch.strip() == "":
            st.error("Name and Branch are required")
        else:
            joke = random.choice(JOKES).format(name=name.strip())

            # Save to DB
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO student_web (name, age, branch, joke) VALUES (%s,%s,%s,%s)",
                (name.strip(), age, branch.strip().upper(), joke)
            )
            conn.commit()
            cur.close()
            conn.close()

            st.success("✅ Data stored successfully!")

            st.markdown("### 🤣 Your Personalized Joke")
            st.write(joke)

            # Generate MP3
            tts = gTTS(joke, lang="en")
            audio = BytesIO()
            tts.write_to_fp(audio)
            audio.seek(0)

            st.audio(audio, format="audio/mp3")
            st.download_button(
                "⬇️ Download Joke as MP3",
                data=audio,
                file_name=f"{name}_joke.mp3",
                mime="audio/mp3"
            )

# ================= TAB 2: HISTORY (ADMIN ONLY) =================
if st.session_state.role == "admin":
    with tab_objects[1]:
        st.subheader("📜 Student History")

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT id,name,age,branch,joke FROM student_web ORDER BY id DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            st.info("No records found.")
        else:
            table = []
            for r in rows:
                table.append({
                    "ID": r[0],
                    "Name": r[1],
                    "Age": r[2],
                    "Branch": r[3],
                    "Joke": (r[4] or "")[:120]  # ✅ FIXED NoneType bug
                })

            st.table(table)

            last = rows[0]
            st.markdown("### 🔁 Last Entry")
            st.write(f"**{last[1]} ({last[3]})** → {last[4]}")
