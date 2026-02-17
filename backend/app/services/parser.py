import os
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from docx import Document as DocxDocument
from pptx import Presentation
import markdown
from PIL import Image

class DocumentParser:
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    @staticmethod
    def parse_docx(file_path: str) -> str:
        doc = DocxDocument(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    @staticmethod
    def parse_pptx(file_path: str) -> str:
        prs = Presentation(file_path)
        text = ""
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        return text

    @staticmethod
    def parse_markdown(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def parse_txt(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def parse_image(file_path: str) -> str:
        # Placeholder for OCR. In a real system, use pytesseract or EasyOCR
        return f"[Image file: {os.path.basename(file_path)} - OCR not implemented in this demo]"

    @classmethod
    def parse_file(cls, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return cls.parse_pdf(file_path)
        elif ext in [".doc", ".docx"]:
            return cls.parse_docx(file_path)
        elif ext in [".ppt", ".pptx"]:
            return cls.parse_pptx(file_path)
        elif ext in [".md", ".markdown"]:
            return cls.parse_markdown(file_path)
        elif ext in [".png", ".jpg", ".jpeg"]:
            return cls.parse_image(file_path)
        else:
            return cls.parse_txt(file_path)

    @staticmethod
    def split_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> List[str]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", " ", ""]
        )
        return splitter.split_text(text)
