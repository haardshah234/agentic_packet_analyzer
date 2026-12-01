def compare_extracted_and_expected_fields(
    extracted_fields,
    expected_fields
):
    """
    Compare extracted packet field values against their corresponding
    expected testcase values and determine whether each extraction passes.

    Iterates through the extracted packet data and retrieves the expected
    field values for each packet name. Each extraction is evaluated against
    all expected fields belonging to that packet.

    An extraction is considered successful only when:
        - Expected field values are available for the packet.
        - Every expected field name exists in the extraction.
        - Every extracted field value matches its corresponding expected
          value exactly.

    Args:
        extracted_fields (dict): Mapping of packet names to lists of
            extracted field dictionaries. Each dictionary represents
            the field values extracted from one matched packet.

        expected_fields (dict): Mapping of packet names to dictionaries
            containing the expected field names and their corresponding
            values, typically obtained from the submitted testcases.

    Returns:
        dict: Mapping of packet names to lists of boolean values.
            Each boolean represents whether the corresponding extraction
            passed (True) or failed (False) the comparison.

    Notes:
        - Comparisons use exact equality (==).
        - Missing expected packet definitions result in failed comparisons.
        - A packet with no expected field values is considered a failure.
        - Only expected fields are checked; additional fields in an
          extraction do not cause the comparison to fail.
        - Results preserve the order of extractions for each packet.
    """
    results = {}

    for packet_name, extractions in extracted_fields.items():

        expected = expected_fields.get(packet_name, {})
        results[packet_name] = []

        for extraction in extractions:

            passed = (
                bool(expected)
                and all(
                    field_name in extraction
                    and extraction[field_name] == expected_value
                    for field_name, expected_value in expected.items()
                )
            )

            results[packet_name].append(passed)

    return results