from logger.colors import *
from logger.time_logger import time_log
from result_generators.generate_report import generate_report
from packet_analyzer.fetch_packet_definitions import fetch_packet_definitions
from packet_analyzer.validate_testcase_datatypes import validate_testcases_datatypes
from testcase_web_interface.server import start_server, wait_for_testcase_submission
from packet_analyzer.match_packets_using_regex import match_packets_using_regex_and_extract_fields
from packet_analyzer.compare_extracted_and_expected_fields import compare_extracted_and_expected_fields
import pprint

@time_log
def analyze_packets(stop_after_first_match=False):
    """
    Execute the packet analysis workflow by comparing fields extracted
    from captured Wireshark packets against user-submitted expected
    testcase values and the corresponding IRS packet definitions.

    The workflow consists of the following stages:

        1. Load packet definitions from the project's stored JSON data.
        2. Start the testcase web interface using the loaded definitions.
        3. Wait for the user to submit expected packet field values.
        4. Match captured network packets against the packet definitions
           using regular expressions and extract their individual fields.
        5. Check whether the submitted testcase values match the
           datatypes specified in the packet definitions.
        6. Compare the extracted packet fields against the expected
           testcase values.
        7. Generate an analysis report containing the comparison results
           and associated packet metadata.

    Args:
        stop_after_first_match (bool, optional): If True, stop searching
            after the first successful match for each packet definition.
            If False, continue searching for all matching packets.
            Defaults to False.

    Returns:
        None: Coordinates the packet analysis workflow and generates
            the final report. Does not explicitly return a value.

    Side Effects:
        - Loads packet definitions from JSON storage.
        - Starts the local testcase web server.
        - Waits for testcase submission.
        - Performs packet matching and field extraction.
        - Prints a message if no testcases are submitted.
        - Generates the final packet analysis report.

    Notes:
        Packet matching and field extraction are performed before
        checking whether expected testcases were submitted.

        If no expected testcases are received, the function terminates
        without datatype validation, field comparison or report
        generation.
    """
    #stop_after_first_match = True
    #  Open 2 files
    #  1st file: Packet Definitions
    packet_definitions = fetch_packet_definitions()
    server, testcase_queue = start_server(packet_definitions)
    #  Fetch expected field values (Testcases/ITP)            
    expected_fields = wait_for_testcase_submission(server,testcase_queue)
    extracted_fields,metadata = match_packets_using_regex_and_extract_fields(packet_definitions,stop_after_first_match)
    if not expected_fields:
        print("Testcases not found. Nothing to match against.")
        return
    #  Compare and validate
    validate_testcases_datatypes(expected_fields, packet_definitions)
    results = compare_extracted_and_expected_fields(extracted_fields, expected_fields)#, metadata)
    # print(crimson)
    # #pprint.pp(metadata, indent=4)
    # print(metadata)
    # print(reset)
    # print(electric_blue, packet_definitions, reset)
    # print(emerald,extracted_fields,reset)
    # print(coral,expected_fields,reset)
    # print(f"{gold}{results}{reset}")
    # Generate Reports
    generate_report(expected_fields,extracted_fields,packet_definitions,metadata, results)
    
if __name__ == "__main__":
    analyze_packets()