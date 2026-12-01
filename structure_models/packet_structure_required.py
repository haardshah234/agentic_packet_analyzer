from pydantic import BaseModel, model_validator
from typing import Any, Literal

class myPacketField(BaseModel):
    """
    Represent an individual field within a network packet definition.

    Defines the field's identity, datatype, size, fixed value and
    boundary-detection mechanism as specified in the IRS.

    Supports fixed-size fields and variable-length fields whose
    boundaries are determined using length prefixes, delimiters
    or the remaining packet content.

    Attributes:
        field_name (str): Name of the packet field as specified
            in the IRS.

        data_type (Literal["str", "int", "float"]): Expected
            datatype of the field.

        size_in_bytes (int | None): Expected field size in bytes.
            Must be specified for fixed-boundary fields. May be
            None for fields whose size is determined dynamically.

        is_variable_length (bool): Indicates whether the field
            has a dynamically determined length. Must agree with
            the selected boundary_type. Defaults to False.

        is_packet_header (bool): Indicates whether the field
            belongs to the packet header. Defaults to False.

        fixed_value (str | int | float | None): Expected constant
            value of the field, if applicable. Can also identify
            fixed-value fields used as delimiters or boundaries.

        boundary_type (Literal["fixed", "length_prefix",
            "delimiter", "remaining"]): Mechanism used to determine
            the field's boundaries. Defaults to "fixed".

        length_prefix_bytes (int | None): Number of bytes occupied
            by the length prefix for length-prefixed fields.

        length_prefix_endian (Literal["big", "little"]): Byte order
            used to interpret the length prefix. Defaults to "little".

        length_include_prefix (bool | None): Indicates whether the
            length specified by the prefix includes the prefix's
            own byte count.

        delimiter (str | None): Delimiter used to identify the
            termination of a delimiter-bounded field.

    Validation:
        validate_boundary():
            Ensures that the selected boundary type has its required
            configuration.

        validate_variable_length_consistency():
            Ensures that is_variable_length agrees with boundary_type.

        validate_positive_sizes():
            Ensures explicitly specified field and length-prefix
            sizes are positive integers.
    """

    field_name: str
    data_type: Literal["str","int","float"]

    size_in_bytes: int | None
    is_variable_length: bool = False

    is_packet_header: bool = False
    fixed_value: str | int | float | None = None
    #  equation_for_variable_length: str | None = None

    #  Boundary detection for variable-length fields:
    boundary_type: Literal["fixed", "length_prefix", "delimiter", "remaining"] = "fixed"

    #  For length-prefixed fields:
    length_prefix_bytes: int | None = None
    length_prefix_endian: Literal["big", "little"] = "little"
    length_include_prefix: bool | None = None

    #  For delimiter terminated fields:
    delimiter: str | None = None


    #  validation to avoid inconsistent replies.
    @model_validator(mode="after")
    def validate_boundary(self):
        """
        Validate that the field's boundary-detection configuration
        contains the required properties.

        Enforces the following conditions:
            - Fixed-boundary fields must specify size_in_bytes.
            - Length-prefixed fields must specify length_prefix_bytes.
            - Length-prefixed fields use the configured byte order,
            which defaults to little-endian.
            - Delimiter-bounded fields must specify a delimiter.
            - Remaining-boundary fields require no additional
            configuration at this validation stage.

        Returns:
            myPacketField: The validated field instance.

        Raises:
            ValueError: If the selected boundary type is missing
                its required configuration.
        """


        
        if self.boundary_type == "fixed":
            if self.size_in_bytes is None:
                raise ValueError("Fixed fields requires size_in_bytes")

        elif self.boundary_type == "length_prefix":
            if self.length_prefix_bytes is None:
                raise ValueError("Length-prefixed fields require length_prefix_bytes")

            # if self.length_prefix_endian is None:
            #     raise ValueError("Length-prefixed fields require endianness")

        elif self.boundary_type == "delimiter":
            if self.delimiter is None:
                raise ValueError("Delimiter-terminated fields require a delimiter.")

        return self

    
    @model_validator(mode="after")
    def validate_variable_length_consistency(self):
        """
        Validate consistency between the field's is_variable_length
        flag and its boundary_type configuration.

        A field is considered variable-length when its boundaries
        are determined dynamically rather than by a predefined
        fixed byte size.

        Enforces the following conditions:
            - boundary_type="fixed" requires is_variable_length=False.
            - boundary_type="length_prefix" requires is_variable_length=True.
            - boundary_type="delimiter" requires is_variable_length=True.
            - boundary_type="remaining" requires is_variable_length=True.

        Returns:
            myPacketField: The validated field instance.

        Raises:
            ValueError: If is_variable_length contradicts the
                specified boundary_type.
        """

        has_variable_boundary = self.boundary_type != "fixed"

        if self.is_variable_length != has_variable_boundary:
            raise ValueError(
                f"Field '{self.field_name}' has inconsistent variable-length "
                f"configuration: boundary_type='{self.boundary_type}' requires "
                f"is_variable_length={has_variable_boundary}, but received "
                f"is_variable_length={self.is_variable_length}."
            )

        return self

    
    @model_validator(mode="after")
    def validate_positive_sizes(self):
        """
        Ensure that all explicitly specified field and length-prefix
        sizes are positive integers.

        Validates:
            - size_in_bytes, when specified.
            - length_prefix_bytes, when specified.

        Returns:
            myPacketField: The validated field instance.

        Raises:
            ValueError: If any specified size is zero or negative.
        """

        if self.size_in_bytes is not None and self.size_in_bytes <= 0:
            raise ValueError(
                f"Field '{self.field_name}' must have a positive size_in_bytes."
            )

        if (
            self.length_prefix_bytes is not None
            and self.length_prefix_bytes <= 0
        ):
            raise ValueError(
                f"Field '{self.field_name}' must have a positive "
                "length_prefix_bytes."
            )

        return self


    
class myPacket(BaseModel):
    """
    Represent a complete network packet definition extracted from
    the Interface Requirements Specification (IRS).

    Stores packet-level metadata and an ordered collection of
    packet fields. Enforces consistency between packet-level
    properties and the configurations of individual fields.

    Attributes:
        name (str): Name or identifier of the packet.

        from_subsystem (str | None): Source subsystem associated
            with the packet, if specified in the IRS.

        to_subsystem (str | None): Destination subsystem associated
            with the packet, if specified in the IRS.

        reference_section (str | None): IRS section containing
            the packet definition.

        total_size_in_bytes (int | None): Expected total packet
            size in bytes, if specified or determinable.

        contains_variable_lengthed_fields (bool): Indicates whether
            the packet contains any variable-length fields.

        fields (list[myPacketField]): Ordered collection of fields
            belonging to the packet. Each field is independently
            validated for boundary configuration, variable-length
            consistency and positive size constraints.

        assumptions (list[str]): Assumptions recorded during packet
            extraction when the IRS specification requires
            interpretation or clarification.

    Validation:
        validate_contains_variable_lengthed_fields():
            Ensures the packet-level variable-length flag agrees
            with the boundary configurations of its fields.

        validate_delimiter_field():
            Ensures delimiter-bounded fields are followed by a
            field whose fixed_value matches the specified delimiter.

        validate_fields_after_remaining():
            Ensures all fields following a remaining-boundary field
            have explicitly defined fixed values.
    """

    name: str
    from_subsystem: str | None
    to_subsystem: str | None
    reference_section: str | None
    total_size_in_bytes: int | None
    contains_variable_lengthed_fields: bool
    fields: list[myPacketField]
    assumptions: list[str]

    @model_validator(mode="after")
    def validate_contains_variable_lengthed_fields(self):
        """
        Verify that the packet-level variable-length flag agrees
        with the boundary configurations of its individual fields.

        A packet is considered to contain variable-length fields
        when at least one field has a boundary_type other than
        "fixed".

        Returns:
            myPacket: The validated packet instance.

        Raises:
            ValueError: If contains_variable_lengthed_fields
                contradicts the boundary configurations of its fields.
        """

        has_variable_field = any( field.boundary_type != "fixed" for field in self.fields )

        if self.contains_variable_lengthed_fields and not has_variable_field:
            raise ValueError(
                "contains_variable_lengthed_fields is True, "
                "but no variable-length fields were found."
            )

        if not self.contains_variable_lengthed_fields and has_variable_field:
            raise ValueError(
                "contains_variable_lengthed_fields is False, "
                "but variable-length fields were found."
            )

        return self

    @model_validator(mode="after")
    def validate_delimiter_field(self):
        """
        Validate delimiter-based field boundaries within the packet.

        For every field using boundary_type="delimiter", checks that:
            - A subsequent field exists in the packet.
            - The subsequent field's fixed_value matches the
              delimiter specified by the current field.

        Returns:
            myPacket: The validated packet instance.

        Raises:
            ValueError: If a delimiter-bounded field is the final
                field or if its delimiter does not match the
                subsequent field's fixed_value.
        """

        for i, field in enumerate(self.fields):

            if field.boundary_type == "delimiter":

                # Ensure a next field exists
                if i + 1 >= len(self.fields):
                    raise ValueError(
                        f"Field '{field.field_name}' uses delimiter boundary, "
                        "but no subsequent field exists."
                    )

                next_field = self.fields[i + 1]

                # Check if the next field's fixed_value matches the delimiter
                if next_field.fixed_value != field.delimiter:
                    raise ValueError(
                        f"Field '{field.field_name}' specifies delimiter "
                        f"'{field.delimiter}', but the next field "
                        f"'{next_field.field_name}' has fixed_value "
                        f"'{next_field.fixed_value}'."
                    )

        return self

    @model_validator(mode="after")
    def validate_fields_after_remaining(self):
        """
        Validate fields appearing after a field that consumes the
        remaining packet content.

        For every field using boundary_type="remaining", checks
        that all subsequent fields have explicitly specified
        fixed_value properties.

        This ensures that fields following a variable-length
        remaining-content field can be identified using known
        constant values.

        Returns:
            myPacket: The validated packet instance.

        Raises:
            ValueError: If any subsequent field does not have
                a defined fixed_value.
        """

        for i, field in enumerate(self.fields):

            if field.boundary_type == "remaining":

                for subsequent_field in self.fields[i + 1:]:

                    if subsequent_field.fixed_value is None:
                        raise ValueError(
                            f"Field '{subsequent_field.field_name}' comes after "
                            f"field '{field.field_name}' with boundary_type "
                            "'remaining', but does not have a fixed_value."
                        )

        return self

class PacketCollection(BaseModel):
    """
    Represent the complete collection of network packet definitions
    extracted from an IRS document.

    Acts as the top-level Pydantic structured output schema for the
    LLM-based packet extraction process.

    Attributes:
        packets (list[myPacket]): Collection of individually
            structured and validated network packet definitions.
    """
    packets: list[myPacket]
