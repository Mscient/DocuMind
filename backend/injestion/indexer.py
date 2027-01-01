from dataclases import dataclass
import faiss
import numpy as np
import math
from pathlib import Path


@dataclass
class IndexConfig:
    dimensions=1536
    batch_size=100
    distance_metric="cosine"
    index_path='data/index.fiass'
    model: str = "text-embedding-3-small"


    def validate_config(config:IndexConfig)->None:

        
        if not isinstance(config.dimensions,int):
                    raise TypeError("Invalid dimensions type")

        elif config.dimensions<0:
            raise ValueError("Collection names can't be empty.")

        elif not isinstance(config.batch_size,int):
                    raise TypeError("Invalid batch type")

        elif config.batch_size<0:
                    raise ValueError("Batch size can't be negative.")

        elif not isinstance(config.distance_metric,str):
                    raise TypeError("Invalid distance_metric type")

        elif config.distance_metric !="cosine" or config.distance_metric !="euclidean" or config.distance_metric !="dot":
                    raise ValueError("Invalid distance metric value.")

    def create_index(config:IndexConfig)->fiass.Index:

        validate_config(config)

        if config.distance_metirc=="cosine" or config.disctance_metric=="dot":
            index=faiss.IndexFlatIP(config.dimensions) 
        elif config.distance_metric=="euclidean":
            index=faiss.IndexFlatL2(config.dimensions)
        index=faiss.IndexIDMap(index)
        return index

    def validate_embeddings(chunks: list[EmbeddedChunk],config: IndexerConfig) -> None:

        if not chunks:
            raise ValueError("Empty chunks")
        if not config:
            raise ValueError("Invalid Config")
        chunks_id=set()

        for chunk in chunks:

            if not isinstance(chunk,chunks):
                raise TypeError("Invalid chunk instance")

            if not len(chunk) == config.dimensions:
                raise ValueError("Invalid chunk length")

            if chunk in chunk_id:
                raise ValueError("Duplicate detected")

            if np.all(chunk==0): 
                raise ValueError("Zero vector")

            if np.all(np.isfinite(chunk)): 
                raise ValueError("Infinite vector")

            if chunk.model != config.expected_model:
                    raise ValueError("All embeddings must use the same model")
        
            chunk_id.add(chunk) 

        return chunk_id

    def prepare_vectors(chunks: list[EmbeddedChunk],config: IndexerConfig) -> np.ndarray:

        if not chunk:
            raise ValueError("Chunk can't be empty")

        embedding=[ chunk.item_embeddings for chunk in chunks] 

        vectors=np.asarray(embedding,dtype=np.float32)

        if len(chunks)!=config.dimensions:
            raise  ValueError(" Invalid chunk length")

        if not np.isfinite(vectors).all():
            raise   ValueError("vecotrs should be finite")

        if config.deistance_metric=="cosine":
              
            if np.all(vector==0): 
                raise ValueError("Zero vector")

            faiss.normalize_l2(vectors)

        return vectors

    def add_vectors(index: faiss.Index,vectors: np.ndarray,vector_ids: list[int]) -> None:

        if not isinstance(vectors, np.ndarray):
            raise TypeError("vectors must be a NumPy array")
        
        if vectors.ndim != 2:
            raise ValueError(f"Expected 2D array, got {vectors.ndim}D")

        if vectors.shape[1] != index.d:
            raise ValueError(f"Invalid vector shape ")

        elif vectors.shape[0]!=len(vector_ids):
            raise ValueError("Invalid vector shape")

        seen=set()

        for vector_id in vector_ids:
            if vector_id in  seen:
                raise ValueError("Duplicated vectors")

            if vector_id<0:
                raise ValueError("Vector id can;t be negative")

            seen.add(vector_id)

        ids = np.asarray(vector_ids, dtype=np.int64)

        index.add_with_ids(vectors,ids)

        return index

    def save_index(index: faiss.Index,config: IndexerConfig) -> None:

        validate_config(config)

        path = Path(config.index_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if config.dimensions != index.d:
            raise ValueError(f"Index dimesions mismatch ")

        faiss.write_index(index, str(path))

    def load_index(config: IndexerConfig) -> faiss.Index:

        validate_config(config)

        path = Path(config.index_path)

        if config.dimensions != index.d:
            raise ValueError(f"Invalid vector shape ")

        if not path.is_file():
            raise FileNotFoundError(f"File doesn't exitst at path:{path}")

        index = faiss.read_index(str(path))

        return index

    def index_chunks(chunks: list[EmbeddedChunk],config: IndexerConfig) -> faiss.Index:

        validate_config(config)
        validate_embeddings(chunks, config)


        Path=Path(config.index_path)

        if Path.is_file():

            index=load_index(config)

        else:
            index=create_index(config)

        for i in range(0,len(chunks),config.batch_size):

            batch=chunks[i:i+config.batch_size]
            
            vectors=prepare_vectors(batch,config)

            vector_ids = get_or_create_vector_ids(batch)

            add_vectors(index,vectors,vector_ids)

        save_index(index,config)

        return index

        

        
        

        


             
    
            
              
              
              



            
                   





