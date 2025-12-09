import streamlit as st
import mysql.connector
import random
import os
from urllib.parse import urlparse
from gtts import gTTS
import tempfile

st.set_page_config(
    page_title="Student Fun Portal",
    page_icon="🎓",
    layout="wide"
)

# ---------------- DATABASE ----------------
def get_db():
    db_url = os.getenv("MYSQL_PUBLIC_URL")
    if not db_url:
        raise ValueError("MYSQL_PUBLIC_URL not found in environment variables")

    url = urlparse(db_url)

    return mysql.connector.connect(
        host=url.hostname,
        user=url.username,
        password=url.password,
        database=url.path.lstrip("/"),
        port=url.port
    )

def create_table():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            age INT,
            branch VARCHAR(50),
            joke TEXT
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

# ---------------- JOKES ----------------
JOKES = [
    "{name} from {branch} thinks Ctrl+C solves career problems.",
    "{name} debugs more than they code.",
    "Legend says {name} still thinks semicolons work in Python.",
    "{name} runs code once and calls it production.",
    "{name} from {branch} trusts ChatGPT more than lecturers."
]

def generate_joke(name, branch):
    return random.choice(JOKES).format(name=name, branch=branch)

def text_to_audio(text):
    tts = gTTS(text)
    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp.name)
    return temp.name

# ---------------- AUTH ----------------
def admin_login():
    st.sidebar.subheader("🔐 Admin Login")
    user = st.sidebar.text_input("Username")
    pwd = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("Login"):
        if user == st.secrets["ADMIN_USER"] and pwd == st.secrets["ADMIN_PASS"]:
            st.session_state["admin"] = True
            st.sidebar.success("Logged in ✅")
        else:
            st.sidebar.error("Invalid credentials ❌")

# ---------------- UI ----------------
st.title("🎓 Student Fun Portal")
st.caption("Enter details → Store in MySQL → Get roasted 😈")

create_table()

# Sidebar
if "admin" not in st.session_state:
    admin_login()
else:
    st.sidebar.success("Admin Mode ✅")
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

# Form
st.subheader("➕ Add Student")

col1, col2 = st.columns(2)
with col1:
    name = st.text_input("Name")
with col2:
    branch = st.text_input("Branch (CSE / IT / ECE)")

age = st.number_input("Age", min_value=16, max_value=60, value=18)

if st.button("Submit ✅"):
    if not name or not branch:
        st.warning("Fill all fields 😐")
    else:
        joke = generate_joke(name, branch)
        audio = text_to_audio(joke)

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO students (name, age, branch, joke) VALUES (%s, %s, %s, %s)",
            (name, age, branch, joke)
        )
        conn.commit()
        cur.close()
        conn.close()

        st.success("Stored successfully ✅")
        st.markdown(f"### 🤣 {joke}")
        st.audio(audio)
        st.download_button(
            "⬇ Download MP3",
            open(audio, "rb"),
            f"{name}_joke.mp3"
        )

# History
if st.session_state.get("admin"):
    st.subheader("📜 Student History")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT name, branch, age, joke FROM students ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    for r in rows:
        st.write(f"**{r[0]} ({r[1]}, {r[2]})** → {r[3]}")
