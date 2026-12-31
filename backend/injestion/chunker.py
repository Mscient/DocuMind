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

        if not table.strip();
            return []

        if count_tokens(table)<=config.chunk_size:
            return [table]

        lines=table.splitlines()


        if len(lines) < 3:
            return recursive_split(table, config.chunk_size, SEPARATORS)

        header = "\n".join(lines[:2])
        rows = lines[2:]
         

        current_chunk=header
        result=[]

        available_space=config.chunk_size-count_tokens(header+"\n")



        if available_space <=0:
            raise ValueError("Table fences exceed chunk capacity")


        for line in lines:

            combined=current_lines+[lines]

            if count_tokens(combined) <= config.chunk_size:
                current_chunk=combined

            else:

                if current_chunk !=header:
                    result.append(current_chunk)

                new_chunk=header+"\n"+row

                if count_chunk(new_chunk)<=config.chunk_size:
                    current_chunk=new_chunk
                else:

                    parts=recursive_split(row,available_space,SEPARATORS)

                    for part in parts:

                        chunk=header+"\n"+part

                        if count_token(chunk) >config.chunk_size:
                            raise ValueError(
                                " Table fragement exccceds chunk size "
                                )

                        result.append(chunk)

        if current_chunk != header:
            result.append(current_chunk)

        return result

    def split_code_block(code: str, config: ChunkConfig) -> list[str]:




        if not code.strip():
            return []

        if count_tokens(code) <= config.chunk_size:
            return [code]

        lines = code.splitlines()

        if (
            len(lines) < 2
            or not lines[0].lstrip().startswith(("```", "~~~"))
            or not lines[-1].strip().startswith(lines[0].lstrip()[:3])
        ):
            return split_by_tokens(code, config.chunk_size)

        opening_fence = lines[0]
        closing_fence = lines[-1]

        code_lines = lines[1:-1]

        result = []
        current_lines = []

        available_space = config.chunk_size - count_tokens(
            opening_fence + "\n\n" + closing_fence
        )

        if available_space <= 0:
            raise ValueError("Code fences exceed chunk capacity")

        for line in code_lines:

            combined_lines = current_lines + [line]

            combined = (
                opening_fence
                + "\n"
                + "\n".join(combined_lines)
                + "\n"
                + closing_fence
            )

            if count_tokens(combined) <= config.chunk_size:
                current_lines.append(line)

            else:

                if current_lines:

                    chunk = (
                        opening_fence
                        + "\n"
                        + "\n".join(current_lines)
                        + "\n"
                        + closing_fence
                    )

                    result.append(chunk)
                    current_lines = []

                single_line = (
                    opening_fence
                    + "\n"
                    + line
                    + "\n"
                    + closing_fence
                )

                if count_tokens(single_line) <= config.chunk_size:
                    current_lines = [line]

                else:

                    parts = split_by_tokens(line, available_space)

                    for part in parts:

                        chunk = (
                            opening_fence
                            + "\n"
                            + part
                            + "\n"
                            + closing_fence
                        )

                        if count_tokens(chunk) > config.chunk_size:
                            raise ValueError(
                                "Code fragment exceeds chunk size"
                            )

                        result.append(chunk)

        if current_lines:

            chunk = (
                opening_fence
                + "\n"
                + "\n".join(current_lines)
                + "\n"
                + closing_fence
            )

            result.append(chunk)

        return result

    def split_equation(equation: str, config: ChunkConfig) -> list[str]:

        if not equation:
            return []

        if count_tokens(equation)<=config.chunk_size:
            return [equation]

        if not config.preserve_equations:
            recursive_split(equation,config.chunk_size,SEPARATORS)

        delimiters=[
            ("$$","$$"),
            (r"\[",r"\]"),
            (r"\(",r"\)"),
            ("$","$")
        ]

        equation=equation.strip()


        for opening,closing in delimiters:

            if (
                equation.startswith(opening)
                and equation.endswith(closing)
            ):
                content=equation[len(opening):-len(closing)]

                available_space=config.chunk_size-count_tokens(opening+ "\n\n" +closing)

                if available_space<=0:
                    raise ValueError("Equation delimimters exceed chunk capacity")

                parts=recursive_split(
                    content,
                    available_space,
                    [r"\\","\n"," "]
                )

                result=[]

                for part in parts:

                    chunk=opening+"\n"+part+"\n"+closing

                    if count_tokens(chunk) >config.chunk_size:
                        raise ValueError(" Equation fragement chunk szie")

                    result.append(chunk)

                return result
        return split_by_tokens(equation,config.chunk_size)

    
    def update_heading_path(heading_stack: list[tuple[int, str]],level: int,heading: str) -> list[str]:

        if not 1 <= level <= 6:
            raise ValueError("Invalid heading level")

        heading = heading.strip()

        if not heading:
            return [title for _, title in heading_stack]

        while heading_stack and heading_stack[-1][0] >= level:
            heading_stack.pop()

        heading_stack.append((level, heading))

        return [title for _, title in heading_stack]
            
    def create_chunk(
    content: str,document_id: str,file_name: str,chunk_index: int,
    content_type: str,heading_path: list[str],page_numbers: list[int],
    metadata: dict[str, Any] | None = None) -> Chunk:

        if not content.strip():
            raise ValueError("Chunk content cannot be empty")

        if chunk_index < 0:
            raise ValueError("Chunk index cannot be negative")

        chunk_id = generate_chunk_id(
            document_id,
            chunk_index,
            content
        )

        token_count = count_tokens(content)

        section_heading = (
            heading_path[-1] if heading_path else None
        )

        return Chunk(
            chunk_id=chunk_id,
            document_id=document_id,
            file_name=file_name,
            page_numbers=sorted(set(page_numbers)),
            section_heading=section_heading,
            heading_path=heading_path.copy(),
            content=content,
            content_type=content_type,
            chunk_index=chunk_index,
            token_count=token_count,
            metadata=metadata.copy() if metadata else {}
        )

    def chunk_document(
    document: ProcessedDocument,
    config: ChunkConfig
) -> list[Chunk]:

        if not document.markdown_content.strip():
            return []

        content = document.markdown_content
        metadata = document.metadata

        document_id = document.document_id

        file_name = (
            metadata.get("file_name")
            or Path(document.source_path).name
        )

        chunks = []
        heading_stack = []
        heading_path = []
        chunk_index = 0

        pattern = re.compile(
            r"^```[^\n]*\n[\s\S]*?^```[ \t]*$"
            r"|^~~~[^\n]*\n[\s\S]*?^~~~[ \t]*$"
            r"|^\$\$[\s\S]*?\$\$[ \t]*$"
            r"|^\\\[[\s\S]*?\\\][ \t]*$"
            r"|^#{1,6}[ \t]+[^\n]+"
            r"|^\|[^\n]*\|[ \t]*(?:\n\|[^\n]*\|[ \t]*)+",
            re.MULTILINE
        )

        blocks = []
        position = 0

        for match in pattern.finditer(content):

            if match.start() > position:

                text = content[position:match.start()]

                if text.strip():
                    blocks.append(("text", text))

            block = match.group()

            if block.startswith(("```", "~~~")):
                blocks.append(("code", block))

            elif block.startswith(("$$", r"\[")):
                blocks.append(("equation", block))

            elif block.startswith("#"):
                blocks.append(("heading", block))

            elif block.startswith("|"):
                blocks.append(("table", block))

            position = match.end()

        remaining = content[position:]

        if remaining.strip():
            blocks.append(("text", remaining))

        for content_type, block in blocks:

            if content_type == "heading":

                heading_match = re.match(
                    r"^(#{1,6})\s+(.+)$",
                    block
                )

                if heading_match:

                    level = len(heading_match.group(1))
                    heading = heading_match.group(2).strip()

                    heading_path = update_heading_path(
                        heading_stack,
                        level,
                        heading
                    )

                continue

            if content_type == "table" and config.preserve_tables:

                parts = split_table(block, config)

            elif content_type == "code" and config.preserve_code_blocks:

                parts = split_code_block(block, config)

            elif content_type == "equation":

                parts = split_equation(block, config)

            else:

                pieces = recursive_split(
                    block,
                    config.chunk_size,
                    SEPARATORS
                )

                parts = merge_tokens(pieces, config)

            for part in parts:

                if not part.strip():
                    continue

                if count_tokens(part) > config.chunk_size:
                    raise ValueError(
                        "Generated chunk exceeds token limit"
                    )

                chunk = create_chunk(
                    content=part,
                    document_id=document_id,
                    file_name=file_name,
                    chunk_index=chunk_index,
                    content_type=content_type,
                    heading_path=heading_path,
                    page_numbers=[],
                    metadata={
                        "file_type": metadata.get("file_type"),
                        "conversion_method": metadata.get(
                            "conversion_method"
                        )
                    }
                )

                chunks.append(chunk)

                chunk_index += 1

        return chunks

    