from logger.time_logger import time_log

#@time_log
def fetch_payloads(clean_packet_generator):
    """
    Retrieve TCP payloads from an iterable of cleaned Wireshark packets.

    Iterates through the supplied packet generator, extracts the
    tcp.payload value from each packet dictionary and yields the
    payload individually.

    Args:
        clean_packet_generator (Iterable[dict]): Iterable of cleaned
            Wireshark packet dictionaries. Each packet is expected
            to contain a tcp.payload key.

    Yields:
        str: TCP payload represented as a hexadecimal string,
            retaining its original formatting.

    Side Effects:
        Prints a header indicating that payload retrieval has started.

    Notes:
        This function uses lazy iteration and does not collect all
        payloads into memory.
    """
    print("Payloads:")
    for clean_packet in clean_packet_generator:
        payload:str = clean_packet["tcp.payload"]
        
        yield payload

def clean_payload(payload:str) -> str:
    """
    Normalize a TCP payload represented as a colon-separated
    hexadecimal string.

    Removes repeated leading "00:" sequences and trailing ":00"
    sequences, then removes all remaining colons from the payload.

    Args:
        payload (str): TCP payload represented as a colon-separated
            hexadecimal string.

    Returns:
        str: Normalized hexadecimal payload without colon separators
            or the specified leading and trailing zero-byte sequences.

    Notes:
        - Leading "00:" sequences are removed repeatedly.
        - Trailing ":00" sequences are removed repeatedly.
        - All remaining colon separators are removed.
        - The function does not convert the hexadecimal string into
          bytes or validate its hexadecimal content.
    """
    while payload.startswith("00:"):
        payload = payload[3:]
    while payload.endswith(":00"):
        payload = payload[:-3]
    payload = payload.replace(":","")
    return payload