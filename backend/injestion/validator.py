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
        table_count=document.metadata.get("table_count")
        image_count=document.metadata.get("image_count")

        if page_count is not None:
            if type(page_count) is not int or page_count<=0:
                warnings.append("Invalid Page Count")

        if image_count is not None:
            if type(image_count) is not int or image_count<=0:
                warnings.append("Invalid  Image count")

        if table_count is not None:
            if type(table_count) is not int or table_count<=0:
                warnings.append("Invalid  Table count")

        file=document.metadata.get("file_name")
        file_type=document.metadata.get("file_type")
        conversion_method=document.metadata.get("conversion_method")

        if  file is not None:
            if file_type!=str | conversion_method !="str":
                errors.append("Invalid file type")

        # word and charachter count validation
        word_count=document.metadata.get("word_count")
        character_count=document.metadata.get("character_count")

        if word_count is not None:
            if type(word_count)!=int | word_count<0:
                errors.append("Invalid word_count")

        if character_count is not None:
            if type(character_count)!=int | character_count<=0:
                errors.append("Invalid charachter_count")


        if len(character_count) !=len(document.markdown_content):
            errors.append("Invalid charater count")

        #heading validation 
        headings=document.metadata.get("headings")
        heading_count=document.metadata.get("heading_count")

        if heading_count is not None:
            if type(heading_count) is not int or heading_count<=0:
                warnings.append("Invalid  Heading count")

        if headings is not None:
            if type(headings) !=Dict:
            errors.append("Invalid Headings")

        for index, heading in enumerate(headings):

            if type(heading) !=Dict:
                warnings.append(f"Invalid heading type.")

            #Title
            title=heading.get("title") 

            if title in not None:
                warnings.append(f"Missing heading title at {index}")

            elif isinstance(title,str):
                warnings.append(f"Invalid title type at {index}")

            elif not title.strip():
                warnings.append(f"Invalid title type at {index}")

            #position 
            position = heading.get("position")

            if position is not None:
                warnings.append(f" Invalid position at {index}")

            elif isinstance(position,int):
                warnings.append("Invalid position at {index}")

            elif position.strip():
                warnings.append(f"Invalid position at {index}")

            # level
            level= heading.get("level")

            if level is not None:
                warnings.append(f" Invalid level at {index}")

            elif 0<=level<=6:
                warnings.append(f"Invalid levels at {index}")

            elif isinstance(level,int):
                warnings.append(f"Invalid level at {index}")

            elif level.strip():
                warnings.append(f"Invalid v at {index}")

        return{
            "errors": errors,
            "warnings": warnings
            }
         
    def validate_structured_content(self, document:ProcessedDocument)->Dict:

        errors=[]
        warnings=[]

        structured_content=document.structured_content
        conversion_method=document.metadata.get("conversion_method")

        if conversion_method=="native_text":
            if structured_content  is not None:
                warnings.append("Unexpected structured content for native text document")

        elif conversion_method=="docling":
            if structured_content  is not Dict:
                warnings.append("Unexpected structured content for native docling document")

            #csv/xlss validation 
        elif conversion_method=="pandas":

            if not isinstance(structured_content,dict):
                warnings.append("Unexpected structured content for native  json document")


            for sheet_name, sheet in structured_content.items():
                if not sheet_name:
                    warnings.append("Unexpected structured content sheet at index {index}")
                    continue

                elif not isinstance(sheet,dict):
                    warnings.append("Unexpected structured content sheet type.")
                    continue
                columns = row.get("columns")
                key = row.get("key")
                data = row.get("data")
                if (
                  columns is None 
                    or key is None 
                    or data is None
                 ):
                    warnings.append(f"Unexpected structured content sheet at index")
                elif(              
                    not  isinstance(columns,list) 
                    or not  isinstance(key,list) 
                    or not  isinstance(data,list) 
                ):
                    warnings.append(f"Unexpected structured content sheet ")

                if len(sheet_name)!=len(sheet):
                    warnings.append(" Invalid Data lenghts")

                if not data:
                    warnings.append("Empty worksheets")

                for row_index,row in enumerate(sheet["data"]): 

                    if isinstance(row,list):
                        warnings.append("Unexpected structured row type")

                    elif len(row)!=len(columns):
                        warnings.append("Unexpected structured content")

            #Native JSON VALIDATION 
        elif conversion_method=="native_json":

            if structured_content is None:
                errors.append("Unexpected strucutred Content")

            elif not isinstance(structured_content,dict):
                errors.append("Unexpected Structured content")
            
            elif "data" not in structured_content:
                errors.append("Unexpected structured content for native  json document")

            else:
                data = structured_content["data"]

            allowed_types = (dict, list, str, int, float, bool, type(None))

            if not isinstance(data,allowed_types):
                warnings.append("")

            #Unknown conversion methods
        else:
            warnings.append(f"Unknown Conversion Method: {conversion_method}")

        return{
                "errors": errors,
                "warnings": warnings
            }

    def validate_document(self, document:ProcessedDocument)->dict:

        errors=[]
        Warning=[]

        validators=[
            self.validate_content,
            self.validate_text_quality,
            self.validate_metadata,
            self.validate_structured_content
           ]

        for validator in validators:

            result=validator(document)

            errors.extend(result["errors"])
            Warning.extend(result["warnings"])

        is_valid=not errors

        return {
            "is_valid":is_valid,
            "errors":errors,
            "warnings":Warning
        }

        
        

        
