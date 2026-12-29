import string
from schemas import ProcessedDocument
import re
from pathlib import Path


class DocumentValidator:

    def validate_content(self, document):
        errors = []
        warnings = []

        text = document.markdown_content

        if not isinstance(text, str) or not text.strip():
        errors.append("Document contains no readable text")
        
        MIN_CONTENT_LENGTH = 50

        if len(text.strip()) < self.MIN_CONTENT_LENGTH:
        warnings.append("Document contains very little text")

        return {
                "errors": errors,
        "warnings": warnings
        }

    
    def validate_text_quality(self, document:ProcessedDocument)->Dict:


        MAX_REPLACEMENT_RATIO = 0.02
        MAX_SYMBOL_RATIO = 0.40
        MAX_REPETITION_RATIO = 0.50
        MAX_CHARACTER_REPEAT = 15

        replacement_count = text.count("\ufffd")
        replacement_ratio = replacement_count / len(text)

        if replacement_ratio > self.MAX_REPLACEMENT_RATIO:
            warnings.append(
                "High Unicode replacement character ratio"
                )

        symbol_count = sum(
            1 for char in text
            if char in string.punctuation
        )

        symbol_ratio = symbol_count / len(text)

        pattern = r"(\S)\1{15,}"

        pattern = rf"(\S)\1{{{self.MAX_CHARACTER_REPEAT},}}"

        if re.search(pattern, text):
            warnings.append("Excessive character repetition")

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        unique_lines = set(lines)

        if len(lines) >= 10:
        repetition_ratio = 1 - len(unique_lines) / len(lines)


        return {
            "errors":[],
            "warinings":Warning
        }


    def validate_metadata(self, document:ProcessedDocument)->Dict:

        errors=[]
        warnings=[]

        if not document.document_id:
            errors.append("Missing Document ID ")

        elif type(document.source_path)  != str:
            errors.append("Invalid source path type")

        elif not document.document_id.startswith("doc."):
            errors.append("Invalid document ID")

        elif len(document.document_id)-len('doc.')!=64:
            errors.append("Invalid document ID")

        elif not re.fullmatch(r"doc_[0-9a-fA-F]{64}",document.document_id):
            errors.append("Invalid Document ID")


        if not document.source_path!=Path:
            errors.append("Invalid Source Path")

        

        if not  document.metadata:
            errors.append("Metadata not fouund")
        elif type(document.metadata) !=Dict:
            errors.append("Invalid Metadata type")



        page_count=document.metadata.get("page_count")

        

        return {
        "errors": errors,
        "warnings": warnings
        }
         

    def validate_structured_content(self, document):
        pass

    def validate_document(self, document):
        pass