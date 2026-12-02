from structure_models.packet_structure_required import PacketCollection
from retriever.retrieve_document_sections import get_section
from langchain_core.messages import ToolMessage
from langchain_core.documents import Document
from langchain.agents import create_agent
from logger.time_logger import time_log
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from functools import lru_cache
from groq import APIStatusError
from logger.colors import *

import re

def clean_html_table(text):
    text = re.sub(r"</td\s*>", " | ", text, flags=re.I)
    text = re.sub(r"</th\s*>", " | ", text, flags=re.I)
    text = re.sub(r"</tr\s*>", "\n", text, flags=re.I)

    text = re.sub(r"<(?:table|thead|tbody|tfoot)\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"</(?:table|thead|tbody|tfoot)\s*>", "", text, flags=re.I)
    text = re.sub(r"<tr\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"<t[dh]\b[^>]*>", "", text, flags=re.I)

    return text.strip()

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
    
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        max_tokens=8192
    )

    # @tool
    # def retrieve_irs_section(section_number: str = "3") -> str:
    #     """Retrieve an IRS section using its section number."""
    #     print(deep_pink, "Identified Section number:", section_number, reset)
    #     return get_section(chunks, section_number)

    # section_agent = create_agent(
    #     model=llm,
    #     tools=[retrieve_irs_section],
    #     system_prompt="""
    #     You are an IRS document retrieval assistant.

    #     Your task is to identify the IRS section containing
    #     network packet definitions.

    #     Use the retrieve_irs_section tool to retrieve the relevant section.

    #     If you cannot confidently identify the section, use section 3.
    #     Return the retrieved section content without summarizing it.
    #     """
    # )

    # try:
    #     section_result = section_agent.invoke({
    #         "messages": [
    #             {
    #                 "role": "user",
    #                 "content": "Find and retrieve the section containing network packet definitions."
    #             }
    #         ]
    #     })

    #     tool_messages = [
    #         message for message in section_result["messages"]
    #         if isinstance(message, ToolMessage)
    #     ]

    #     context = (
    #         tool_messages[-1].content
    #         if tool_messages
    #         else get_section(chunks, "3")
    #     )
    # except APIStatusError:
    #     print("Hey")
    #     context = get_section(chunks, 3)

    structured_llm = llm.with_structured_output(PacketCollection)

    context = get_section(chunks, 3)
    context = context.replace("\n\n", "\n")
    context = context.replace("<table>","")
    context = context.replace("</table>","")
    context = context.replace("<td>","")
    context = context.replace("</td>\n","| ")
    context = context.replace("<tr>\n","<tr>")
    context = context.replace("#","")
    while "  " in context:
        context = context.replace("  "," ")
    print(lavender,context,reset)
    print(lavender, "The AI Model is converting IRS packets into json, this may take a few seconds...",reset)
    # context = clean_html_table(context)
    # print(coral,context,reset)
    response = structured_llm.invoke(
        [
            (
                "system",
                
                """
You are a senior network protocol engineer.

Your task is to extract every distinct network packet definition
from the supplied IRS sections. I will give you the fields in rows. The first row will be the headers row.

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