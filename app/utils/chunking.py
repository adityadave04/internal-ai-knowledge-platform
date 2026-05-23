def chunk_text(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 200
):

    if not text:
        return []

    text = text.strip()

    text = text.replace("\\n", " ")
    text = text.replace("\n", " ")

    text = " ".join(text.split())

    chunks = []

    start = 0

    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end]

        # avoid ugly mid-word cuts if possible
        if end < text_length:

            last_space = chunk.rfind(" ")

            if last_space != -1:
                chunk = chunk[:last_space]
                end = start + last_space

        chunk = chunk.strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap

        if start < 0:
            start = 0

    return chunks