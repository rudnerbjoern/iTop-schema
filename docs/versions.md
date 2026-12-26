# iTop schema architecture and version migration

## Resolve the entry point

[schemas.json](../schemas.json) lists supported releases 3.2 and 3.3.
The current latest version is **3.3**. The development list is empty.
Paths below are relative to `https://rudnerbjoern.github.io/iTop-schema/`.

| File | Purpose |
| --- | --- |
| [itop_design.xsd](../itop_design.xsd) | Moving alias including the latest versioned entry point |
| [3.2/itop_design.xsd](../3.2/itop_design.xsd) | 3.2 source with inline declarations |
| [3.3/itop_design.xsd](../3.3/itop_design.xsd) | 3.3 source including [itop-delta.xsd](../3.3/itop-delta.xsd) and [property_types.xsd](../3.3/property_types.xsd) |
| [3.2 distribution](../dist/3.2/itop_design.xsd), [3.3 distribution](../dist/3.3/itop_design.xsd) | Self-contained versions for local validation |
| [extension.xsd](../extension.xsd) | Independent extension descriptor schema |

The 3.3 property module also includes the delta module. Keep these files
together when using the modular schema locally. For a single-file setup,
download the [standalone XSD](quickstart.md) for your version. It already
contains all required declarations.

## Move a model or custom XSD from 3.2 to 3.3

1. Preserve a working 3.2 copy. Check it with the 3.2 XSD.
2. Update the copy's required `version` and its schema hint together.
   A 3.2 root fails against 3.3 and vice versa.
3. Review these differences, resolve validation errors and test the complete
   module set in iTop. Changing a version string alone cannot migrate behavior.

| Area | 3.2 | 3.3 |
| --- | --- | --- |
| `meta/property_types` | Rejected | [Designer metadata](property-types.md) with optional type selection |
| `TemplateMenuNode/template_file` | Accepted | Accepted for compatibility, [ignored by iTop](known-issues.md) |
| `alteredEmptyNode`, `alteredEmptyIdNode` | Named types | Removed. Inspect inline declarations before adapting custom types |
| `properties/indexes/index/attributes/attribute` | Empty content with id | `alteredIdString` permits text as well as an id |
| `properties/reconciliation/attributes/attribute` | Empty content with id | Also uses `alteredIdString` |
| `user_rights/groups/group/classes` | Accepts `_delta` on this container | Drop the container attribute. Individual `class` entries still allow it |
| `properties/uniqueness_rules/rule/attributes` | At least one attribute when present | May be empty |

A 3.3 fixture alone does not establish a version difference. For instance,
the [order column](../tests/use_cases/3.3/valid/delta-order-column.xml)
requires both `id` and `ascending` in both versions.
Compare the same [3.2 group](../tests/use_cases/3.2/valid/group-classes-delta.xml)
and [rejected 3.3 group](../tests/use_cases/3.3/invalid/group-classes-delta.xml)
to see a change that affects validation.

## Use the custom type from the README

Suppose your extension supplies `AttributeMyOwnDefinition` and the stock
schema reports an unknown `xsi:type`. The [README wrapper](../README.md#extend-the-schema-for-custom-definitions)
adds its grammar while keeping iTop's standard fields available.

1. Copy the complete `xs:schema` example from the README into a local
   `itop_design.xsd` beside `datamodel.my-module.xml`. Keep its absolute
   3.2 include when your editor can fetch remote schemas.
2. To work offline, save the [combined 3.2 XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.2/itop_design.xsd)
   as `itop-base-3.2.xsd` in that directory. In your wrapper only, set
   `<xs:include schemaLocation="itop-base-3.2.xsd"/>`. Using the wrapper's
   own filename would make it include itself.
3. Point the XML document at the wrapper so that the editor sees the
   additional type. Here is a complete instance for a module extending
   `Server` with a new `custom_code` field.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="itop_design.xsd">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="custom_code" xsi:type="AttributeMyOwnDefinition" _delta="define">
                    <sql>custom_code</sql>
                    <default_value/>
                    <is_null_allowed>true</is_null_allowed>
                    <own_value>150</own_value>
                    <other_value>inventory</other_value>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

For a command-line check in the offline directory, run
`xmllint --nonet --noout --schema itop_design.xsd datamodel.my-module.xml`.
Expect success. The base `AttributeDefinition` requires `id`. The wrapper's
`xs:sequence` requires `sql`, `default_value` and `is_null_allowed` in that
order. Only `own_value` and `other_value` are optional. A negative
`own_value` fails.
Validating against `itop-base-3.2.xsd` alone fails because the extra type
is defined only by your wrapper.

For 3.3, update the model version and select the 3.3 base in the wrapper.
Keep the local hint pointing at the wrapper. An XSD declaration enables
editor validation and completion. Your module must still provide the
corresponding iTop field implementation.

## Add a field type locally

Download the [standalone 3.2 XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.2/itop_design.xsd)
as `itop_design.xsd`. Save this wrapper as `inventory.xsd` in the same
directory. The relative include works offline.

```xml
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
    <xs:include schemaLocation="itop_design.xsd"/>
    <xs:complexType name="InventoryField">
        <xs:complexContent>
            <xs:extension base="AttributeDefinition">
                <xs:sequence>
                    <xs:element name="capacity" type="xs:nonNegativeInteger"/>
                </xs:sequence>
            </xs:extension>
        </xs:complexContent>
    </xs:complexType>
</xs:schema>
```

Save the matching document as `datamodel.capacity.xml`. In this alternative
layout `inventory.xsd` is the wrapper and `itop_design.xsd` is the download.

```xml
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:noNamespaceSchemaLocation="inventory.xsd">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="slots" xsi:type="InventoryField" _delta="define">
                    <capacity>8</capacity>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

Select `inventory.xsd` in your editor or run
`xmllint --nonet --noout --schema inventory.xsd datamodel.capacity.xml`
beside the two schema files. Expect success. A negative capacity fails,
and the stock XSD cannot resolve `InventoryField`. The wrapper only teaches
validators this syntax. Supply a corresponding implementation in iTop.

In both versions use `xs:string`, `xs:integer` and `xs:float` as restriction
bases for custom simple types. The unprefixed constant types and theme
`variables` have complex types with simple content. Keep `xsi:type="integer"`
in instance XML and use `xs:string` when restricting plain SCSS paths.
