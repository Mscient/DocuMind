from schemas import Chunk,ProcessedDocument
import hashlib
from dataclasses import dataclass
import tiktoken

EMBEDDING_MODEL = "text-embedding-3-small"

SEPARATORS = [
    "\n\n",  # Paragraph
    "\n",    # Line
    ". ",    # Sentence
    "? ",    # Question
    "! ",    # Exclamation
    " ",     # Word
]

@dataclass
class ChunkConfig:
    chunk_size=500
    min_chunk_size=50
    chunk_overlap=50
    preserve_table=True
    preserve_code_block=True
    preserve_equations=True
    include_heading=True
    tokenizer = tiktoken.encoding_for_model(EMBEDDING_MODEL)
    
    def __post_init__(self):
        
        if self.chunk_overlap>=self.chunk_size:
            raise ValueError("Chunk overlap must be less than chunk size")

        elif self.min_chunk_size>=self.chunk_size:
            raise ValueError("Min chunk size should not overlap the chunk size")

        elif self.chunk_size<=0:
            raise ValueError("Chunk size should not be negative")

        elif self.chunk_overlap <0:
            raise ValueError("Chunk overlap can not be neagtive")

        elif self.min_chunk_size<=0:
            raise ValueError("Min chunk size can not be negative")

    def generate_chunk_id(document:ProcessedDocument,chunk_index:int,content:str)->str:
            # using unambigiour represention , so it doesn't affect hashing
            data={"document":document,"chunk":chunk_index,"content":content}
            canonical_bytes = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            return hashlib.sha256(canonical_bytes).hexdigest()

    def count_tokens(text: str) -> int:
        if not text:
            return 0
        tokens=tokenizer.encode(text)        
        no_tokens=len(tokens)
        return no_tokens

    def recursive_split(text:str,chunk_size:int,separators:list[str])->list[str]:

        if not text:
            return []

        result=[]

        token_count=count_tokens(text)

        if token_count<=chunk_size:
            return [text]
        
        else:
            for i,sep in enumerate(separators):
                if not sep or sep not in text:
                    continue
                parts = re.split(f"({re.escape(sep)})", text)

                pieces = []

                for j in range(0, len(parts), 2):
                    piece = parts[j]

                    if j + 1 < len(parts):
                        piece += parts[j + 1]

                    pieces.append(piece)

                for res in pieces:
                    if not res:
                        continue
                    if count_tokens(res)<=chunk_size:
                        result.append(res)
                    else:
                        result.extend(recursive_split(res,chunk_size,separators[i+1:]))

                return result 
            
            return split_by_tokens(text, chunk_size)

    def split_by_tokens(text:str,chunk_size:int)->list[str]:

        if not text:
            return []

        if not chunk_size>0:
            raise ValueError("Chunk size can not be negative")

        result=[]
        token=tokenizer.encode_ordinary(text)
        start=0

        while start<len(token):

            end=min(start+chunk_size,len(token))

            while end>start:
                try:
                    token_slice = token[start:end]
                    retext=tokenizer.decode(token_slice,erros="strict")
                    result.append(retext)

                    break
                except UnicodeDecodeError:
                    end -= 1

            if end==start:
                raise ValueError(" Chunk size is too small to decode a complete Unicode character")
            
            start=end

        return result
 
    def merge_tokens(pieces: list[str], config: ChunkConfig) -> list[str]:
 
        if not pieces:
          return []
 
        result = []
        current_chunk = ""
        current_overlap = ""

        for piece in pieces:
        
            combined = current_chunk + piece

            if count_tokens(combined) <= config.chunk_size:
                current_chunk = combined

            else:
                result.append(current_chunk)

                available_space = config.chunk_size - count_tokens(piece)

                overlap_size = min(
                    config.chunk_overlap,
                    available_space
                )

                overlap = ""

                if overlap_size > 0:
                
                    tokens = tokenizer.encode_ordinary(current_chunk)
                    overlap_tokens = tokens[-overlap_size:]

                    while overlap_tokens:
                    
                        try:
                            overlap = tokenizer.decode(
                                overlap_tokens,
                                errors="strict"
                            )

                            if count_tokens(overlap + piece) <= config.chunk_size:
                                break
                            
                        except UnicodeDecodeError:
                            pass
                        
                        overlap = ""
                        overlap_tokens = overlap_tokens[1:]

                current_overlap = overlap
                current_chunk = overlap + piece

        if current_chunk:
            if result and count_tokens(current_chunk) < config.min_chunk_size:
                remaining_text = current_chunk[len(current_overlap):]

                combined = result[-1] + remaining_text

                if count_tokens(combined) <= config.chunk_size:
                    result[-1] = combined

                else:
                    result.append(current_chunk)
            else:
                result.append(current_chunk)

        return result

    def split_table(table:str,config:ChunkConfig)->list[str]:

 





         
    