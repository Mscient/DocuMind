from pydantic import BaseModel, ConfigDict
from sqlmodel import Field, SQLModel, create_engine
from pathlib import Path
from uuid import UUID
from typing import Any,Optional,Dict
from datetime import datetime
 
class Document(SQLModel,table=True):
    document_id:str |None=Field(default=None,primary_key=True)
    filename:str
    title:str
    authors:list
    source_path:str
    file_hash:str
    total_pages:int
    ingestion_timestamp:datetime
    pages:list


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


class Chunk(SQLModel,table=False):
    chunk_id:str
    document_id:UUID
    file_name:str
    page_numbers:list[int]=Field(default_factory=list)
    section_heading:str | None
    heading_path:list[str]=Field(default_factory=list)
    content:str
    content_type:str
    chunk_index:int
    token_count:int
    metadata:dict[str, Any]=Field(default_factory=dict)



class EmbeddedChunk(SQLModel, table=False):
    chunk: Chunk
    embedding: list[float]
    model: str
    dimensions: int