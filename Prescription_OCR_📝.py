import streamlit as st
from fpdf import FPDF
import base64
import cv2
import numpy as np
import pytesseract
from PIL import Image
from streamlit_extras.stateful_button import button
import google.generativeai as genai
# Initialize Google Gemini Pro
genai.configure(api_key="************************")
# Create the model with the configuration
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
def inputmed(meds_detected):

    prompt = f"""
        This is the data that i have extracted from the Medicine: {meds_detected}, Can you show the information about medicine what the use of it ,side-effects ,dosage according to age.
        """
        
    # Generate the response from the model
    response = modell.generate_content(prompt)
    return response.text
# Set Tesseract executable path (make sure you set this to your path)
pytesseract.pytesseract.tesseract_cmd = r"D:\program files\Tesseract-OCR\tesseract.exe"

# Function to process the uploaded image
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

# Streamlit app layout
st.title("Image Uploader and OCR App")
st.write("This app allows you to upload an image, processes it, and performs OCR to extract text.")

# Upload image using Streamlit's file uploader
uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])
extracted_text = ""

if uploaded_file is not None:
    # Save the uploaded image
    filename = "uploaded_image.jpg"
    with open(filename, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.write("Image uploaded successfully!")
    
    # Display the uploaded image
    st.image(filename, caption="Uploaded Image", use_column_width=True)
    
    # Process the uploaded image and perform OCR
    st.write("Processing Image...")
    extracted_text = process_image(filename)
    
    st.write("Text Extracted from Image:")
    st.write(extracted_text)
    cause = inputmed(meds_detected=extracted_text)
    st.info(f"{cause}")