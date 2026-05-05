import streamlit as st
import pandas as pd
import google.generativeai as genai
import json
from io import BytesIO
from google.api_core import client_options

# --- 1. SETUP ---
st.set_page_config(page_title="Flash 2.0 Extractor", layout="wide")
st.title("🚀 Gemini 2.0 Flash - Invoice Extractor")

# PASTE YOUR NEW API KEY HERE
API_KEY = "AIzaSyDVXHGguadaguuS8FJ5xMyiC-HfRndA_hs"

if API_KEY != "YOUR_NEW_API_KEY_HERE":
    # FORCE V1 ENDPOINT (Prevents the 404 v1beta error)
    c_options = client_options.ClientOptions(api_endpoint="generativelanguage.googleapis.com")
    genai.configure(api_key=API_KEY, client_options=c_options)
    
    # Using the Gemini 2.0 Flash Experimental model string
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
else:
    st.error("Please add your New API Key to the code.")
    st.stop()

if 'data_list' not in st.session_state:
    st.session_state.data_list = []

# --- 2. UPLOAD & PROCESS ---
uploaded_file = st.file_uploader("Upload DHL/Logistics PDF", type="pdf")

if uploaded_file and st.button("Extract with 2.0 Flash"):
    try:
        with st.spinner("Analyzing with Gemini 2.0..."):
            pdf_data = {"mime_type": "application/pdf", "data": uploaded_file.getvalue()}
            
            # Strict prompt for bracketed/clean extraction
            prompt = """
            Return ONLY a JSON object from this invoice. 
            Do not include any words before or after the JSON.
            Fields to extract:
            {
                "Tracking Number": "string",
                "Total Cost": number,
                "Weight": "string",
                "Date": "string"
            }
            Ensure 'Total Cost' is a clean number without currency symbols.
            """
            
            response = model.generate_content([prompt, pdf_data])
            
            # Robust JSON cleaning
            raw_text = response.text
            clean_json = raw_text.replace("```json", "").replace("
```", "").strip()
            extracted_dict = json.loads(clean_json)
            
            st.session_state.data_list.append(extracted_dict)
            st.success("Extraction successful!")
            
    except Exception as e:
        st.error(f"Error: {e}")
        if 'raw_text' in locals():
            st.info(f"Raw Output: {raw_text}")

# --- 3. DATA DISPLAY ---
if st.session_state.data_list:
    df = pd.DataFrame(st.session_state.data_list)
    st.subheader("Extracted Data")
    st.dataframe(df, use_container_width=True)
    
    # Excel Export
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    
    st.download_button(
        label="📥 Download Excel",
        data=output.getvalue(),
        file_name="invoice_export.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    if st.button("Clear Table"):
        st.session_state.data_list = []
        st.rerun()
