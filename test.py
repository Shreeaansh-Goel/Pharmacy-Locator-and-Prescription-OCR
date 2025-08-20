import streamlit as st
from fpdf import FPDF
import base64
import requests
import cv2
import numpy as np
import pytesseract
from PIL import Image
from streamlit_extras.stateful_button import button
import unicodedata
import google.generativeai as genai
import sqlite3
import hashlib
from datetime import datetime

# Database setup
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT, created_at DATETIME)''')
    c.execute('''CREATE TABLE IF NOT EXISTS search_history
                 (username TEXT, medicine TEXT, search_date DATETIME,
                  FOREIGN KEY (username) REFERENCES users(username))''')
    conn.commit()
    conn.close()

# Initialize Google Gemini Pro
genai.configure(api_key="************************")
generation_config = {
    "temperature": 1,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 8192,
    "response_mime_type": "text/plain",
}

modell = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    generation_config=generation_config,
)

# Authentication functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        hashed_pw = hash_password(password)
        c.execute('INSERT INTO users VALUES (?, ?, ?)', 
                 (username, hashed_pw, datetime.now()))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def verify_user(username, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('SELECT password FROM users WHERE username = ?', (username,))
    result = c.fetchone()
    conn.close()
    if result and result[0] == hash_password(password):
        return True
    return False

def save_search_history(username, medicine):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('INSERT INTO search_history VALUES (?, ?, ?)',
              (username, medicine, datetime.now()))
    conn.commit()
    conn.close()

def get_search_history(username):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''SELECT medicine, search_date FROM search_history 
                 WHERE username = ? ORDER BY search_date DESC''', (username,))
    history = c.fetchall()
    conn.close()
    return history

def inputmed(content):
    prompt = f"""
    This is the content {content}, Can you summarize it and provide:
    1. List of medicines
    2. Dosage information
    3. Potential side effects
    4. Important precautions
    """
    response = modell.generate_content(prompt)
    return response.text

def get_health_tips():
    prompt = """Provide 3 general health tips for maintaining good health and wellness."""
    response = modell.generate_content(prompt)
    return response.text

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def download_image(url, filename):
    r = requests.get(url)
    with open(filename, 'wb') as out_file:
        out_file.write(r.content)

def process_image(img_path):
    img = cv2.imread(img_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    kernel = np.ones((1, 1), np.uint8)
    img = cv2.dilate(img, kernel, iterations=1)
    img = cv2.erode(img, kernel, iterations=1)
    cv2.imwrite("removed_noise.png", img)
    cv2.imwrite(img_path, img)
    result = pytesseract.image_to_string(Image.open(img_path))
    return result

def replace_special_characters(text):
    return unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')

def main():
    init_db()
    st.title("Medicine Information System")
    image_path = "login_signup.jpg"
    st.sidebar.image(image_path, use_column_width=True)
    # Session state initialization
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None

    # Login/Signup Section
    if not st.session_state.logged_in:
        st.subheader("Login/Signup")
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login"):
                if verify_user(login_username, login_password):
                    st.session_state.logged_in = True
                    st.session_state.username = login_username
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")

        with tab2:
            new_username = st.text_input("Choose Username", key="new_username")
            new_password = st.text_input("Choose Password", type="password", key="new_password")
            if st.button("Sign Up"):
                if create_user(new_username, new_password):
                    st.success("Account created successfully! Please login.")
                else:
                    st.error("Username already exists")

    else:
        st.write(f"Welcome, {st.session_state.username}!")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.rerun()

        tab1, tab2, tab3 = st.tabs(["Prescription OCR", "Health Tips", "Search History"])

        with tab1:
            st.subheader("Prescription OCR")
            image_path = "home471.jpg"
            st.image(image_path,use_column_width=True)
            url = st.text_input("Enter prescription image URL:")
            
            if button("Download and Process Image", key="button1"):
                if url:
                    filename = 'downloaded_image.jpg'
                    download_image(url, filename)
                    st.image(filename, caption='Downloaded Image', use_column_width=True)

                    extracted_text = process_image(filename)
                    cleaned_text = replace_special_characters(extracted_text)
                    
                    st.write("Extracted and Analyzed Information:")
                    analysis = inputmed(cleaned_text)
                    st.info(analysis)
                    
                    # Save to search history
                    save_search_history(st.session_state.username, cleaned_text[:100])  # Save first 100 chars

                    # PDF Export
                    if st.button("Export to PDF"):
                        pdf = FPDF()
                        pdf.add_page()
                        pdf.set_font('Arial', 'B', 12)
                        pdf.multi_cell(0, 10, f"Prescription Analysis\n\n{analysis}")
                        pdf_output = pdf.output(dest="S").encode("latin-1")
                        st.download_button(
                            "Download PDF",
                            pdf_output,
                            "prescription_analysis.pdf",
                            "application/pdf"
                        )

        with tab2:
            st.subheader("Health Tips")
            if st.button("Get Daily Health Tips"):
                tips = get_health_tips()
                st.info(tips)

        with tab3:
            st.subheader("Your Search History")
            history = get_search_history(st.session_state.username)
            if history:
                for med, date in history:
                    st.write(f"**{date}**: {med}")
            else:
                st.write("No search history found")

if __name__ == "__main__":
    main()