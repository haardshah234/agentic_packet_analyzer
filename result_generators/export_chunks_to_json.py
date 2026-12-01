from langchain_core.documents import Document
from logger.time_logger import time_log
from pathlib import Path
import json

project_root = Path(__file__).parent.parent

@time_log
def jsonify_doc(chunks: list[Document]):
    """
    Serialize extracted IRS document sections into a JSON file
    for inspection and verification of the chunking process.

    Iterates through the section-based Document objects returned
    by the document loader and stores each chunk with its
    sequential ID, metadata and original text content.

    The generated JSON preserves the extracted section content
    and associated metadata, allowing the document's chunking
    results and structural information to be inspected without
    accessing the original Document objects.

    Args:
        chunks (list[Document]): List of LangChain Document objects
            representing the sections extracted from the IRS.
            Each Document contains:
                - page_content: Original extracted section text.
                - metadata: Associated structural information,
                  such as heading level.

    Returns:
        None: Writes the serialized chunk data to
            jsons/chunks.json without explicitly returning a value.

    Side Effects:
        Creates or overwrites jsons/chunks.json in the project
        root directory.

    Note:
        This function is intended for debugging and manual
        verification of document chunking. It does not perform
        additional text processing, embedding generation or
        semantic indexing.
    """
    mydict = {}
    chunk_no = 1
    for chunk in chunks:
        mydict[f"chunk_{chunk_no}"] = {}
        mydict[f"chunk_{chunk_no}"]["id"] = chunk_no
        mydict[f"chunk_{chunk_no}"]["metadata"] = chunk.metadata
        mydict[f"chunk_{chunk_no}"]["page_content"] = chunk.page_content
        chunk_no += 1
    with open(project_root/"jsons/chunks.json","w",encoding="utf-8") as file:
        file.write(json.dumps(mydict, indent=4))