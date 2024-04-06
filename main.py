import streamlit as st
import google.generativeai as genai
from PIL import Image
from PyPDF2 import PdfReader
import ast
from docx import Document  # Importing Document class from docx module
from dotenv import load_dotenv
import os
import io
load_dotenv()

GEMINI_KEY = os.getenv('GEMINI_KEY')

# Ensure the API key is configured
genai.configure(api_key=GEMINI_KEY)
model1 = genai.GenerativeModel('gemini-pro')
model2 = genai.GenerativeModel('gemini-pro-vision')

# Function to get the response for PDF input
def get_gemini_response_pdf(input_prompt, context):
    response = model1.generate_content([context, input_prompt])
    return response.text

# Function to get the response for image input
def get_gemini_response_image(input, image, prompt):
    response = model2.generate_content([input, image[0], prompt])
    return response.text

# Function to extract text from PDF
def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

# Function to set up image data for processing
def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        image_parts = [{"mime_type": uploaded_file.type, "data": bytes_data}]
        return image_parts
    else:
        raise FileNotFoundError("No file uploaded")

def create_docx_from_dictionary(response_dict):
    doc = Document()
    for question, answer in response_dict.items():
        doc.add_paragraph(f"Question: {question}\nAnswer: {answer}\n")
    return doc

input_prompt = """
You are an expert in understanding text and textbooks.
You will receive input images as textbook & text
you will have to extract questions from the image
"""



def q_extraction_main():
    st.header("Question Extraction")
    st.write("Please Upload an image or pdf from which questions need to be extracted")

    input = '''Read through the entire text and find potential examination questions and their answers. 
    Return the question and answer to me as a python dictionary with key as the question and value as the answer
    '''

    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
    
    submit = st.button("Extract Q&A")

    if uploaded_file is not None:
        if uploaded_file.type.startswith('image/'):
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image.", use_column_width=True)
            image_data = input_image_setup(uploaded_file)
            response = get_gemini_response_image(input_prompt, image_data, input)
        elif uploaded_file.type == 'application/pdf':
            st.write("Uploaded PDF:", uploaded_file.name)
            image = None
            context = get_pdf_text([uploaded_file])
            response = get_gemini_response_pdf(input, context)
        else:
            raise ValueError("Unsupported file type.")

        if submit:
            st.subheader("The Response is")
            # Remove unwanted parts from response
            response = response.replace("python","")
            response = response.replace("\n","")

            # Extracting the dictionary string
            start_index = response.find("{")
            end_index = response.rfind("}") + 1
            dictionary_string = response[start_index:end_index]

            # Now, you can safely evaluate the dictionary string
            response_dict = ast.literal_eval(dictionary_string)
            
            st.write(response_dict)

            # Create a docx document from the dictionary
            doc = create_docx_from_dictionary(response_dict)

            # Get the binary data of the document
            doc_data = io.BytesIO()
            doc.save(doc_data)
            doc_data.seek(0)

            # Provide a download button for the docx file
            st.download_button(
                label="Download Questions as Docx",
                data=doc_data,
                file_name="question.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )












def main():
    st.set_page_config(page_title="Question Extraction")
    
    q_extraction_main()
        
if __name__=="__main__":
    main()
