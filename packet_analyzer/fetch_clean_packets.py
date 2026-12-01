import ijson
from pathlib import Path
from logger.time_logger import time_log
from result_generators.clean_json_generator import clean_packets_relative_path

project_root = Path(__file__).parent.parent
clean_packets_path = project_root / clean_packets_relative_path

@time_log
def fetch_clean_packets():
    """
    Retrieve cleaned Wireshark packets from the project's cleaned packet
    JSON file using lazy iteration.

    Opens the JSON file in binary read mode and uses ijson to incrementally
    parse its top-level JSON array. Each packet object is yielded individually
    as it is read, avoiding the need to load the entire capture into memory.

    Yields:
        dict: A cleaned Wireshark packet represented as a Python dictionary.
            Each dictionary contains the available packet attributes,
            including tcp.payload when present.

    Side Effects:
        - Opens the cleaned packet JSON file for reading.
        - Reads and parses the JSON file incrementally.
        - Keeps the file open while the generator is being consumed.

    Raises:
        FileNotFoundError: If the cleaned packet JSON file does not exist.
        ijson.JSONError: If the JSON file contains invalid JSON.

    Notes:
        - The JSON file is expected to contain a top-level array of packet
          objects.
        - Parsing uses the "item" prefix to retrieve individual elements
          from the top-level array.
        - Packets are yielded one at a time, making this function suitable
          for processing large Wireshark captures.
        - The generator must be iterated over to trigger file reading.
    """
    with open(clean_packets_path, "rb") as f:
        for item in ijson.items(f, "item"):
            yield item