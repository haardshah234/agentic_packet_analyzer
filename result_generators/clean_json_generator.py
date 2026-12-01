from tkinter import filedialog
from pathlib import Path
import tkinter as tk
import ijson
import json
import sys

project_root = Path(__file__).parent.parent
clean_packets_relative_path = "jsons/clean_packets.json"

def read_packets(file_path):
    """
    Lazily read packet objects from a Wireshark JSON file.

    Uses ijson to iterate over the top-level JSON array without
    loading the entire file into memory.

    Args:
        file_path (str | pathlib.Path): Path to the Wireshark JSON file.

    Yields:
        dict: Individual packet objects parsed from the JSON file.

    Side Effects:
        Opens and reads the specified JSON file.

    Notes:
        - Expects the JSON file to contain a top-level array.
        - Uses the "item" prefix to retrieve individual array elements.
        - The file remains open while the generator is being consumed.
    """
    with open(file_path, "rb") as file:
        for packet in ijson.items(file, "item"):
            yield packet

def generate_clean_packets():
    """
    Generate a cleaned packet JSON file from a Wireshark JSON capture.

    Opens a file-selection dialog for the user to select a Wireshark
    JSON capture file. Iterates through its packet objects, extracts
    selected frame, IP and TCP information, and stores the resulting
    cleaned packet dictionaries in the project's clean_packets.json file.

    Packets without a TCP payload are skipped.

    Args:
        None.

    Returns:
        None.

    Side Effects:
        - Opens a Tkinter file-selection dialog.
        - Prints an error message and terminates the program if no
          file is selected.
        - Reads the selected Wireshark JSON file.
        - Creates or overwrites jsons/clean_packets.json.
        - Prints a completion message after saving.

    Notes:
        - Uses read_packets() for lazy packet iteration.
        - Retains frame time, frame number, source and destination IP,
          TCP source and destination ports, TCP length, TCP flags
          metadata and TCP payload.
        - Packets without the tcp.payload key are excluded.
        - The output is a JSON array containing the cleaned packets.
    """
    root = tk.Tk()
    root.withdraw()
    filepath = filedialog.askopenfilename(title="Select the Wireshark JSON file.", filetypes=[("JSON Files", "*.json")])
    if not filepath:
        print("\x1b[38;2;255;0;0mUser didn't select a file. Please re-run the program.\x1b[0m")
        sys.exit(1)

    clean_packets = []

    for packet in read_packets(filepath):

        clean_packet = {}
        #
        layer = packet["_source"]["layers"]
        #
        frame = layer["frame"]
        ip = layer["ip"]
        tcp = layer["tcp"]
        #
        clean_packet["frame.time"] = frame["frame.time"]
        clean_packet["frame.number"] = frame["frame.number"]
        #
        clean_packet["ip.src"] = ip["ip.src"]
        clean_packet["ip.dst"] = ip["ip.dst"]
        #
        clean_packet["tcp.srcport"] = tcp["tcp.srcport"]
        clean_packet["tcp.dstport"] = tcp["tcp.dstport"]
        clean_packet["tcp.len"] = tcp["tcp.len"]
        clean_packet["tcp.flags_tree"] = tcp["tcp.flags_tree"]
        try:
            clean_packet["tcp.payload"] = tcp["tcp.payload"]
        except KeyError:
            continue
        clean_packets.append(clean_packet)

    with open(project_root/clean_packets_relative_path,"w", encoding="utf-8") as file:
        json.dump(clean_packets, file, indent=5)
    print("\x1b[38;2;0;256;0mSaved.\x1b[0m")