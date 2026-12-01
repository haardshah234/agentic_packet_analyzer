from logger.colors import *
import re

def extract_each_field(match, packet_definition):
    """
    Extract individual field values from a regex-matched packet and convert
    them into their corresponding Python datatypes.

    Iterates through the fields defined in the packet definition and
    retrieves each field's captured value from the supplied regex match.
    The captured hexadecimal values are converted according to the
    datatype specified in the corresponding field definition.

    Supported datatype conversions:
        - str: Converts hexadecimal data into bytes and decodes it
          into a string.
        - int: Converts the hexadecimal value into a Python integer.
        - float: Converts the hexadecimal representation into a
          Python floating-point value using float.fromhex().

    For unsupported datatypes, the function prints a warning and
    attempts to decode the captured value as a string.

    Args:
        match (re.Match): Successful regular expression match containing
            the captured packet field values in the same order as the
            fields defined in packet_definition.

        packet_definition (dict): Definition of the matched packet.
            Expected to contain the packet name and an ordered list
            of field specifications, including field_name and data_type.

    Returns:
        dict: Dictionary mapping each field name to its extracted and
            datatype-converted value.

    Side Effects:
        - Prints the packet name.
        - Prints each extracted field name and its converted value.
        - Prints a warning when an unsupported datatype is encountered.

    Notes:
        - Regex capture group numbering is expected to correspond exactly
          to the order of fields in packet_definition["fields"].
        - Captured values are expected to be hexadecimal strings.
        - String extraction assumes the hexadecimal data represents
          valid encoded text.
        - The function does not validate the extracted values against
          expected testcase values.
    """

    #match = re.match(regex,payload)
    #print(f"{cyan}Extraction:\nFields = {packet_definition["fields"]}\nPayload = {payload}\nRegex={regex}{reset}")
    field_wise_extraction = {}
    for field_number,field in enumerate(packet_definition["fields"], start=1):
        extracted_field = match.group(field_number)
        field_data_type = field["data_type"]
        if field_data_type == "str":
            extracted_field_value = bytes.fromhex(extracted_field).decode()
        elif field_data_type == "float":
            extracted_field_value = float.fromhex(extracted_field)
        elif field_data_type == "int":
            extracted_field_value = int(extracted_field,16)
        else:
            print(f"{red}Unknown datatype found, assuming str...{reset}")
            extracted_field_value = bytes.fromhex(extracted_field).decode()
        field_wise_extraction[field["field_name"]] = extracted_field_value
        #print(coral,field_number, extracted_field, extracted_field_value, field["field_name"], field_data_type ,reset, sep=" = ")
    
    print(lime,packet_definition["name"],reset,sep="",end="\n\n")
    for name,value in field_wise_extraction.items():
        print(f"{lime}{name} = {value}{reset}")
    return field_wise_extraction