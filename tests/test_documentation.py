"""Run documentation contracts offline with the same schemas used by the CLI."""

import argparse
import inspect
import json
import re
import subprocess
import sys
import tomllib
from annotationlib import Format
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

import pytest
from lxml import etree
from markdown_it import MarkdownIt

import itop_schema
from itop_schema import combine, validation

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PAGES = [ROOT / "README.md", ROOT / "dist/README.md", *sorted(DOCS.rglob("*.md"))]
PARSER = MarkdownIt("commonmark").enable("table")
TOKENS = {page: PARSER.parse(page.read_text(encoding="utf-8")) for page in PAGES}
XSD = "{http://www.w3.org/2001/XMLSchema}"
XSI = "{http://www.w3.org/2001/XMLSchema-instance}"
SHARED = {"attributes.md", "datamodel.md", "interface.md", "lifecycle.md"}
PUBLISHED = "https://rudnerbjoern.github.io/iTop-schema/"


def examples(page: Path, language: str) -> list[str]:
    return [
        token.content
        for token in TOKENS[page]
        if token.type == "fence" and token.info.split(maxsplit=1)[:1] == [language]
    ]


@pytest.mark.parametrize("page", PAGES, ids=lambda path: path.name)
def test_internal_links(page: Path) -> None:
    for token in TOKENS[page]:
        for child in token.children or []:
            if child.type not in {"link_open", "image"}:
                continue
            url = urlsplit(str(child.attrs["href" if child.type == "link_open" else "src"]))
            if url.scheme or url.netloc:
                continue
            target = (page.parent / unquote(url.path)).resolve() if url.path else page
            assert target.is_relative_to(ROOT) and target.exists(), (page, url)
            if url.fragment and target.suffix == ".md":
                tokens = TOKENS.get(target) or PARSER.parse(target.read_text(encoding="utf-8"))
                anchors = {
                    re.sub(r"[^\w -]", "", tokens[i + 1].content.lower()).replace(" ", "-")
                    for i, t in enumerate(tokens)
                    if t.type == "heading_open"
                }
                assert unquote(url.fragment) in anchors, (page, url)


@pytest.mark.parametrize("page", sorted(DOCS.rglob("*.md")), ids=lambda path: path.name)
def test_copied_examples_match_fixtures(page: Path) -> None:
    source = page.read_text(encoding="utf-8")
    copies = re.findall(r"\[Test case\]\((.+?)\)\n\n```xml\n(.*?)\n```", source, re.S)
    assert len(copies) == source.count("[Test case]")
    for link, body in copies:
        fixture = (page.parent / link).resolve()
        assert fixture.is_relative_to(ROOT / "tests/use_cases")
        assert body == fixture.read_text(encoding="utf-8").rstrip()


def schema(path: Path) -> etree.XMLSchema:
    return etree.XMLSchema(etree.parse(str(path), etree.XMLParser(no_network=True)))


def test_field_reference_matches_schema(supported_version: str) -> None:
    """Verify every documented type and property, including inherited properties."""
    reference = (DOCS / "attributes.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| `(Attribute\w+)` \| (.+) \|$", reference, re.M)
    root = etree.parse(str(ROOT / supported_version / "itop_design.xsd")).getroot()
    types = {
        node.attrib["name"]: node
        for node in root.findall(f"{XSD}complexType[@name]")
        if node.attrib["name"].startswith("Attribute")
    }
    assert {name for name, _ in rows} == set(types) - {"AttributeDefinition"}
    for name, properties in rows:
        allowed: set[str] = set()
        seen: set[str] = set()
        current = name
        while current != "AttributeDefinition":
            assert current not in seen, f"Cyclic XSD inheritance at {current}"
            seen.add(current)
            extension = types[current].find(f"{XSD}complexContent/{XSD}extension")
            assert extension is not None, current
            allowed.update(child.attrib["name"] for child in extension.findall(f"*/{XSD}element"))
            current = extension.attrib["base"]
        listed = set(re.findall(r"`(\w+)`", properties))
        assert listed and listed <= allowed, (name, listed - allowed)


def test_editor_associations_and_diagnostics() -> None:
    page = DOCS / "editor.md"
    (settings,) = examples(page, "json")
    associations = json.loads(settings)["xml.fileAssociations"]
    for filename, xml_page, path, old, new in (
        ("datamodel.inventory.xml", page, "dist/3.3/itop_design.xsd", ">all<", ">details<"),
        ("extension.xml", DOCS / "extension.md", "extension.xsd", 'type="array"', 'type="hash"'),
    ):
        matches = [a["systemId"] for a in associations if fnmatchcase(filename, a["pattern"])]
        assert matches == ["${workspaceFolder}/schemas/" + Path(path).name]
        body = examples(xml_page, "xml")[0]
        validator = schema(ROOT / path)
        validator.assertValid(etree.fromstring(body.encode()))
        with pytest.raises(etree.DocumentInvalid):
            validator.assertValid(etree.fromstring(body.replace(old, new).encode()))


def test_published_schema_links(supported_version: str) -> None:
    quickstart = (DOCS / "quickstart.md").read_text(encoding="utf-8")
    for path in (
        f"{supported_version}/itop_design.xsd",
        f"dist/{supported_version}/itop_design.xsd",
        "extension.xsd",
    ):
        assert f"]({PUBLISHED}{path})" in quickstart
        assert (ROOT / path).is_file()


def test_readme_usage_and_migration_guides() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for heading in (
        "Reference a schema from a data model",
        "Validate from the command line",
        "Validate offline",
        "Extend the schema for custom definitions",
        "Migrating custom simple types",
        "Migrating theme imports",
    ):
        assert f"# {heading}\n" in readme
    assert "AttributeMyOwnDefinition" in readme
    assert "<?xml-model " in readme
    assert (
        'xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/itop_design.xsd"'
        in readme
    )


def readme_example(body: str) -> str:
    """Supply the surrounding XML for standalone attributes and opening tags."""
    base = PUBLISHED
    if body.startswith("xsi:noNamespaceSchemaLocation="):
        if body.strip() == f'xsi:noNamespaceSchemaLocation="{base}itop_design.xsd"':
            version = json.loads((ROOT / "schemas.json").read_text(encoding="utf-8"))["latest"]
        else:
            assert body.strip() == f'xsi:noNamespaceSchemaLocation="{base}3.2/itop_design.xsd"'
            version = "3.2"
        return f'<itop_design xmlns:xsi="{XSI[1:-1]}" version="{version}" {body.strip()}/>'
    if "<itop_design " in body and not body.rstrip().endswith(("/>", "</itop_design>")):
        return body + "</itop_design>"
    return body


@pytest.mark.parametrize(
    ("page", "body"),
    [
        pytest.param(page, body, id=f"{page.name}-{i}")
        for page in PAGES
        for i, body in enumerate(examples(page, "xml"), start=1)
    ],
)
def test_xml_example(page: Path, body: str, tmp_path: Path) -> None:
    if page == ROOT / "README.md":
        body = readme_example(body)
    # Resolve the example's relative include beside the standalone 3.2 download.
    wrapper_url = (ROOT / "dist/3.2/inventory.xsd").as_uri()
    root = etree.fromstring(body.encode(), base_url=wrapper_url)
    if root.tag == XSD + "schema":
        if page == ROOT / "README.md":
            # Check the published include URL, then compile against its local source.
            include = root.find(XSD + "include")
            assert include is not None
            assert include.get("schemaLocation") == (
                "https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd"
            )
            include.set("schemaLocation", (ROOT / "3.2/itop_design.xsd").as_uri())
        etree.XMLSchema(root)
        return
    if root.tag == "extension":
        schema(ROOT / "extension.xsd").assertValid(root)
        return
    assert root.tag == "itop_design"
    version = root.attrib["version"]
    assert version in ("3.2", "3.3")
    hint = root.get(XSI + "noNamespaceSchemaLocation", "")
    if hint == "https://rudnerbjoern.github.io/iTop-schema/itop_design.xsd":
        schema(ROOT / "itop_design.xsd").assertValid(root)
    elif hint.startswith("https:"):
        assert hint == f"https://rudnerbjoern.github.io/iTop-schema/{version}/itop_design.xsd"
    if page.name == "versions.md":
        check_custom_field(root, tmp_path)
        return

    versions = [version]
    if page.name == "property-types.md":
        assert version == "3.3"
        versions.append("3.2")
    if page.name in SHARED or page.name == "known-issues.md":
        versions = ["3.2", "3.3"]
    for target in versions:
        root.set("version", target)
        for directory in (ROOT, ROOT / "dist"):
            validator = schema(directory / target / "itop_design.xsd")
            if page.name == "known-issues.md":
                with pytest.raises(etree.DocumentInvalid, match="QName"):
                    validator.assertValid(root)
            elif page.name == "property-types.md" and target == "3.2":
                with pytest.raises(etree.DocumentInvalid, match="property_types"):
                    validator.assertValid(root)
            else:
                validator.assertValid(root)


def check_custom_field(model: etree._Element, directory: Path) -> None:
    """Recreate each documented offline layout using the actual wrapper and XML."""
    assert model.attrib["version"] == "3.2"
    hint = model.attrib[XSI + "noNamespaceSchemaLocation"]
    if hint == "itop_design.xsd":
        page = ROOT / "README.md"
        base_name = "itop-base-3.2.xsd"
        value_name = "own_value"
    else:
        assert hint == "inventory.xsd"
        page = DOCS / "versions.md"
        base_name = "itop_design.xsd"
        value_name = "capacity"
    (wrapper,) = [body for body in examples(page, "xml") if "<xs:schema " in body]
    wrapper = wrapper.replace(PUBLISHED + "3.2/itop_design.xsd", base_name)
    (directory / hint).write_text(wrapper, encoding="utf-8")
    base = directory / base_name
    for version in ("3.2", "3.3"):
        model.set("version", version)
        base.write_bytes((ROOT / "dist" / version / "itop_design.xsd").read_bytes())
        custom = schema(directory / hint)
        custom.assertValid(model)
        assert not schema(base).validate(model)
        value = model.find(f".//field/{value_name}")
        assert value is not None
        original = value.text
        value.text = "-1"
        with pytest.raises(etree.DocumentInvalid, match="nonNegativeInteger"):
            custom.assertValid(model)
        value.text = original
        if value_name == "own_value":
            field = model.find(".//field")
            assert field is not None
            required = ["sql", "default_value", "is_null_allowed"]
            assert [child.tag for child in field] == [*required, "own_value", "other_value"]
            minimal = etree.fromstring(etree.tostring(model))
            minimal_field = minimal.find(".//field")
            assert minimal_field is not None
            del minimal_field[3:]
            custom.assertValid(minimal)
            for index in range(len(required)):
                child = minimal_field[index]
                minimal_field.remove(child)
                assert not custom.validate(minimal)
                minimal_field.insert(index, child)


def test_python_reference_and_example() -> None:
    page = DOCS / "tools.md"
    reference = page.read_text(encoding="utf-8")
    signatures = set(re.findall(r"^### `(\w+\(.*?\) -> .+?)`$", reference, re.M))
    actual: set[str] = set()
    for name in itop_schema.__all__:
        function = getattr(itop_schema, name)
        signature = inspect.signature(function, annotation_format=Format.STRING)
        actual.add(name + signature.format(quote_annotation_strings=False))
        doc = inspect.getdoc(function) or ""
        assert all(parameter in doc for parameter in signature.parameters)
        assert "Raises:" in doc
    assert signatures == actual

    (example,) = examples(page, "python")
    result = subprocess.run(
        [sys.executable, "-c", example], cwd=ROOT, capture_output=True, check=True, timeout=30
    )
    assert b"sometimes" in result.stdout


@pytest.mark.parametrize(
    ("name", "parser"),
    [
        (combine.__name__, combine.create_argument_parser()),
        (validation.__name__, validation.create_argument_parser()),
    ],
)
def test_documented_cli(name: str, parser: argparse.ArgumentParser) -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    commands = project["project"]["scripts"]
    (command,) = [key for key, value in commands.items() if value == f"{name}:main"]
    parser.prog = command
    usage = " ".join(parser.format_usage().split()).removeprefix("usage: ").replace(" [-h]", "")
    assert f"`{usage}`" in (DOCS / "tools.md").read_text(encoding="utf-8")


def test_context7_index_policy() -> None:
    config = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
    assert config["$schema"] == "https://context7.com/schema/context7.json"
    assert config["folders"] == ["docs"]
    assert (
        {"dist", "tests"}
        <= set(config["excludeFolders"])
        <= {
            "dist",
            "tests",
            "src",
            "scripts",
            ".github",
            ".agents",
        }
    )
    assert set(config) <= {
        "$schema",
        "projectTitle",
        "description",
        "folders",
        "excludeFolders",
        "excludeFiles",
        "rules",
        "url",
        "public_key",
    }
    assert ("url" in config) == ("public_key" in config)
    for key, lower, upper in (("projectTitle", 1, 100), ("description", 10, 500)):
        assert isinstance(config[key], str) and lower <= len(config[key].strip()) <= upper
    if "url" in config:
        assert config["url"] == "https://context7.com/rudnerbjoern/itop-schema"
        assert (
            isinstance(config["public_key"], str) and 1 <= len(config["public_key"].strip()) <= 100
        )
    for key, limit in (("rules", 50), ("excludeFolders", 50), ("excludeFiles", 100)):
        values: list[Any] = config[key]
        assert type(values) is list and 0 < len(values) <= limit
        assert all(isinstance(item, str) and 1 <= len(item.strip()) <= 255 for item in values)
        assert len(values) == len(set(values))
    assert all("/" not in name and "\\" not in name for name in config["excludeFiles"])
    assert {p.name for p in PAGES}.intersection(config["excludeFiles"]) == {
        "tools.md",
        "testing.md",
        "releases.md",
    }


def test_extension_guides_do_not_require_repository_tools() -> None:
    config = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
    commands = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "scripts"
    ]
    for page in [ROOT / "README.md", *DOCS.rglob("*.md")]:
        if page.name in config["excludeFiles"]:
            continue
        text = page.read_text(encoding="utf-8")
        for internal in (*commands, "pip install", "itop_schema", "itop-schema-tools"):
            assert internal not in text, (page, internal)


def test_documented_versions(schema_config: dict[str, object], supported_version: str) -> None:
    latest = schema_config["latest"]
    versions = (DOCS / "versions.md").read_text(encoding="utf-8")
    assert f"current latest version is **{latest}**" in versions
    assert f"../{supported_version}/itop_design.xsd" in versions
    assert f"../dist/{supported_version}/itop_design.xsd" in versions
    assert f"Currently points to {latest}" in (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("path", [ROOT / "extension.xsd", *sorted(ROOT.glob("3.*/*.xsd"))])
def test_global_declarations_have_documentation(path: Path) -> None:
    for declaration in etree.parse(str(path)).getroot().findall("*[@name]"):
        doc = declaration.findtext(f"{XSD}annotation/{XSD}documentation")
        assert doc and doc.strip(), (path, declaration.get("name"))
