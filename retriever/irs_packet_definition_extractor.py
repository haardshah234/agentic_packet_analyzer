from structure_models.packet_structure_required import PacketCollection
from langchain_core.documents import Document
from retriever.retrieve_document_sections import get_section
from logger.time_logger import time_log
from langchain_groq import ChatGroq
from functools import lru_cache

@time_log
def extract_packets(chunks: list[Document]) -> PacketCollection:
    """
    Extract distinct network packet definitions from the IRS using an LLM
    and convert them into a structured PacketCollection.

    Retrieves the relevant IRS content from section 3 of the document
    using get_section(), then supplies the extracted context to a
    ChatGroq language model.

    Uses LangChain's structured output functionality with the
    PacketCollection schema to enforce a predefined structure for
    the extracted packet definitions.

    The LLM is instructed to:
        - Extract every distinct network packet definition.
        - Keep different packet types separate.
        - Extract all fields belonging to each packet.
        - Preserve the field order specified in the IRS.
        - Avoid inventing field names, sizes, offsets or properties.
        - Represent unspecified field sizes as null.
        - Identify explicitly variable-length fields.
        - Include the reference section for each packet.
        - Include assumptions only when necessary.
        - Distinguish actual packet definitions from illustrative
          examples.

    Args:
        chunks (list[Document]): Section-based LangChain Document
            objects extracted from the IRS using DocxLoader.
            The documents are passed to get_section() to retrieve
            the content associated with section 3.

    Returns:
        PacketCollection: Structured collection of network packet
            definitions extracted from the IRS, conforming to the
            PacketCollection schema.

    Raises:
        Exception: May propagate exceptions originating from section
            retrieval, LLM invocation, structured output parsing or
            model communication.

    Note:
        Uses the ChatGroq model "openai/gpt-oss-120b" with temperature
        set to 0 and a maximum output token limit of 8192.

        The function performs LLM-based information extraction;
        it does not independently verify the correctness of the
        extracted packet definitions against the original IRS.
    """
    context = get_section(chunks, 3)
    
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        max_tokens=8192
    )

    structured_llm = llm.with_structured_output(PacketCollection)

    response = structured_llm.invoke(
        [
            (
                "system",
                
                """
                You are a senior network protocol engineer.

                Your task is to extract every distinct network packet definition
                from the supplied IRS sections.

                Rules:
                - Extract every distinct packet definition.
                - Never combine different packet types.
                - Extract every field belonging to each packet.
                - Preserve the order of fields as specified in the IRS.
                - Do not invent field names, sizes, offsets or properties.
                - Use null for unspecified field sizes.
                - Mark explicitly variable-length fields as variable.
                - Include the reference section for each packet.
                - Include assumptions only when genuinely necessary.
                - Do not treat examples as separate packet definitions
                unless the IRS explicitly defines them as packet types.
                """

            ),
            ("human", context)
        ]
    )
    return response