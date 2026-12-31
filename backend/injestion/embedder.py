

from dataclasses import dataclass
from schemas import Chunk,EmbeddedChunk
from collections.abc import Iterator
import math
from openai import OpenAI

@dataclass 
class EmbeddingConfig:

    model="text-embedding-3-small"
    batch_size=64
    dimensions=1536
    max_retries=3
    timeout=60.0
    include_heading_path=True

    def validate_config(config:EmbeddingConfig)->None:

        if type(config.model) is not str:
            raise TypeError("Model should be str")

        elif not config.model:
            raise ValueError("Model can't be empty")

        elif not isinstance(config.batch_size,int):
            raise TypeError("Invalid batch size type")

        elif not config.batch_size>0:
            raise ValueError("Batch size should be greator than 0")

        elif not isinstance(config.max_retries,int) :
            raise TypeError("Invalid max tries  type")

        elif not config.max_retries<0:
            raise ValueError("Max tries can't be neagative")

        elif not isinstance(config.timeout,(int,float)):
            raise TypeError("Timeout should be int or float")
        
        elif not isinstance(config.include_heading_path,bool):
            raise TypeError("Invalid heading path type")

    def prepare_embedding_text(chunk:Chunk,config:EmbeddingConfig)->str:

        text=chunk.content

        text=text.strip()

        if not text:
            raise ValueError("Text can't be empty")

        if not config.include_heading_path:
            return text

        heading_path=chunk.heading_path

        cleaned_headings=[

            heading.strip()
            for heading in headings
            if heading.strip()
        ]

        if not cleaned_headings:
            return text
        
        heading_text=">".join(cleaned_headings)

        result=f"{heading_text}\n\n{text}"

        return result

    def create_batches(text: list[str],batch_size: int) -> Iterator[list[str]]:  

        if  type(batch_size) is not int:
            return {}

        if batch_size <=0:
            raise ValueError("Batch size must be positive")
        
        for i in range(0,len(text),batch_size):

            batch=text[i:i+batch_size]

            yield  batch
       
    def embed_batch(client:OpenAI,batch:list[str],config:EmbeddingConfig)->list[list[float]]:

        if not isinstance(batch,list):
            raise TypeError("Invalid batch type.")

        if not batch:
            raise ValueError("Batch can not be empty")

        if len(batch)>config.batch_size:
            raise ValueError("Batch exceeds maximum batch size")

        response=client.embeddings.create(input=batch,model=config.model,dimensions=config.dimensions)

        for text in batch:

            if not isinstance(text, str):
                raise TypeError("Each batch item must be a string")
            if not text.strip():
                raise ValueError("Text cannot be empty")

        if len(response.data) != len(batch):
                raise ValueError("Embeddings count mismatch")

        sorted_data = sorted(
                    response.data,
                    key=lambda item: item.index
                )
        embeddings=[]

        for expected_index,item in enumerate(sorted_data):

            if item.index != expected_index:
                raise ValueError("Embedding index mismatch")

            vector = item.embedding

            if len(vector) != config.dimensions:
                raise ValueError("Embedding dimension mismatch")

            if not all(math.isfinite(value) for value in vector):
                raise ValueError("Embedding contains non-finite values")
            
            embeddings.append(vector)

        return embeddings

    def embed_chunks(chunks: list[Chunk],config: EmbeddingConfig) -> list[EmbeddedChunk]:

        validate_config(config):
        
        if not isinstance(chunks,list):
            raise TypeError("Chunk should be type error")

        if not chunks:
            return []

        client = OpenAI(timeout=config.timeout,max_retries=config.max_retries,)

        texts = [prepare_embedding_text(chunk, config)for chunk in chunks]

        all_embeddings=[]

        batches=create_batches(texts,config.batch_size)

        for batch in batches:

            embeddings=embed_batch(client,batch,config)
            all_embeddings.extend(embeddings)

        if  len(all_embeddings) != len(chunks):
            raise ValueError("Invalid embeddings count")

        embedded_chunks=[]
        
        for chunk, vector in zip(chunks, vectors, strict=True):

            embedded_chunk=EmbeddedChunk(
                chunk=chunk,
                embedding=vector,
                model=config.model,
                dimensions=config.dimensions
            )

            embedded_chunks.append(embedded_chunk)

        return embedded_chunks
            

    
                






    