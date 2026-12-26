"""Validate a local XML document and report schema or document diagnostics."""

import argparse
import sys
from pathlib import Path

from lxml import etree

from .xml import parse_xml


def validate_xml(xsd_path: Path, xml_path: Path) -> None:
    """Check xml_path against the explicitly supplied xsd_path.

    Pass local file paths, schema first. Return None on success. Schema
    location hints in the instance do not select the schema.

    Raises:
        FileNotFoundError: A supplied path does not identify a file.
        OSError: A file could not be read.
        ValueError: A directly parsed document declares a DOCTYPE.
        etree.XMLSyntaxError: A directly parsed file is malformed.
        etree.XMLSchemaParseError: The schema cannot be compiled.
        etree.DocumentInvalid: The instance violates the schema.
        etree.LxmlError: Another XML processing error occurred.
    """
    schema_document = parse_xml(xsd_path)
    schema = etree.XMLSchema(schema_document)
    xml_document = parse_xml(xml_path)
    schema.assertValid(xml_document)


def format_error_log(error_log: etree._ListErrorLog) -> str:
    """Return error_log entries as newline-separated file, line, column and message text."""
    return "\n".join(
        f"{entry.filename or '<unknown>'}:{entry.line}:{entry.column}: {entry.message}"
        for entry in error_log
    )


def create_argument_parser() -> argparse.ArgumentParser:
    """Return a parser for the xsd_path and xml_path positional arguments."""
    parser = argparse.ArgumentParser(description="Validate an XML document against an XML Schema.")
    parser.add_argument("xsd_path", type=Path, help="XSD schema file")
    parser.add_argument("xml_path", type=Path, help="XML document to validate")
    return parser


def main(arguments: list[str] | None = None) -> int:
    """Run the command with arguments or the process arguments when None.

    Return 0 on success or 1 after reporting a processing error to stderr.
    Argument parsing raises SystemExit for help or invalid usage.
    """
    parsed_arguments = create_argument_parser().parse_args(arguments)
    try:
        validate_xml(parsed_arguments.xsd_path, parsed_arguments.xml_path)
    except etree.DocumentInvalid as error:
        details = format_error_log(error.error_log)
        print(f"XML validation failed:\n{details or error}", file=sys.stderr)
        return 1
    except etree.XMLSchemaParseError as error:
        details = format_error_log(error.error_log)
        print(f"XML Schema is invalid:\n{details or error}", file=sys.stderr)
        return 1
    except etree.XMLSyntaxError as error:
        details = format_error_log(error.error_log)
        print(f"XML syntax error:\n{details or error}", file=sys.stderr)
        return 1
    except etree.LxmlError as error:
        print(f"XML processing failed: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("✅ XML is valid against schema.")
    return 0
