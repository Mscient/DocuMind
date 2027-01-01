from sqlmodel import Session, create_engine, select, SQLModel
from sqlalchemy.engine import Engine
from .schemas import VectorMapping, EmbeddedChunk


def create_database(database_url:str)->Engine:

    if not isinstance(database_url,str):
        raise TypeError("Invalid db url type.")

    url = make_url(database_url)

    if not url.get_backend_name()=='sqlite':
        raise ValueError("Invalid backend Url")           

    path = Path(url.database)
    path.parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(database_url)
    SQLModel.metadata.create_all(engine) 

    return engine

def get_or_create_vector_ids(chunks: list[EmbeddedChunk],session: Session) -> list[int]:
    vector_ids=[]

    for item in chunks:

        chunk=item.chunk

        statement = select(VectorMapping).where(
            VectorMapping.chunk_id == chunk.chunk_id
            )

        if statement:

            vector_ids.append(chunk.vector_id)
            continue
        else:
            vectormap=VectorMapping(
                vector_ids=chunk.vector_id,
                chunk_id=chunk.chunk_id,
                indexed=False
            )

            session.add(vectormap)
            session.flush()

            vector_ids.append(vector_ids)

        return vector_ids

def get_chunks_by_vector_ids(vector_ids: list[int],session: Session) -> list[VectorMapping]:

    if not vector_ids:
        return []

    statement = select(VectorMapping).where(
    VectorMapping.vector_id.in_(vector_ids)
        )

    records=session.exec(statement).all()

    record_map={
        records.vector_id:record
        for record in records
    }

    return record_map
    
def mark_as_indexed(vector_ids:list[int],session:Session)->None:

        if not vector_ids:
            return 

        records=get_chunks_by_vector_ids(vector_ids,session)
        for record in records:

            record.indexed=True

        session.flush()