import re
import unicodedata
from dataclasses import replace
from schemas import ProcessedDocument


class Normalize:

    FENCE_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})")

    def normalize_document(
        self, document: ProcessedDocument
    ) -> ProcessedDocument:

        text = document.markdown_content

        lines = text.splitlines(keepends=True)

        normalized_sections = []
        prose_buffer = []

        active_fence = None
        active_math = None

        def flush_buffer():

            if not prose_buffer:
                return

            prose = "".join(prose_buffer)

            prose = self.normalize_control_characters(prose)
            prose = self.normalize_unicode(prose)
            prose = self.normalize_whitespace(prose)
            prose = self.normalize_blank_lines(prose)

            normalized_sections.append(prose)

            prose_buffer.clear()

        for line in lines:

            stripped = line.strip()

            # Handling active code blocks
            if active_fence is not None:

                normalized_sections.append(line)

                fence_character = active_fence[0]
                fence_length = len(active_fence)

                closing_pattern = (
                    r"^ {0,3}"
                    + re.escape(fence_character)
                    + r"{"
                    + str(fence_length)
                    + r",}[ \t]*$"
                )

                if re.fullmatch(
                    closing_pattern,
                    line.rstrip("\r\n")
                ):
                    active_fence = None

                continue

            # Handling active mathematical blocks
            if active_math is not None:

                normalized_sections.append(line)

                if active_math in stripped:
                    active_math = None

                continue

            # Detect opening code fences
            fence_match = self.FENCE_PATTERN.match(line)

            if fence_match:

                flush_buffer()

                active_fence = fence_match.group(1)

                normalized_sections.append(line)

                continue

            # Detect mathematical blocks
            if stripped.startswith("$$"):

                flush_buffer()

                if "$$" not in stripped[2:]:
                    active_math = "$$"

                normalized_sections.append(line)

                continue

            if stripped.startswith(r"\["):

                flush_buffer()

                if r"\]" not in stripped[2:]:
                    active_math = r"\]"

                normalized_sections.append(line)

                continue

            # Preserve whitespace-only lines
            # inside ordinary prose buffer
            if not stripped:

                prose_buffer.append(line)

                continue

            # Protect tables and indented content
            if self.is_protected_block(line):

                flush_buffer()

                normalized_sections.append(line)

                continue

            # Protect inline code and mathematics
            if (
                "`" in line
                or re.search(r"\$[^$\n]+\$", line)
                or r"\(" in line
                or r"\)" in line
            ):

                flush_buffer()

                normalized_sections.append(line)

                continue

            prose_buffer.append(line)

        flush_buffer()

        normalized_text = "".join(normalized_sections)

        return replace(
            document,
            markdown_content=normalized_text
        )

    def normalize_unicode(self, text: str) -> str:

        return unicodedata.normalize("NFC", text)

    def normalize_control_characters(self, text: str) -> str:

        # Standardizing line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Handle page separators
        text = text.replace("\f", "\n")

        # Removing control characters
        pattern = r"[\x00-\x08\x0B\x0E-\x1F\x7F-\x9F]"

        text = re.sub(pattern, "", text)

        return text

    def normalize_whitespace(self, text: str) -> str:

        # Non-breaking spaces
        text = text.replace("\u00A0", " ")

        # Repeating internal spaces
        pattern = r"(?<=\S) {2,}(?=\S)"

        text = re.sub(pattern, " ", text)

        return text

    def normalize_blank_lines(self, text: str) -> str:

        # Removing whitespace from empty lines
        text = re.sub(
            r"^[ \t]+$",
            "",
            text,
            flags=re.MULTILINE
        )

        # Replace multiple newlines
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text

    def is_protected_block(self, text: str) -> bool:

        protected_patterns = [
            r"^ {0,3}(`{3,}|~{3,})",
            r"^\s*\|.*\|\s*$",
            r"^\s*(\$\$|\\\[|\\\])",
            r"^( {4,}|\t)"
        ]

        return any(
            re.match(pattern, text)
            for pattern in protected_patterns
        )