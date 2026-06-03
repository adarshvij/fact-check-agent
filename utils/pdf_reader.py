import fitz  # PyMuPDF library for PDF processing

def extract_text_from_pdf(uploaded_file):
    """
    Extracts text from a Streamlit uploaded PDF file.
    
    Args:
        uploaded_file (UploadedFile): The uploaded PDF file from Streamlit.
        
    Returns:
        str: The extracted text from the PDF, or an error message if extraction fails.
    """
    try:
        # Check if a file was actually uploaded (safety check)
        if uploaded_file is None:
            return "Error: No file uploaded."
            
        # Read the binary contents of the uploaded file into memory
        file_bytes = uploaded_file.getvalue()
        
        # Open the PDF using PyMuPDF (fitz) directly from the memory stream
        # 'pdf' tells fitz what kind of document format to expect
        pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
        
        # Check if the PDF has zero pages (empty document)
        if pdf_document.page_count == 0:
            return "Error: The uploaded PDF is empty."
            
        # Initialize an empty string to hold the accumulated text
        extracted_text = ""
        
        # Iterate through every page in the PDF document
        for page in pdf_document:
            # Extract text from the current page and append it to our string
            extracted_text += page.get_text()
            
        # Check if any actual text was extracted (might be purely images/scans)
        if not extracted_text.strip():
            return "Error: No extractable text found in the PDF. It might be a scanned image without OCR."
            
        # Return the final extracted text, removing leading/trailing whitespace
        return extracted_text.strip()
        
    except fitz.FileDataError:
        # Specifically handle cases where the file stream is corrupted or not a valid PDF
        return "Error: The uploaded file is corrupted or not a valid PDF."
    except Exception as e:
        # Catch-all block for any other unexpected errors during the process
        return f"Error: An unexpected error occurred: {str(e)}"
