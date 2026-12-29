import os
from pathlib import Path
import hashlib
import uuid
import re
from uuid import UUID
from schemas import RawDocument
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data/raw"
SUPPORTED_EXTENSIONS = { ".pdf",".docx",".pptx",".txt",".md",".html",".xlsx",".csv",".json",
              ".png",".jpg",".jpeg"}
FILE_SIGNATURES = {
    ".pdf": b"%PDF-",
    ".png": b"\x89PNG\r\n\x1a\n",".jpg": b"\xff\xd8\xff",".jpeg": b"\xff\xd8\xff",
    ".docx": b"PK\x03\x04",".pptx": b"PK\x03\x04",".xlsx": b"PK\x03\x04",
}
MAX_FILE_SIZE = 100 * 1024 * 1024
HASH_BLOCK_SIZE = 64 * 1024


class Loader:

    def discover_documents(self,input_path : str | None = Path)->list[Path]:
        path=input_path
        file_list=[]
        try:
            if not path.exists():
                raise  FileNotFoundError(f"No Dcouments found {path}:")
            for ext in SUPPORTED_EXTENSIONS:
                file_list.extend(path.rglob("*{ext}"))

                return file_list
        except FileNotFoundError as e:
            print(e)

    def validate_documents(self, file_path:str | None=Path )->bool:

        path=file_path
        try :
            if not path.exists():
                #raise FileNotFoundError(f" File Not Found")
                return False
  
            if path.lower.suffix() not in SUPPORTED_EXTENSIONS:
                return False
                #raise TypeError(f"Unsupported File Type")

            if path.stat().st_size < 0:
                return False
                #raise ValueError(f"No content")

            if path.stat().st_size()>MAX_FILE_SIZE:
                return False
               

            #header validation

            with open(path,"rb") as file:
                header =file.read(16)

            extension = path.suffix.lower()
            expected_signature = FILE_SIGNATURES.get(extension)


            if expected_signature is not None:
                if not header.startswith(expected_signature):
                    return False

        except TypeError:
            raise TypeError("Path must be string or Pathlike objects ")
        except OSError:
            raise OSError("Invalid filesystem Path")

        return True
    
    def generate_file_hash(self,file_path:str | None =Path)->str:
        file=file_path
        hasher = hashlib.sha256()
        with open("file","rb") as f:
            while True:
                data=f.read(HASH_BLOCK_SIZE)

                if not data:
                    break;
                else:
                hasher.update(data)

        file_hash=hasher.hexdigest()

        return file_hash
                    
    def generate_id(self,file_hash:str | None) ->UUID:

        file_hash=file_hash
        try:
            if not  re.fullmatch("[0-9a-fA-F]{64}",file_hash):
                raise ValueError(f" Invalid hash :{file_hash}")

            file_hash=file_hash.lower()
            file_hash="doc_"+file_hash
            
            url_uuid = uuid.uuid5(uuid.NAMESPACE_URL, file_hash)
            return url_uuid

        except ValueError :
            raise ValueError(f"Invalid hash")

    def load_documents(self,source_path :str | Path )->list[RawDocument]:

        # document discovered

        file_path:list[Path]=self.discover_documents(source_path)

        documents: list[RawDocument] = []
        seen_hashes: set[str] = set()

        for file in file_path:

            try:
                if not self.validate_documents(file):
                    continue

                file_hash = self.generate_file_hash(file_path)

                if file_hash in seen_hashes:
                    continue
                    
                document_id:UUID= self.generate_document_id(file_hash)

                document=RawDocument(
                    document_id=document_id,
                    file_path=file_path,
                    file_name=file_path.name,
                    file_type=file_path.suffix.lower()
                    file_size=file_path.stat().st_size()
                    file_hash=file_hash
                )

                documents.append(document)
                seen_hashes.add(file_hash)

            except OSError :
                raise OSError("File not found or wrong path")
            continue

        return documents
            

if __name__=="__main__":
    main()


    