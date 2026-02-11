# utils/document_converter.py
import io
import tempfile
import os
from typing import Optional
import streamlit as st

class DocumentConverter:
    """Handles conversion of various document formats to text"""
    
    def __init__(self):
        self.supported_formats = ['pdf', 'docx', 'txt']
    
    def convert_to_text(self, uploaded_file) -> Optional[str]:
        """
        Convert uploaded file to text format
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            str: Extracted text content or None if conversion fails
        """
        
        if not uploaded_file:
            return None
        
        ##Change 20250805
        # file_extension = uploaded_file.name.split('.')[-1].lower()
        file_extension = uploaded_file.filename.split('.')[-1].lower()
        
        if file_extension not in self.supported_formats:
            st.error(f"Unsupported file format: {file_extension}")
            return None
        
        try:
            if file_extension == 'txt':
                return self._convert_txt(uploaded_file)
            elif file_extension == 'pdf':
                return self._convert_pdf(uploaded_file)
            elif file_extension == 'docx':
                return self._convert_docx(uploaded_file)
        except Exception as e:
            st.error(f"Error converting file: {str(e)}")
            return None
    
    # def _convert_txt(self, uploaded_file) -> str:
    #     """Convert TXT file to string"""
    #     try:
    #         # Try UTF-8 first
    #         content = uploaded_file.read().decode('utf-8')
    #     except UnicodeDecodeError:
    #         # Fallback to latin-1 if UTF-8 fails
    #         uploaded_file.seek(0)
    #         content = uploaded_file.read().decode('latin-1')
        
    #     return content.strip()

    async def _convert_txt(self, uploaded_file) -> str:
        """Convert TXT file to string"""
        try:
            # Try UTF-8 first
            file_bytes = await uploaded_file.read()  # await required
            content = file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback to latin-1 if UTF-8 fails
            uploaded_file.seek(0)
            file_bytes = await uploaded_file.read()  # await required
            content = file_bytes.decode('latin-1')
        
        return content.strip()
    
    async def _convert_pdf(self, uploaded_file) -> str:
        """Convert PDF file to text using PyPDF2"""
        try:
            import PyPDF2
        except ImportError:
            st.error("PyPDF2 not installed. Please install with: pip install PyPDF2")
            return ""
        
        text_content = ""
        

        # Create a temporary file
        # try:
        #     with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        #         tmp_file.write(uploaded_file.read())
        #         tmp_file_path = tmp_file.name
        # except Exception as e:
        #     print(e)
        #     print('Reaching HERERERERERERERERERERERERERE')
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            file_bytes = await uploaded_file.read()  # await required
            tmp_file.write(file_bytes)
            tmp_file_path = tmp_file.name

        try:
            with open(tmp_file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text_content += page.extract_text() + "\n"

        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
        
        return text_content.strip()
    
    async def _convert_docx(self, uploaded_file) -> str:
        """Convert DOCX file to text using python-docx"""
        try:
            import docx
        except ImportError:
            st.error("python-docx not installed. Please install with: pip install python-docx")
            return ""
        
        text_content = ""
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
            file_bytes = await uploaded_file.read()  # await required
            tmp_file.write(file_bytes)
            tmp_file_path = tmp_file.name
        
        try:
            doc = docx.Document(tmp_file_path)
            
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
        
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
        
        return text_content.strip()
    
    def save_as_txt(self, text_content: str, filename: str) -> str:
        """
        Save text content as a .txt file
        
        Args:
            text_content: Text to save
            filename: Original filename (will be converted to .txt)
            
        Returns:
            str: Path to saved .txt file
        """
        
        # Create .txt filename
        base_name = os.path.splitext(filename)[0]
        txt_filename = f"{base_name}.txt"
        
        # Save to temporary directory
        txt_path = os.path.join(tempfile.gettempdir(), txt_filename)
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        
        return txt_path

# Test function for standalone usage
def test_converter():
    """Test function for document converter"""
    converter = DocumentConverter()
    
    # This would be used in a real test scenario
    print("Document converter initialized successfully")
    print(f"Supported formats: {converter.supported_formats}")

if __name__ == "__main__":
    test_converter()