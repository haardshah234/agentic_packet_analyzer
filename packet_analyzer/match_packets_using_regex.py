import re
from logger.colors import *
from langchain_core.tools import tool
from packet_analyzer.fetch_payloads import clean_payload
from packet_analyzer.fetch_testcases import fetch_testcases
from packet_analyzer.extract_each_field import extract_each_field
from packet_analyzer.fetch_clean_packets import fetch_clean_packets
from packet_analyzer.generate_regex import generate_regex_for_full_packet

def match_packets_using_regex_and_extract_fields(packet_definitions,stop_after_first_match):
    """
    Match cleaned Wireshark packet payloads against the supplied IRS packet
    definitions using dynamically generated regular expressions, and
    extract individual field values from successfully matched packets.

    Iterates through each packet definition and searches the cleaned
    Wireshark TCP payloads for matching packet structures.

    For packet definitions containing length-prefixed fields, the function
    progressively resolves variable-field sizes by extracting length-prefix
    values from partial regex matches. It then generates the complete
    packet regex using the resolved sizes.

    For every successful packet match, the function:
        - Extracts individual field values using extract_each_field().
        - Collects associated Wireshark frame metadata.
        - Stores extracted fields and metadata under the corresponding
          packet definition name.

    Args:
        packet_definitions (list[dict]): Packet definitions extracted from
            the IRS document. Each definition contains a packet name and
            its associated field specifications, including boundary types,
            field sizes and fixed values.

        stop_after_first_match (bool): If True, stops searching additional
            payloads after the first successful match for each packet
            definition. If False, continues searching all available
            payloads.

    Returns:
        tuple[dict, dict]:
            - extracted_fields (dict): Maps packet names to lists of
              dictionaries containing the extracted field values from
              successfully matched packets.
            - metadata (dict): Maps packet names to lists of dictionaries
              containing the associated Wireshark frame metadata.

    Side Effects:
        - Fetches cleaned Wireshark packet data.
        - Prints packet processing progress, payloads, regex patterns,
          length-prefix values and matching results.
        - Prints extracted field values for successfully matched packets.

    Notes:
        - Packet matching is performed independently for each packet
          definition.
        - Length-prefixed fields require their sizes to be resolved
          before a complete packet regex can be generated.
        - The returned dictionaries contain entries for every supplied
          packet definition, even if no matching packets are found.
        - Frame metadata excludes the tcp.payload and tcp.flags_tree
          properties.
        - This function performs packet matching and field extraction;
          testcase validation and expected-field comparison are handled
          by separate functions.
    """
    extracted_fields = {}
    metadata = {}
    
    for defin in packet_definitions:
        #  2nd file: Cleaned Wireshark Packets
        matches = []
        current_packet_name = defin["name"]
        metadata[current_packet_name] = []
        extracted_fields[current_packet_name] = []
        clean_packet_generator = fetch_clean_packets()
        regex = generate_regex_for_full_packet(defin)
        print("Current packet definition being analysed:",highlight, current_packet_name, reset)

        contains_lp = sum(field["boundary_type"] == "length_prefix" for field in defin["fields"])
        print(f"{current_packet_name} contains lp: {contains_lp}")
        #print("REGEX =",regex)
        #  Fetch payloads with yield.
        regex_copy = regex
        payload_number = 0
        for clean_packet in clean_packet_generator:
            unclean_payload = clean_packet["tcp.payload"]
            payload = clean_payload(unclean_payload)
            payload_number += 1
            print(f"{pink}{payload_number}) Payload = {payload}{reset}")
            if contains_lp:
                # for i in range(contains_lp):
                variable_fields_sizes = {}
                lp_fields = [
                    field for field in defin["fields"]
                    if field["boundary_type"] == "length_prefix"
                ]

                for lp_field in lp_fields:
                    regex = generate_regex_for_full_packet(defin, variable_fields_sizes)

                    if re.search(regex, payload):

                        print(regex)
                        lp_size_in_hex = lp_field["length_prefix_bytes"] * 2
                        print("Size of LP:",lp_size_in_hex)

                        index = re.search(regex, payload).end()
                        value = payload[index-lp_size_in_hex:index]
                        value_in_bytes = int(value, 16)

                        variable_fields_sizes[lp_field["field_name"]] = value_in_bytes

                        print("Value of lp = 0x", value_in_bytes, " = ", variable_fields_sizes, sep="")
                        #print("Regex before variable field:",regex)
                        #print("Regex after variable field:",regex)
                        print(yellow,variable_fields_sizes,reset)

                    else:
                        print("REG EX=",regex)
                        print("Partial Packet wasn't found")
                        break
                else:
                    regex = generate_regex_for_full_packet(defin, variable_fields_sizes)

                if len(variable_fields_sizes) != contains_lp:
                    continue

            #  For every payload, start searching for every field.
            match = re.search(regex,payload)
            if not match:
                print(f"{red}Packet wasn't found.{reset}")
                continue

            frame_metadata = {
                key: val for key, val in clean_packet.items()
                if key not in ("tcp.payload", "tcp.flags_tree")
            }

            metadata[defin["name"]].append(frame_metadata)
            print(f"{green}Packet found.\nDetected fields:{reset}")
            field_wise_extraction = extract_each_field(match, defin)
            extracted_fields.setdefault(defin["name"], []).append(field_wise_extraction)
            #extracted_fields[defin["name"]].append(field_wise_extraction)
            
            print(lavender, field_wise_extraction, reset)
            
            if stop_after_first_match:
                break
                #regex = regex_copy
        #print("Found in frame numbers:", matches)

    return extracted_fields, metadata
