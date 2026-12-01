def generate_regex_for_full_packet(packet_definition, variable_fields_sizes_in_bytes=None) -> str:
    """
    Generate a regular expression representing the complete structure
    of a packet based on its IRS packet definition.

    Iterates through the packet's field definitions and constructs a
    hexadecimal regular expression according to each field's boundary
    type and size.

    Supported boundary types:

        - fixed:
            Generates a capturing group matching the specified number
            of bytes. If a fixed_value is provided, its hexadecimal
            representation is used instead.

        - length_prefix:
            Generates a capturing group matching the resolved
            variable-field size when its size is available in
            variable_fields_sizes_in_bytes.

            If the variable-field size has not yet been resolved,
            returns the partial regex constructed up to that field.

        - delimiter:
            Generates a capturing group matching one or more
            hexadecimal characters.

        - remaining:
            Generates a capturing group matching one or more
            hexadecimal characters representing the remaining data.

    Args:
        packet_definition (dict): Packet definition containing the
            packet name, variable-length indicator and ordered field
            specifications. Each field may contain boundary_type,
            size_in_bytes, fixed_value, field_name and other
            boundary-specific properties.

        variable_fields_sizes_in_bytes (dict, optional): Mapping of
            length-prefixed field names to their resolved sizes in bytes.
            Used to generate regex patterns for variable-length fields.
            Defaults to None.

    Returns:
        str: Generated regular expression representing the packet
            structure. Returns a partial regular expression when an
            unresolved length-prefixed field is encountered.

    Side Effects:
        Prints generated regex patterns and additional information
        about resolved variable-field sizes during construction.

    Notes:
        - The packet definition's contains_variable_lengthed_fields
          property determines which regex-generation branch is used.
        - Fixed values are converted into hexadecimal using UTF-8
          string encoding.
        - Variable-field sizes are interpreted in bytes and converted
          into hexadecimal character counts.
        - The length_include_prefix property determines whether the
          length-prefix size is subtracted from the resolved field size.
        - Each generated field pattern is enclosed in a capturing group.
          The capturing-group order must correspond to the field order
          expected by extract_each_field().
        - The delimiter value is currently not explicitly incorporated
          into the generated regex.
        - The function does not perform packet matching; it only
          constructs the regular expression.
    """
    #print(packet_definition)
    regex = ""
    if not packet_definition["contains_variable_lengthed_fields"]:
        for field in packet_definition["fields"]:
            if field["boundary_type"] == "fixed":
                size = field["size_in_bytes"]
                size_in_hex = size*2
                fixed_value:str = field["fixed_value"]
                if field["fixed_value"]:
                    regex += f"({fixed_value.encode().hex()})"
                else:
                    regex += f"([0-9A-Fa-f]{{{size_in_hex}}})"
        print(regex)
        return regex
    else:
        for field in packet_definition["fields"]:
        #  Case 1: Length Prefixed
            if field["boundary_type"] == "fixed":
                size = field["size_in_bytes"]
                size_in_hex = size*2
                fixed_value:str = field["fixed_value"]
                if field["fixed_value"]:
                    regex += f"({fixed_value.encode().hex()})"
                else:
                    regex += f"([0-9A-Fa-f]{{{size_in_hex}}})"
            if field["boundary_type"] == "length_prefix":
                if variable_fields_sizes_in_bytes and field["field_name"] in variable_fields_sizes_in_bytes:
                    variable_field_size_in_bytes = variable_fields_sizes_in_bytes[field["field_name"]]
                    prefix_size_in_bytes = field["length_prefix_bytes"]
                    include_prefix = field["length_include_prefix"]
                    if include_prefix:
                        print("Subtracting the size of prefix length...")
                        variable_field_size_in_bytes = variable_field_size_in_bytes - prefix_size_in_bytes
                    variable_field_size_in_hex = variable_field_size_in_bytes * 2
                    regex += f"([0-9A-Fa-f]{{{variable_field_size_in_hex}}})"
                    print(f"\x1b[48;2;255;64;64mprefix size = {prefix_size_in_bytes}bytes\nincl prfx: {include_prefix}\nvariable_field_size_in_bytes={variable_field_size_in_bytes}\x1b[0m")
                else:
                    print("Regex rn =",regex)
                    return regex
            #  Case 2: Delimiter
            if field["boundary_type"] == "delimiter":
                delimiter = field["delimiter"]
                regex += r"([0-9A-Fa-f]+)"
            
            #  Case 3: Remaining
            if field["boundary_type"] == "remaining":
                regex += r"([0-9A-Fa-f]+)"
        print("This Regex", regex)
        return regex
