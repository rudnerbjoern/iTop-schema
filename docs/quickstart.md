# Validate an iTop data model

Use the published XSD directly in an XML editor or validator. You do not
need Python, the project repository or any build tools.

Use the model format declared by `itop_design/@version`. A successful check
means one XML document satisfies the chosen XSD. Before deployment, load the
actual module set in a test instance, compile with the target iTop version,
and exercise affected screens, permissions and transitions. See the
[iTop toolkit](https://github.com/Combodo/itop-toolkit-community/releases)
and [known limitations](known-issues.md).

## Choose the schema for your file

| File being edited | Online XSD for the editor | Single file for offline use |
| --- | --- | --- |
| `datamodel.*.xml` with `version="3.2"` | [3.2 entry point](https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd) | [Download 3.2](https://rudnerbjoern.github.io/iTop-schema/dist/3.2/itop_design.xsd) |
| `datamodel.*.xml` with `version="3.3"` | [3.3 entry point](https://rudnerbjoern.github.io/iTop-schema/3.3/itop_design.xsd) | [Download 3.3](https://rudnerbjoern.github.io/iTop-schema/dist/3.3/itop_design.xsd) |
| `extension.xml` with root `extension` | [Manifest schema](https://rudnerbjoern.github.io/iTop-schema/extension.xsd) | Save the same `extension.xsd` |

For an existing model, keep the XML declaration, root version and all child
elements. Add `xmlns:xsi` once and set `xsi:noNamespaceSchemaLocation` on
the existing root. If your module files must stay unchanged, use an
[editor association](editor.md) instead.

## Connect a 3.2 model to the published schema

Here is a complete `datamodel.inventory.xml` for a module extending an
existing `Server` class. It assumes that `inventory_code` is a new field.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="inventory_code" xsi:type="AttributeString" _delta="define">
                    <sql>inventory_code</sql>
                    <default_value/>
                    <is_null_allowed>true</is_null_allowed>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

The editor should accept the model and offer the properties of
`AttributeString`. If you already have this field, keep your existing
definition. The example below shows the matching 3.3 association.

## Check a 3.3 model in an editor

Save this as `datamodel.inventory.xml`. Use an XSD-aware editor such as VS Code
with [XML by Red Hat](https://marketplace.visualstudio.com/items?itemName=redhat.vscode-xml).
Allow retrieval of the versioned schema and its relative includes for online
validation. Keep the root outside any default namespace.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/3.3/itop_design.xsd">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="inventory_code" xsi:type="AttributeString" _delta="define">
                    <sql>inventory_code</sql>
                    <default_value/>
                    <is_null_allowed>true</is_null_allowed>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

Expect no schema error. Temporarily change `true` to `yes`. An invalid
boolean diagnostic confirms the editor resolved the field type. Restore
`true`. The installed model must already contain `Server` without this field.
Prefer the schema hint over an `xml-model` processing instruction, which may
cause installer problems.

## Check a 3.2 model offline

Download [the standalone 3.2 XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.2/itop_design.xsd)
as `itop_design.xsd` next to
`datamodel.local.xml` and save this complete document there.

```xml
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="itop_design.xsd">
    <classes/>
</itop_design>
```

Open the document in your XML editor. It should validate offline.
For an optional command-line check, run an XSD-enabled `xmllint` in that directory.

```bash
xmllint --nonet --noout --schema itop_design.xsd datamodel.local.xml
```

Expect exit 0. For 3.3 use [the standalone 3.3 XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.3/itop_design.xsd)
and change the XML version too. Keep downloaded versions in separate folders.
A relative hint resolves from the XML document, while command-line paths
resolve from the working directory.

## Download once and validate locally

For a standalone check without a checkout, download the combined schema over
HTTPS with curl. Run beside the 3.3 inventory document above.

```bash
curl --fail --location --output inventory-3.3.xsd https://rudnerbjoern.github.io/iTop-schema/dist/3.3/itop_design.xsd
xmllint --nonet --noout --schema inventory-3.3.xsd datamodel.inventory.xml
```

Expect a successful download and a valid document. The explicit local XSD
also works when the validator lacks HTTPS support. For an offline editor,
change the hint to `inventory-3.3.xsd`. Record the exact schema revision or
retain a copy for reproducible builds. A versioned path can still receive fixes.

## Choose a schema and a guide

| Task | Start here |
| --- | --- |
| Get completion and diagnose editor errors without modifying XML | [Editor setup](editor.md) |
| Use the README's `AttributeMyOwnDefinition` in a module | [Custom fields](versions.md#use-the-custom-type-from-the-readme) |
| Select 3.2 or 3.3, extend a schema | [Architecture and migration](versions.md) |
| Write classes, fields, links, indexes and deltas | [Data model reference](datamodel.md) |
| Find a field type and the properties it accepts | [Field type reference](attributes.md) |
| Define states, stimuli, actions and methods | [Lifecycle and events](lifecycle.md) |
| Present data, add menus and style a portal | [Presentation and branding](interface.md) |
| Inspect 3.3 Designer metadata | [Property types](property-types.md) |
| Validate extension.xml | [Extension manifests](extension.md) |
| Diagnose rejected models and compiler differences | [Known limitations](known-issues.md) |
