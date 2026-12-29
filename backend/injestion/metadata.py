
import regex as re
from typing import Dict
from dataclasses import replace
from schemas import ProcessedDocument




class MetadataExtractor:

    def extract_source_metadata(self, document:ProcessedDocument)->Dict:

        file_path=document.source_path
        file_name=file_name
        file_extension=file_path.suffix.lower()
        file_size=file_path.stat().st_size()
        file_path=str(file_path)

        dict={
            "file_name":file_name,
            "file_type":file_extension,
            "file_size":file_size,
            "file_path":file_path
        }

        return dict
    
    def extract_content_metadata(self, document:ProcessedDocument)->Dict:

        text=document.markdown_content()

        char_count=len(text)

        word_count=len(text.spilt())

        line=text.splitlines()

        line_count=len(lines)

        non_empty_line_count=sum(
            i for line in lines if line.strip()
        )

        paragraphs=re.split(r"[ \t]*\n+",text)

        dict={
            "character_count":char_count,
            "word_count":word_count,
            "line_count":line_count,
            "non_empty_lines":non_empty_line_count,
            "paragraphs_count",paragraphs
        }

        retrun dict

        return 

    def extract_structural_metadata(self, document:ProcessedDocument)->Dict:
        
        text=document.markdown_content
        structured_content=document.structured_content or {}
        metadata=document.metadata


        pattern = r"^ {0,3}(#{1,6})[ \t]+(.+)$"

        matches = re.finditer(
            pattern,
            text,
            flags=re.MULTILINE
        )

        headings=[]

        for match in matches:

            headings.append({
            
            "level":len(match.group(1))
            "title":amtch.group(2).strip()
            "position":=match.start()

            })

        heading_count = len(headings)

        pages = structured_content.get("pages")
        tables = structured_content.get("tables")
        pictures = structured_content.get("pictures")

        page_count = len(pages) if pages else None

        table_count = (
            len(tables) if tables is not None else None
        )

        image_count = (
            len(pictures) if pictures is not None else None
        )

        metadata.get("conversion_method") == "docling"

        sheet_count = metadata.get("sheet_count")

        sheet_names = metadata.get("sheet_names")

        dict={
            "heading_count":heading_count,
            "headings":headings,
            "page_count":page_count,
            "table_count":table_count,
            "image_count":image_count,
            "sheet_count":sheet_count,
            "sheet_names":sheet_names
        }

        return dict

    def enrich_metadata(self, document:ProcessedDocument)->Dict:

        
        existing_metadata = document.metadata.copy()

        source_metadata = self.extract_source_metadata(document)

        content_metadata = self.extract_content_metadata(document)

        structural_metadata = self.extract_structural_metadata(document)


        merged_metadata = {
            **source_metadata,
            **existing_metadata
                }

        for data in (content_metadata, structural_metadata):

            for key, value in data.items():

                if value is not None or key not in merged_metadata:
                merged_metadata[key] = value
        
        eturn replace(
            document,
            metadata=merged_metadata
        )
        