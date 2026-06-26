import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_text_splitters.character import RecursiveCharacterTextSplitter
from src.embedder import Embedder
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFium2Loader
import pytesseract
from langchain_core.documents import Document
from pdf2image import convert_from_path
import fitz
from PIL import Image
import io
import pytesseract
import pandas as pd
from src.db.utils import PostgresDBUtils

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

class DataIndexing:
    def __init__(self, file_name):
        self.file_name = file_name
        self.loader = PyPDFLoader(f"src/uploads/{self.file_name}")
        # self.loader = PyPDFium2Loader(f"src/uploads/{file_name}",images_parser=True,images_to_text="")
        # self.loader = UnstructuredPDFLoader(f"src/uploads/{file_name}",strategy="ocr_only")
        self.pages = self.loader.load()
    

    def any_images(self, page):
        """Check if a specific page has any images"""
        images = page.get_images(full=True)
        return len(images) > 0

       
    def extract_pdf_content(self):
        with fitz.open(f"src/uploads/{self.file_name}") as doc:
            pdf_content = []
            for page in doc:
                page_content = []
                if self.any_images(page):
                    for img in page.get_images(full=True):
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        pix.save("image.png")
                        image_pil = Image.open("image.png")
                        text = pytesseract.image_to_string(image_pil)
                        page_content.append(text)
                        os.remove("image.png")
                else:
                    page_content.append(page.get_text())
                pdf_content.append(page_content)
        return pdf_content
    
    def get_pages(self):
        return self.pages
    
    def pdf_chunking(self, pdf_content):
        """Split PDF content into chunks and return as Document objects"""
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        all_chunks = []
        
        for page_num, page_content in enumerate(pdf_content):
            for content in page_content:
                if content.strip():  # Only process non-empty content
                    chunks = text_splitter.split_text(content)
                    # Convert string chunks to Document objects
                    for chunk in chunks:
                        doc = Document(page_content=chunk, metadata={"page": page_num + 1})
                        all_chunks.append(doc)
        
        print(f"Total chunks created: {all_chunks}")
        self.chunks = all_chunks
        return self.chunks
    
    def load_into_db(self):
        """Extract PDF content, chunk it, and load into Postgres DB"""
        self.pdf_content = self.extract_pdf_content()
        chunks = self.pdf_chunking(self.pdf_content)
        texts = [chunk.page_content for chunk in chunks]
        embedding_model = OpenAIEmbeddings()
        embeddings = embedding_model.embed_documents(texts)
        print(f"Embeddings: {embeddings}")
        df = pd.DataFrame({"content": texts,"embedding_value": embeddings})
        df['file_name'] = self.file_name
        db = PostgresDBUtils()
        db.insert_embeddings(df)
        return True

    def load_into_chroma(self):
        """Extract PDF content, chunk it, and load into Chroma vector store"""
        self.pdf_content = self.extract_pdf_content()
        self.pdf_chunking(self.pdf_content)
        
        # Initialize embeddings
        embeddings = OpenAIEmbeddings()
        
        # Load documents into Chroma
        self.db_chroma = Chroma.from_documents(
            documents=self.chunks,
            embedding=embeddings,
            persist_directory="chroma_db"
        )
        return self.db_chroma,self.pdf_content
    
    def query_chroma(self, query):
        similar_chunks = self.db_chroma.similarity_search(query,k=4)
        return similar_chunks
    
    