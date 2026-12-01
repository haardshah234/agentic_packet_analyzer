from logger.colors import *

def validate_testcases_datatypes(testcases,packet_definitions):
    """
    Validate submitted testcase field values against the datatypes
    specified in their corresponding IRS packet definitions.

    Iterates through each packet definition, retrieves its corresponding
    testcase and checks whether the value supplied for each defined field
    matches the expected datatype.

    Supported datatypes:
        - "str": Python str
        - "int": Python int
        - "float": Python float

    Args:
        testcases (dict): Mapping of packet names to dictionaries
            containing expected field names and their submitted values.

        packet_definitions (list[dict]): List of packet definitions.
            Each definition contains a packet name and field specifications
            with field_name and data_type properties.

    Returns:
        None: Prints the validation outcome instead of returning a
            validation status.

    Side Effects:
        - Prints a success message when all checked testcase values
          pass datatype validation.
        - Prints an error message when an AssertionError occurs.

    Raises:
        KeyError: If a required packet name, field name or definition
            property is missing.
        UnboundLocalError: If an unsupported datatype is encountered
            and the uninitialized data_type variable is accessed.

    Notes:
        - Uses isinstance() to check testcase value datatypes.
        - Catches AssertionError internally and prints the error.
        - Validation failures are not propagated to the calling function.
        - Python booleans may pass integer validation because bool is
          a subclass of int.
    """
    try:
        for defin in packet_definitions:
            packet_name = defin["name"]
            current_testcase = testcases[packet_name]
            for field in defin["fields"]:
                field_name = field["field_name"]
                data_type_str = field["data_type"]
                if data_type_str == "str":
                    data_type = str
                elif data_type_str == "int":
                    data_type = int
                elif data_type_str == "float":
                    data_type = float
                testcase_value = current_testcase[field_name]
                testcase_type = type(testcase_value)
                if testcase_type == str:
                    testcase_type_str = "str"
                elif testcase_type == int:
                    testcase_type_str = "int"
                elif testcase_type == float:
                    testcase_type_str == "float"
                assert isinstance(testcase_value,data_type) == True, f"Packet: {packet_name} | Field: {field_name} | Value: {testcase_value}. Expected: {data_type_str}, got: {testcase_type_str}"
        print(f"{green}All testcases are of valid datatype!{reset}")
                
    except AssertionError as e:
        print(f"\n{red}You have provided the following testcase with the wrong datatype:{reset}")
        print(f"{red}{e}{reset}")