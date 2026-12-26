# iTop DataModel XSD

[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg?logo=git&style=flat)](https://github.com/rudnerbjoern/iTop-schema/issues)
[![Validate XSD Schemas](https://github.com/rudnerbjoern/iTop-schema/actions/workflows/validate-xml.yml/badge.svg)](https://github.com/rudnerbjoern/iTop-schema/actions/workflows/validate-xml.yml)
[![Combine XSD Schemas](https://github.com/rudnerbjoern/iTop-schema/actions/workflows/combine-schema.yml/badge.svg)](https://github.com/rudnerbjoern/iTop-schema/actions/workflows/combine-schema.yml)

This project provides a community-maintained **XSD schema** for validating
`datamodel.my-module.xml` files used by the
[iTop CMDB software](https://www.itophub.io).

It helps detect syntax errors and structural inconsistencies before a data
model is imported into iTop.

> [!IMPORTANT]
> Successful schema validation does not guarantee that a data model is fully
> compatible with iTop. Always verify extensions with the
> [iTop toolkit](https://github.com/Combodo/itop-toolkit-community/releases)
> before deployment.

## Quick start

Use the published XSD directly in an XML editor or validator. No Python
installation, repository checkout or build step is required.

Validate an iTop 3.3 data model with `xmllint`:

```bash
xmllint --noout \
  --schema https://rudnerbjoern.github.io/iTop-schema/3.3/itop_design.xsd \
  datamodel.my-module.xml
```

For IDE validation, reference the same versioned schema in the data model:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/3.3/itop_design.xsd">
```

See the [quickstart](docs/quickstart.md) for complete XML examples and
offline validation if your validator cannot load schemas over HTTPS.

## Supported versions

| Version | Status                  | Schema                             |
| ------- | ----------------------- | ---------------------------------- |
| Latest  | Currently points to 3.3 | [Latest endpoint][latest-schema]   |
| 3.3     | Supported (STS)         | [Version 3.3 endpoint][schema-3-3] |
| 3.2     | Supported (LTS)         | [Version 3.2 endpoint][schema-3-2] |

The `Latest` endpoint follows the release configured by this project and may
change to a newer iTop STS or LTS version. Use a versioned URL when validation
must remain reproducible across future releases.

If your data model declares `<itop_design version="3.2">` and uses the
unversioned URL, switch its schema URL to the [3.2 endpoint][schema-3-2].

The project remains at an early stage. The schemas are incomplete, and some
iTop data model constructs are not represented correctly yet. See the
[known limitations](docs/known-issues.md) for examples.

## Usage

### Reference a schema from a data model

For stable validation, reference the schema matching the targeted iTop
version:

```xml
xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd"
```

Use the following endpoint only when automatically following this project's
latest supported version is intentional:

```xml
xsi:noNamespaceSchemaLocation="https://rudnerbjoern.github.io/iTop-schema/itop_design.xsd"
```

Visual Studio Code users can use the
[XML extension by Red Hat](https://marketplace.visualstudio.com/items?itemName=redhat.vscode-xml)
for schema-based validation and completion.

### Validate from the command line

Any XML validator with XSD support can use the published schema. For example:

```bash
xmllint --noout \
  --schema https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd \
  datamodel.my-module.xml
```

### Validate offline

The versioned files such as `3.2/itop_design.xsd` are the published schema
entry points and can reference additional XSD files from the same version
directory.

For offline validation, download the self-contained schema for your data model
version. Both [`dist/3.3/itop_design.xsd`](dist/3.3/itop_design.xsd) and
[`dist/3.2/itop_design.xsd`](dist/3.2/itop_design.xsd) include all local schema
definitions.

> [!WARNING]
> A data model containing an `xml-model` processing instruction may not be
> accepted by the iTop installer. Prefer `xsi:noNamespaceSchemaLocation` for
> editor integration.
>
> ```xml
> <?xml version="1.0" encoding="UTF-8"?>
> <?xml-model href="https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd"?>
> <itop_design xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="3.2">
> ```

## Extend the schema for custom definitions

Create a local `itop_design.xsd` when a module requires additional types or
constraints. Include the community-maintained versioned schema and add custom
definitions locally:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">

  <!-- Include the community-maintained base schema -->
  <xs:include schemaLocation="https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd"/>

  <xs:complexType name="AttributeMyOwnDefinition">
    <xs:complexContent>
      <xs:extension base="AttributeDefinition">
        <xs:sequence>
          <xs:element name="sql" type="xs:string"/>
          <xs:element name="default_value" type="xs:string"/>
          <xs:element name="is_null_allowed" type="xs:boolean"/>
          <xs:element name="own_value" type="xs:nonNegativeInteger" minOccurs="0" default="150"/>
          <xs:element name="other_value" type="xs:string" minOccurs="0"/>
        </xs:sequence>
      </xs:extension>
    </xs:complexContent>
  </xs:complexType>

</xs:schema>
```

This keeps project-specific definitions separate while retaining the shared
iTop data model structure. See the
[sv-geolocation example](https://github.com/Super-Visions/sv-geolocation/blob/master/doc/itop_design.xsd)
for a real-world implementation.

### Migrating custom simple types

In the 3.2 and 3.3 schemas, the iTop types `string`, `integer`, and `float`
are complex types with simple content so that typed constants can carry an
`id`. If a custom `xs:simpleType` uses one of these names as its restriction
base, use `xs:string`, `xs:integer`, or `xs:float`, respectively.
For example, change `<xs:restriction base="integer">` to
`<xs:restriction base="xs:integer">` in your XSD. In iTop data model XML,
continue to write `xsi:type="integer"` on the constant.

The theme import type `variables` also changed from a simple type to a
complex type with simple content. Use `xs:string` as the base for a custom
simple type that previously restricted `variables`.

### Migrating theme imports

In both schema versions, each `branding/themes/theme/imports/import` now
requires an `id`, including imports without an explicit `xsi:type`. Give each
existing import a stable identifier and keep its SCSS path as the element text.
For example, change `<import>theme/colors.scss</import>` to
`<import id="palette">theme/colors.scss</import>`.

## Guides for iTop extension authors

- [Data model reference](docs/datamodel.md) covers classes, fields, links and deltas.
- [Lifecycle and events](docs/lifecycle.md) connects states, actions and methods.
- [Presentation and branding](docs/interface.md) covers indexes, menus, portals and themes.
- [Property types](docs/property-types.md) explains the 3.3 Designer metadata.
- [Extension manifests](docs/extension.md) covers `extension.xml`.
- [Architecture and migration](docs/versions.md) covers schema selection,
  custom field types and migration of constant and import types.

## Development and testing

The [internal Python tools](docs/tools.md) are for schema maintainers.
They build the distributions and check the schemas against test fixtures.

See the [testing guide](docs/testing.md) for local setup, Pytest, coverage,
VS Code Test Explorer, and the PowerShell test lifecycle.

Maintainers should follow the [release guide](docs/releases.md) when publishing
or changing supported schema versions.

## Contributing

Contributions are welcome, particularly:

- corrections and additions to the schemas;
- test cases based on real-world iTop data models;
- reports for unsupported or incorrectly validated constructs.

Review the [known limitations](docs/known-issues.md) and
[open issues](https://github.com/rudnerbjoern/iTop-schema/issues), or submit a
pull request.

## Contributors

Thanks to everyone who has contributed to this project.

Special thanks to:

- [@Hipska](https://github.com/Hipska) — for valuable additions, corrections,
  and improvements to the XSD.

[latest-schema]: https://rudnerbjoern.github.io/iTop-schema/itop_design.xsd
[schema-3-2]: https://rudnerbjoern.github.io/iTop-schema/3.2/itop_design.xsd
[schema-3-3]: https://rudnerbjoern.github.io/iTop-schema/3.3/itop_design.xsd
