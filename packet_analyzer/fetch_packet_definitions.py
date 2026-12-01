import json

from pathlib import Path
from result_generators.save_packet_definitions_to_jsons import packet_definitions_relative_path

project_root = Path(__file__).parent.parent
packet_definitions_path = project_root / packet_definitions_relative_path

def fetch_packet_definitions():
    """
    Load packet definitions from the project's packet definitions JSON file.

    Opens the JSON file located at packet_definitions_path, reads its
    contents, and retrieves the data stored under the top-level
    "packets" key.

    Returns:
        list[dict]: A list of packet definitions represented as Python
            dictionaries. Each dictionary contains the properties of
            an individual packet, including its name, field definitions,
            boundary configurations and other associated attributes.

    Raises:
        FileNotFoundError: If the packet definitions JSON file does not
            exist at the specified path.

        json.JSONDecodeError: If the file contains invalid JSON.

        KeyError: If the parsed JSON object does not contain the
            "packets" key.

    Side Effects:
        Reads the packet definitions JSON file from disk.

    Notes:
        The JSON data is returned as standard Python dictionaries.
        This function does not validate the loaded definitions against
        the Pydantic packet structure models.
    """
    with open(packet_definitions_path) as f:
        definitions = json.load(f)["packets"]
    return definitions