from structure_models.packet_structure_required import PacketCollection
from pathlib import Path

project_root = Path(__file__).parent.parent
packet_definitions_relative_path = "jsons/packet_definitions.json"

def save_packets_as_json(response_packets_list: PacketCollection):
    """
    Serialize and save extracted IRS packet definitions as a JSON file.

    Accepts a PacketCollection containing structured network packet
    definitions extracted from the IRS. Serializes the collection
    using Pydantic's model_dump_json() method and writes the resulting
    JSON representation to packet_definitions.json.

    The generated file preserves the structured packet information,
    including packet metadata, field specifications, boundary
    configurations and extraction assumptions.

    Args:
        response_packets_list (PacketCollection): Pydantic model
            containing the collection of extracted and validated
            network packet definitions.

    Returns:
        None: Writes the serialized packet definitions to disk
            without explicitly returning a value.

    Side Effects:
        Creates or overwrites jsons/packet_definitions.json
        in the project root directory.

        Prints a success message to the console after writing
        the JSON file successfully.

    Note:
        Uses Pydantic's model_dump_json() with indentation of
        four spaces to produce a human-readable JSON document.
        This function performs serialization and persistence;
        it does not perform additional packet extraction or
        validation.
    """
    with open(project_root/packet_definitions_relative_path, "w", encoding="utf-8") as file:
        file.write(response_packets_list.model_dump_json(indent=4))
        print(f"\x1b[38;2;0;255;64mWritten to packet_definitions.json in 'jsons' folder of project root.\x1b[0m\n\n")