import json
from pathlib import Path

testcases_relative_filepath = "jsons/testcases.json"
project_root = Path(__file__).parent.parent

testcases_filepath = project_root / testcases_relative_filepath

def fetch_testcases() -> dict:

    """
    Load expected packet field values from the project's testcases JSON file.

    Opens the JSON file specified by testcases_filepath, parses its
    contents and returns the expected field values as a Python dictionary.

    Returns:
        dict: Mapping of packet names to dictionaries containing their
            expected field names and corresponding values.

    Raises:
        FileNotFoundError: If the testcases JSON file does not exist.

        json.JSONDecodeError: If the file contains invalid JSON.

    Side Effects:
        Reads the testcases JSON file from disk.

    Notes:
        The returned data is loaded as standard Python dictionaries.
        This function does not validate testcase values against packet
        definitions or perform datatype conversions.
    """

    with open(testcases_filepath, "r", encoding="utf-8") as file:
        expected_fields = json.load(file)

    return expected_fields