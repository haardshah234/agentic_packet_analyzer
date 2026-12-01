from dotenv import load_dotenv
load_dotenv()

from pathlib import Path

from logger.time_logger import time_log
from retriever.irs_file_selector import fetch_irs
from chunker.chunk_irs_document import chunk_docx
from result_generators.export_chunks_to_json import jsonify_doc
from retriever.irs_packet_definition_extractor import extract_packets
from packet_analyzer.packet_analyzer_hub import analyze_packets
from result_generators.save_packet_definitions_to_jsons import save_packets_as_json
from result_generators.clean_json_generator import generate_clean_packets

project_root = Path(__file__).parent

@time_log
def main():
    """
    Execute the complete IRS-based network packet analysis pipeline.

    Orchestrates two primary workflows:

    1. IRS Document Processing:
        - Fetches the IRS document.
        - Chunks the document into sections.
        - Converts the extracted chunks into JSON for inspection.
        - Uses the LLM to extract packet definitions into a
          structured format.
        - Saves the extracted packet definitions as JSON.

    2. Wireshark Capture Processing:
        - Processes a Wireshark-exported JSON capture.
        - Generates cleaned packet data and saves it as
          clean_packets.json.
        - Analyzes the captured packets against the extracted
          IRS packet definitions.

    This function serves as the central entry point for the
    application's end-to-end packet analysis workflow.

    Returns:
        None: Executes the pipeline without explicitly returning
        a value.
    """

    #  IRS Chunking
    #------------
    filepath = fetch_irs()

    chunks = chunk_docx(filepath)

    jsonify_doc(chunks) #For personal verification of chunking.

    #   Extracting the packets in structured format
    response_packets_list = extract_packets(chunks)

    #   Saving the packets in json for ease of future use
    save_packets_as_json(response_packets_list)
    #-----------------------------------------------------

    #  Wireshark Parsing
    #  Expected file: JSON file (<capture>.pcapng opened in Wireshark and exported as JSON.)
    #  O/p file: clean_packets.json in jsons folder
    generate_clean_packets()

    # Find Packet patterns in clean packets for analysis.
    analyze_packets()


if __name__ == "__main__":
    main()