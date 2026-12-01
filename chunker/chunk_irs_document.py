from structured_docx_loader import DocxLoader
from logger.time_logger import time_log

@time_log
def chunk_docx(file_path):
    """
    Load an IRS Word document and divide it into structurally
    organized sections using StructuredDocxLoader.

    Uses heading-based section extraction to preserve the
    hierarchical organization of the original document instead
    of splitting its content into arbitrary text segments.

    Tables are represented in HTML format to retain their
    tabular structure during document extraction.

    Args:
        file_path (str): Filesystem path to the IRS document.
            Supports Word document formats accepted by
            StructuredDocxLoader.

    Returns:
        list[Document]: A list of LangChain-compatible Document
            objects, each representing an extracted document
            section. Each Document contains the section's text
            in page_content and associated structural information
            in metadata, such as heading_level.

    Note:
        The loader operates in sections mode and uses HTML
        formatting for tables.

    """
    loader:DocxLoader = DocxLoader(file_path, mode="sections", table_format="html")
    chunks = loader.load()
    return chunks