from logger.time_logger import time_log
from langchain_core.documents import Document

@time_log
def print_third_headings(chunks: list[Document]) -> None:
    """
    Print the content of all IRS document chunks belonging to heading level 3.

    Iterates through the section-based Document objects and identifies
    chunks whose metadata specifies a heading_level of 3.

    Prints the original page_content of each matching chunk without
    modifying or returning the extracted document content.

    Args:
        chunks (list[Document]): List of LangChain Document objects
            extracted from the IRS using DocxLoader. Each document
            must contain heading_level in its metadata.

    Returns:
        None: Prints the content of matching document chunks to
            the standard output.

    Note:
        Intended primarily for inspecting third-level IRS headings
        and verifying the document's hierarchical chunking.
    """
    for chunk in chunks:
        if chunk.metadata["heading_level"] == 3:
            print(chunk.page_content)

@time_log
def get_section(chunks: list[Document], section_number:float):
    """
    Retrieve and concatenate IRS document chunks belonging to a
    specified numbered section.

    Iterates through the supplied Document objects and identifies
    chunks whose heading metadata starts with the string
    representation of the requested section number.

    Matching chunks are collected in their original iteration order
    and their page_content is concatenated using double newlines.

    If the supplied section number represents a whole number,
    it is converted to an integer before matching.

    Args:
        chunks (list[Document]): List of LangChain Document objects
            extracted from the IRS. Each document must contain a
            heading field in its metadata.

        section_number (float): Number of the IRS section to retrieve.
            Integer values are normalized to integers before matching.
            For example, 3.0 is converted to 3, while 3.1 remains 3.1.

    Returns:
        str: Concatenated original text content of all matching
            document chunks, separated by double newlines.
            Returns an empty string if no matching chunks are found.

    Note:
        Matching is performed using str.startswith() on the heading
        metadata. This is a prefix-based comparison, not an exact
        section-number match.

        The function does not perform semantic retrieval, recursive
        subsection traversal or relevance ranking.
    """
    section_content = []
    if section_number == int(section_number):
        section_number = int(section_number)
    for chunk in chunks:
        heading = chunk.metadata["heading"]
        if (heading == str(section_number) or heading.startswith(f"{section_number}.")):
            section_content.append(chunk.page_content)
    return "\n\n".join(section_content)

