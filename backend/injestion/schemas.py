from pydantic import BaseModel, ConfigDict
from sqlmodel import Field, SQLModel, create_engine
from pathlib import Path
from uuid import UUID
from typing import Anything,Optional,Dict
 
class Document(SQLModel,table=True):
    document_id:str |None=Field(default=None,primary_key=True)
    filename:str
    title:str
    authors:list
    source_path:str
    file_hash:str
    total_pages:int
    ingestion_timestamp:Datetime
    pages:List


class RawDocument(SQLModel,table=False):
    document_id: UUID
    file_path: Path
    file_name: str
    file_type: str
    file_size: int
    file_hash: str


class ProcessedDocument(SQLModel,table=True):
    document_id: UUID | None =Field(default=None,primary_key=True)
    markdown_content:str
    source_path:Path
    metadata:Dict
    structured_content:Optional[Dict]
    assests:list