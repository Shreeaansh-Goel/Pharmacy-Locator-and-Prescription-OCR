import streamlit as st
import time
import numpy as np

st.set_page_config(page_title="OCR Prescription and Nearby Pharmacy Locator", page_icon="📈")

st.title("OCR Prescription and Nearby Pharmacy Locator")
st.info("Select from the Options to Run the App")

# Markdown content for the homepage
homepage_markdown = """
### **OCR Prescription Extraction**
With this feature, you can upload an image of a handwritten prescription, and the app will automatically detect the text using Optical Character Recognition (OCR). It highlights the detected text regions on the image and allows you to:
- View and edit the extracted text.
- Download the extracted text as a **PDF**.

This is particularly useful for digitizing handwritten prescriptions, making it easier to store, share, and search for medical information.

### **Nearby Pharmacy Locator**
Using this feature, you can find pharmacies near any location based on latitude and longitude. The app uses the **TomTom Maps API** to search for pharmacies around the given location and plots them on an interactive map. You can:
- View the pharmacies in the surrounding area, displayed on a map.
- Explore pharmacy locations interactively.
"""

# Display the markdown on the homepage
st.markdown(homepage_markdown)
