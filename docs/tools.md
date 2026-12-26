# Internal Python API and CLI for schema maintainers

These repository tools build the standalone XSDs and verify schema changes
against valid and invalid XML fixtures. They are only for schema development
and CI. To use the published XSDs in an iTop extension, follow the
[quickstart](quickstart.md). No Python installation is needed for that.

## Install from a checkout

Use Python 3.14 or newer and an activated virtual environment. From the
repository root, install the local `itop-schema-tools` project and its
pinned runtime dependency. For development use the [test setup](testing.md)
instead. Run all examples from the checkout root.

```bash
python -m pip install -r scripts/requirements.txt
validate-itop-xml --help
combine-itop-schema --help
```

Both commands print usage. The package imports as `itop_schema`.
Use local schema sources and fixtures from the checkout.

## Verify a generated schema against fixtures

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from lxml import etree

from itop_schema import combine_schema, validate_xml

with TemporaryDirectory() as output:
    schema = Path(output) / "inventory.xsd"
    combine_schema(Path("3.3/itop_design.xsd"), schema)
    validate_xml(schema, Path("tests/use_cases/3.3/valid/scalar-attributes.xml"))
    try:
        validate_xml(schema, Path("tests/use_cases/3.3/invalid/invalid-boolean.xml"))
    except etree.DocumentInvalid as error:
        print(error.error_log.last_error)
```

The first two calls return `None`. The last call reports the rejected
boolean. Use `error.error_log` for the individual validation diagnostics.
A valid data model still needs iTop compilation and runtime checks.

### `validate_xml(xsd_path: Path, xml_path: Path) -> None`

Pass the XSD as `xsd_path` and the instance as `xml_path`. The function
compiles the schema, parses the document and raises `etree.DocumentInvalid`
for a mismatch. Instance schema hints do not override the supplied XSD.
For manifest tests, use `extension.xsd` with fixtures in `tests/use_cases/extension/`.

### `combine_schema(input_path: Path, output_path: Path) -> None`

`input_path` is the master XSD. Local `xs:include` locations resolve
relative to each including file and must stay within the master directory.
The combiner preserves namespace prefixes, deduplicates resolved includes
and checks compilation before writing. `output_path` is created or replaced
atomically via a sibling temporary file. Its parent directories are created
as needed. Use a different path from your inputs. This tool does not
flatten `xs:import` or merge iTop XML deltas.

## Command-line syntax

| Command | Equivalent checkout script after installation | Result |
| --- | --- | --- |
| `validate-itop-xml xsd_path xml_path` | `python scripts/validate_xml.py xsd_path xml_path` | Prints `XML is valid against schema.` on success |
| `combine-itop-schema input_file output_file` | `python scripts/combine_schema.py input_file output_file` | Prints `Combined schema written to:` and the absolute path |
| `python scripts/update_dist.py [--repository-root REPOSITORY_ROOT]` | [Windows regeneration](testing.md) | Reads `schemas.json` and prints `Updated:` for each output |

The registry command defaults to the current directory and processes
supported versions before development versions. A later failure can leave
earlier outputs updated. Review the entire set after regeneration.

```bash
combine-itop-schema 3.3/itop_design.xsd build/itop-3.3.xsd
validate-itop-xml build/itop-3.3.xsd tests/use_cases/3.3/valid/menu-types.xml
validate-itop-xml 3.2/itop_design.xsd tests/use_cases/3.2/valid/class-inheritance.xml
validate-itop-xml extension.xsd tests/use_cases/extension/valid/multiple-modules-array.xml
```

All four commands should exit 0. Handled processing errors return 1 and
write to stderr. Argument errors exit 2. Use `-h` or `--help` for usage.
Redirected Windows consoles that cannot encode the success checkmark can
use Python UTF-8 mode (`PYTHONUTF8=1`).

## Troubleshoot failures

Reproduce a version mismatch with this command. Expect exit 1,
`XML validation failed` and an error about the fixed version.

```bash
validate-itop-xml 3.3/itop_design.xsd tests/use_cases/3.2/valid/minimal-design.xml
```

| Exception | Diagnostic or cause | Recovery |
| --- | --- | --- |
| `etree.DocumentInvalid` | XML validation failed | Read the file, line, column and message. Check version, required ids and typed values |
| `etree.XMLSyntaxError` | XML syntax error | Repair malformed XML in the file indicated, including the XSD if applicable |
| `etree.XMLSchemaParseError` | XML Schema is invalid | Restore missing includes, use a combined schema or fix conflicting declarations |
| `etree.LxmlError` | XML processing failed | Inspect the underlying parser or serialization diagnostic |
| `FileNotFoundError`, `OSError` | Error reading input or replacing output | Verify paths, permissions and locked files |
| `ValueError` | Disallowed DOCTYPE, invalid schema root, invalid include or prefix conflict | Remove the declaration or correct the include tree |

The validation CLI distinguishes the XML errors above. The combiner and
registry CLI use an `Error:` prefix. The shared parser disables network
access, DTD loading and entity substitution, then rejects a DOCTYPE on
directly parsed documents. The include directory check belongs to the
combiner. Use trusted schemas with the validator. For errors specific to
portal bricks or partial definitions see [known limitations](known-issues.md).
