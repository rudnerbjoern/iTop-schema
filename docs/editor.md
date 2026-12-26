# XML validation and completion for iTop extensions in VS Code

Use [XML by Red Hat](https://marketplace.visualstudio.com/items?itemName=redhat.vscode-xml)
to check an iTop module as you edit it. If the schema should travel with
the XML, use the [versioned schema hint](quickstart.md). If you want to
leave the module files unchanged, use a workspace association instead.

## Associate both XML files without editing the module

This example uses one folder targeting iTop 3.3. Open the folder in VS Code
and save the [standalone data model XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.3/itop_design.xsd)
and [manifest XSD](https://rudnerbjoern.github.io/iTop-schema/extension.xsd)
under `schemas/`. Keep the two filenames distinct.

```text
inventory/
    .vscode/settings.json
    schemas/itop_design.xsd
    schemas/extension.xsd
    datamodel.inventory.xml
    extension.xml
```

Add the following entries to your workspace settings. Merge them into any
existing `xml.fileAssociations` array. The paths below resolve from the
folder you opened, even when the XML document is in a subdirectory.

```json
{
    "xml.fileAssociations": [
        {
            "pattern": "datamodel.*.xml",
            "systemId": "${workspaceFolder}/schemas/itop_design.xsd"
        },
        {
            "pattern": "extension.xml",
            "systemId": "${workspaceFolder}/schemas/extension.xsd"
        }
    ]
}
```

For a 3.2 workspace use the [standalone 3.2 model XSD](https://rudnerbjoern.github.io/iTop-schema/dist/3.2/itop_design.xsd)
in the same location. The manifest association stays the same.
A filename pattern cannot distinguish two models by `version`.
For mixed versions, use explicit filename patterns for each schema or
put the matching hint on each model. See the extension's
[file association guide](https://github.com/redhat-developer/vscode-xml/blob/main/docs/Validation.md#xml-file-association-with-xsd).

## Check that the editor is using the right XSD

Open this test document as `datamodel.inventory.xml`. It has no schema
location hint. The `xsi` declaration is still necessary for `xsi:type`.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="inventory_code" xsi:type="AttributeString" _delta="define">
                    <sql>inventory_code</sql>
                    <is_null_allowed>true</is_null_allowed>
                    <tracking_level>all</tracking_level>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

1. The document should have no schema errors. Inside the typed `field`,
   request completion for a new child. Look for `default_value` or
   `validation_pattern`. Hover over annotated declarations for help.
2. In a scratch copy, change `tracking_level` to `details`. Expect an
   error because this scalar field accepts `none` or `all`. Restore `all`.
3. Open the [example manifest](extension.md) as `extension.xml`.
   Change `modules type="array"` to `modules type="hash"` in a copy.
   Expect a fixed-value error. Restore `array`.

These checks work without an iTop installation. Test the actual extension
against the installed modules before deploying it.

## Diagnose missing completion or unexpected validation errors

| Symptom | Check | Fix |
| --- | --- | --- |
| Malformed XML is flagged but the invalid tracking level passes | Is the document in XML mode and associated with the expected XSD? Is `xsi:type` present on the field? | Confirm the filename matches the pattern and select a concrete [field type](attributes.md). |
| The editor cannot find a declaration for `itop_design` | Inspect the root and the selected XSD | Keep the root outside a default namespace. Use `xsi:noNamespaceSchemaLocation` for an inline hint. |
| The editor cannot load `itop-delta.xsd` or `property_types.xsd` | Was only the modular 3.3 entry point downloaded? | Replace the local copy with the combined 3.3 file from `dist/3.3/`. |
| The root version violates a fixed value | Compare the model version with the selected XSD, including any workspace association | Pin the matching version. The unversioned endpoint follows the latest release. |
| A custom `xsi:type` cannot be resolved | Is the editor loading the base schema directly? | Associate the [local wrapper](versions.md#use-the-custom-type-from-the-readme) that declares the extra type. |
| A manifest reports an unexpected `extension` element | Check whether a broad wildcard assigned the data model XSD to every XML file | Use separate associations for `extension.xml` and `datamodel.*.xml`. |
| The model validates but iTop rejects it | Check merge order, missing modules and unsupported constructs | Review the [known limitations](known-issues.md) and test the merged model in iTop. |
