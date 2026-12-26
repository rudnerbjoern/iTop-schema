# Validate an iTop extension.xml manifest

Save the example as `extension.xml`. Associate it with the published
[extension.xsd](https://rudnerbjoern.github.io/iTop-schema/extension.xsd)
in your XML editor. The same manifest schema applies independently of
the 3.2 or 3.3 data model. For offline use, save `extension.xsd` next
to the manifest. No repository checkout or Python tools are required.
See [editor associations](editor.md) for a VS Code setup that checks
both types of XML without adding anything to the package descriptor.

[Test case](../tests/use_cases/extension/valid/multiple-modules-array.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<extension format="1.0">
  <extension_code>example</extension_code>
  <company>Example</company>
  <author>Example Author</author>
  <label>Example extension</label>
  <description>Extension descriptor for schema validation</description>
  <version>0.1.0</version>
  <modules type="array">
    <module>
      <id>example-0</id>
      <version>0.1.0</version>
    </module>
    <module>
      <id>example-1</id>
      <version>0.1.0</version>
    </module>
  </modules>
  <release_date>2026-10-27</release_date>
  <version_description>Initial release</version_description>
  <itop_version_min>3.2.0</itop_version_min>
  <status>stable</status>
  <mandatory>false</mandatory>
  <more_info_url>https://example.com/extension</more_info_url>
</extension>
```

Expect no schema errors. For an optional command-line check, run
`xmllint --nonet --noout --schema extension.xsd extension.xml` in the
directory containing both files. Expect exit 0.

Keep the child elements in the order shown. All are required
except `modules`. If present, `modules` contains at least one `module`,
each with `id` then `version`. The optional `format` attribute is fixed
to `1.0`. The optional `modules/@type` is fixed to `array` even for a
single module. See the [single module without type](../tests/use_cases/extension/valid/single-module-without-type.xml).

Use an XML Schema date for `release_date`, a boolean for `mandatory`
and a URI for `more_info_url`. The schema treats `itop_version_min` as
a token. It does not compare versions or confirm that modules exist.

## Diagnose an invalid modules type

Changing `modules/@type` to `hash` produces a fixed-value error.
See the [rejected manifest](../tests/use_cases/extension/invalid/multiple-modules-hash.xml).
Replace `type="hash"` with
`type="array"` or omit that attribute. Validate each module's data model
separately, then test installation on the minimum supported iTop version.
