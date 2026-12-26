"""Share parser settings and document checks between the XML tools."""

from pathlib import Path

from lxml import etree


def create_xml_parser(*, remove_blank_text: bool = False) -> etree.XMLParser:
    """Return a parser with DTD loading, entity substitution and networking disabled.

    Set remove_blank_text to discard blank text nodes where appropriate.
    """
    return etree.XMLParser(
        load_dtd=False,
        no_network=True,
        remove_blank_text=remove_blank_text,
        resolve_entities=False,
    )


def parse_xml(path: Path, *, remove_blank_text: bool = False) -> etree._ElementTree:
    """Return the tree read from path with the requested remove_blank_text setting.

    Raise FileNotFoundError for a missing file, OSError for read failures,
    etree.XMLSyntaxError for malformed XML or ValueError for a DOCTYPE.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Required file does not exist: {path}")

    document = etree.parse(
        str(path),
        create_xml_parser(remove_blank_text=remove_blank_text),
    )
    if document.docinfo.doctype:
        raise ValueError(f"DOCTYPE declarations are not allowed: {path}")
    return document
