import cv2
import numpy as np
import streamlit as st
import pytesseract
from PIL import Image
import re
import pandas as pd
st.sidebar.header("⚙️ Controls")
st.set_page_config(
    page_title="Invitation Analyzer",
    page_icon="📄",
    layout="wide",
    # initial_sidebar_state=st.session_state.sidebar_state
)
st.markdown("""
<style>
.stApp {
    background: 
        linear-gradient(rgba(0,0,0,0.7), rgba(0,0,0,0.7)),
        url("https://images.unsplash.com/photo-1492724441997-5dc865305da7");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
h1, h2, h3, h4, h5, h6, p, span, label {
    color: white !important;
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
.block-container {
    background: rgba(0, 0, 0, 0.5);
    padding: 2rem;
    border-radius: 15px;
    backdrop-filter: blur(8px);
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
    <h1 style='text-align: center; color: #4CAF50;'>
        Invitation Analyzer
    </h1>
    <p style='text-align: center; font-size:18px;'>
        Extract Category, Date & Time from Invitations using OCR
    </p>
    <hr>
""", unsafe_allow_html=True)

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: white;
}
</style>
""", unsafe_allow_html=True)

def preprocess_image(img):
    # Convert PIL → OpenCV
    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    # Grayscale
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

    # Threshold
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

    return thresh

uploaded_file = st.file_uploader("Upload Invitation Image", type=["jpg", "png", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file)
    processed = preprocess_image(image)
    show_processed = st.sidebar.checkbox("Show Processed Image", False)
    if show_processed:
        st.image(processed, caption="Processed Image")
    col1, col2 = st.columns([2, 2])

    with col1:
        st.image(image, caption="Uploaded Image", width=450)
    with col2:
        text = pytesseract.image_to_string(processed)
        st.subheader("🖇️ Extracted Text")
        st.write(text)

    def clean_text(text):
        text = text.lower()
        text = text.replace("–", "-").replace("—", "-").replace("-", " ")
        text = text.replace("al", "ai")
        text = re.sub(r'[=@©]', '', text)
        # text = text.replace(":", ": ")
        text = text.lower()
        text = text.replace("at", " ")     # remove "AT"
        text = text.replace(".", ":")
        text = text.replace("fair", "")   # removes "fair 08-15"
        text = text.replace("|", " ")
        text = re.sub(r'[^a-zA-Z0-9\s:/-]', '', text)
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'(\d{1,2})\s+(\d{2})\s*(am|pm)', r'\1:\2 \3', text.lower())
        text = re.sub(r'(\d)(am|pm)', r'\1 \2', text)
        text = re.sub(r'(\d{1,2})(\d{2})\s?(am|pm)', r'\1:\2 \3', text)

        return text.strip()

    cleaned_text = clean_text(text)

    def extract_datetime(text):

    # ------------------ CLEANING ------------------
        text = text.lower()

        text = text.replace(",", " ")
        text = text.replace("–", "-")
        text = text.replace(",", "") # VERY IMPORTANT (fix dash)

    # fix OCR spacing issues
        text = re.sub(r'(\d)([a-z])', r'\1 \2', text)
        text = re.sub(r'([a-z])(\d)', r'\1 \2', text)

    # remove punctuation
        text = re.sub(r'[.,]', ' ', text)
        text = re.sub(r'(\d)([a-z])', r'\1 \2', text)
        text = re.sub(r'([a-z])(\d)', r'\1 \2', text)
        text = re.sub(r'\.', '', text) 


    # OCR corrections
        # text = text.replace("rnay", "may")
        # text = text.replace("rnarch", "march")

        # normalize spaces
        text = re.sub(r'\s+', ' ', text)

        # ------------------ DATE ------------------

        # 1. DATE RANGE (19th-24th aug 2025)
        date_range = re.search(
            r'\d{1,2}(st|nd|rd|th)?\s*-\s*\d{1,2}(st|nd|rd|th)?\s+'
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)\s+\d{4}'
            r'\d{1,2}(st|nd|rd|th)?\s*-\s*\d{1,2}(st|nd|rd|th)?\s+'
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)\s*[-to]+\s',

            text
        )

        # 2. FULL DATE (21st may 2024 / may 21 2024)
        full_date = re.search(
            r'\d{1,2}(st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)\s+\d{4}'
            r'|'
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}(st|nd|rd|th)?\s+\d{4}',
            text
        )

        # 3. SHORT DATE (21st may)
        short_date = re.search(
            r'\b('
            r'\d{1,2}(st|nd|rd|th)?\s+'
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|'
            r'january|february|march|april|june|july|august|september|october|november|december)'
            r'|'
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|'
            r'january|february|march|april|june|july|august|september|october|november|december)'
            r'\s+\d{1,2}(st|nd|rd|th)?'
            r')\b',
            text
        )

        # 4. NUMERIC DATE (05/08/2024)
        numeric_date = re.search(
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            text
        )

        if date_range:
            date = date_range.group()
        elif full_date:
            date = full_date.group()
        elif short_date:
            date = short_date.group()
        elif numeric_date:
            date = numeric_date.group()
        else:
            date = "Not Found"

        date = date.title()

    # ------------------ TIME ------------------

    # 1. TIME RANGE (9am-4pm OR 7:30pm-10:30pm)
        time_range = re.search(
            r'\d{1,2}(:\d{2})?\s?(am|pm)\s*-\s*\d{1,2}(:\d{2})?\s?(am|pm)',
            text
        )

    # 2. SINGLE TIME
        single_time = re.search(
            r'\d{1,2}(:\d{2})?\s?(am|pm)',
            text
        )

        if time_range:
            time = time_range.group()
        elif single_time:
            time = single_time.group()
        else:
            time = "Not Found"

        return {
            "Date": date,
            "Time": time
        }

    def classify_invitation(text):
        text = text.lower()
        if any(k in text for k in ["webinar", "zoom", "join online", "online session"]):
            return "Webinar"
        elif any(k in text for k in ["seminar", "training seminar", "technical seminar"]):
            return "Seminar"
        elif any(k in text for k in ["workshop", "hands-on workshop"]):
            return "Workshop"
        elif any(k in text for k in ["bootcamp", "ai training", "coding bootcamp"]):
            return "Bootcamp"
        elif any(k in text for k in ["conference", "summit", "meeting"]):
            return "Conference"
        elif any(k in text for k in ["internship", "intern", "join our team"]):
            return "Internship"
        else:
            return "Other"
    category = classify_invitation(cleaned_text)
    details = extract_datetime(cleaned_text)
    if details["Time"] == "Not Found":
        st.warning("⚠️ Time not detected properly")
    else:
        st.success("☑️ Extraction Successful")
    st.divider()

    st.markdown("##  Extracted Details")

    def card(title, value):
        st.markdown(f"""
        <style>
        .card {{
            background: linear-gradient(135deg, #1e293b, #0f172a);
            padding: 25px;
            border-radius: 18px;
            text-align: center;
            color: #f1f5f9;
            box-shadow: 0 8px 20px rgba(0,0,0,0.4);
            transition: all 0.3s ease-in-out;
            cursor: pointer;
            border: 1px solid rgba(255,255,255,0.05);
        }}

        .card:hover {{
            transform: translateY(-8px) scale(1.02);
            box-shadow: 0 20px 40px rgba(0,0,0,0.6);
        }}

        .card-title {{
            font-size: 14px;
            opacity: 0.7;
            letter-spacing: 1px;
        }}

        .card-value {{
            font-size: 30px;
            font-weight: 600;
            margin-top: 10px;
        }}
        </style>

        <div class="card">
            <div class="card-title">{title}</div>
            <div class="card-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        card("Category", category)

    with col2:
        card("Date", details["Date"])

    with col3:
        card("Time", details["Time"])

    st.subheader("Download Results")
    data = {
    "Category": [category],
    "Date": [details["Date"]],
    "Time": [details["Time"]]
    }

    df = pd.DataFrame(data)

    csv = df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download as CSV",
        data=csv,   # ✅ pass encoded data
        file_name="invitation_details.csv",
        mime="text/csv"
    )
