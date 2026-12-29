
from schemas import RawDocument,ProcessedDocument
from docling.document_converter import (
    DocumentConverter as DoclingConverter
)
from docling.datamodel.base_models import ConversionStatus
import pandas as pd
import json


converters = {
    ".pdf": self._convert_docling,
    ".docx": self._convert_docling,
    ".pptx": self._convert_docling,
    ".html": self._convert_docling,
    ".png": self._convert_docling,
    ".jpg": self._convert_docling,
    ".jpeg": self._convert_docling,

    ".txt": self._convert_text,
    ".md": self._convert_text,

    ".csv": self._convert_spreadsheet,
    ".xlsx": self._convert_spreadsheet,

    ".json": self._convert_json
}

class Converter:

    def __init__(self):
        self.docling_converter = DoclingConverter()


    def convert_document(self,document:RawDocument)->ProcessedDocument:
        #function dispatch // format based routing
        document=document

        converter = converters.get(document.file_type)

        if converter is None:
            raise ValueError(f"Unsupported Document Format")

        return converter(document)
    
    	#Main entry point and format dispatch

    def _convert_docling(self,document:RawDocument)->ProcessedDocument:	# PDF conversion

        result=conveter.convert(document.file_path)
        if result.status !=ConversionStatus.SUCCESS:
            raise RuntimeError(
                f"conversion failed:{result.status.value}"
            )
        docling_document=result.document
        markdown =docling_document.export_to_markdown()
        structured_content = docling_document.export_to_dict()
        page_content = docling_document.export_to_markdown(page_no=1)
        metadata = {
            "file_type": document.file_type,
            "conversion_method": "docling",
            "conversion_status": result.status.value
                }
        
        return ProcessedDocument(
            document_id=document.document_id,
            markdown_content=markdown,
            source_path=document.file_path,
            metadata=metadata,
            structured_content=structured_content,
            assets=[]
                )

    def _convert_spreadsheet(self,document:RawDocument)->ProcessedDocument:	#CSV and Excel processing

        if document.file_type ==".csv":
            df=pd.read_csv(document.file_path,dtype=str,keep_default_na=False)
            sheets = {"Sheet1": df}
        elif document.file_type == ".xlsx":
            sheets = pd.read_excel("sales.xlsx",sheet_name=None,engine="openpyxl",dtype=object,
                                keep_default_na=False)
        else:
            raise ValueError("Unsupported spreadsheet format")
    
        markdown_sections = []
        structured_content = {}
        sheet_metadata = {}


        for sheet_name, df in sheets.items():   

            table_markdown = df.to_markdown(index=False,disable_numparse=True)

            section = f"## {sheet_name}\n\n{table_markdown}"
            markdown_sections.append(section)

            table_data = json.loads(
                    df.to_json(orient="split",date_format="iso",force_ascii=False)
                    )
            structured_content[sheet_name] = table_data
            sheet_metadata[sheet_name] = {
                "row_count": df.shape[0],
                "column_count": df.shape[1],
                "columns": [str(col) for col in df.columns]
                }

            markdown_content = "\n\n".join(markdown_sections)

            metadata = {
                "file_type": document.file_type,
                "conversion_method": "pandas",
                "sheet_count": len(sheets),
                "sheet_names": list(sheets.keys())
                        }
            

        return ProcessedDocument(
            document_id=document.document_id,
            markdown_content=markdown_content,
            source_path=document.file_path,
            metadata=metadata,
            structured_content=structured_content,
            assets=[]
        )
    
    def _convert_json(self,document:RawDocument)->ProcessedDocument:#JSON processing

        with open(document.file_path,encoding="utf-8") as file:
            data=json.load(file)

        json_text = json.dumps(data,
        ensure_ascii=False,
        indent=2
       )

        markdown_content = ("## JSON Data\n\n"f"```json\n{json_text}\n```")
        structured_content = {"data": data}

        metadata = {
            "file_type": document.file_type,
            "conversion_method": "native_json",
            "root_type": type(data).__name__
            }

        
        document=ProcessedDocument(
                    document_id=document.document_id,
                    markdown_content=content,
                    source_path=document.file_path,
                    metadata=metadata,
                    structured_content=None,
                    assets=[]
                )


        

        return data

    def convert_text(self,document:RawDocument)->ProcessedDocument:


        document=document
        content = document.file_path.read_text(encoding="utf-8")

        metadata = {"file_type": document.file_type,"encoding": "utf-8","conversion_method": "native_text"}

        document=ProcessedDocument(
            document_id=document.document_id,
            markdown_content=content,
            source_path=document.file_path,
            metadata=metadata,
            structured_content=None,
            assets=[]
        )

        return document
    
if __name__=="__main__":
    main()