
import re


def chunk_text(text, chunk_size=500):
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    sections = []
    current_section = ""

    for line in lines:
        is_heading = (
            bool(re.match(r"^\d+(\.\d+)*\.?\s+\S+", line))
            or (
                len(line) < 100
                and line.istitle()
            )
        )

        if is_heading and current_section:
            sections.append(current_section)
            current_section = line
        else:
            current_section += " " + line if current_section else line

    if current_section:
        sections.append(current_section)

    chunks = []
    current_chunk = ""

    for section in sections:
        sentences = re.split(r"(?<=[.!?])\s+", section)

        for sentence in sentences:
            if not sentence:
                continue

            candidate = (
                current_chunk + " " + sentence
                if current_chunk else sentence
            )

            if len(candidate) <= chunk_size:
                current_chunk = candidate
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())

                current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks



if __name__ == "__main__":
    from chatbot.pdf_reader import extract_text_from_pdf

    text = extract_text_from_pdf("sample.pdf")
    chunks = chunk_text(text)

    print(f"Total chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks, start=1):
        print(f"\nChunk {index} ({len(chunk)} characters):")
        print(chunk)
