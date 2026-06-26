from docx import Document
import os

class WordDocumentParser:
    def __init__(self, document_name: str):
        self.document_name = document_name
        self.file_path = os.path.join(r"D:\1_AI\llm_assistant\documents", self.document_name)
    
    def parse_document(self):
        try:
            doc = Document(self.file_path)
        except Exception as e:
            print(f"Error: {e}")
            return f"Error: {str(e)}"
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text

# doc_text = WordDocumentParser(r"D:\1_AI\llm_assistant\documents\MD50_XXXNE Order Creation Automation .docx").parse_document()    
# print(doc_text)