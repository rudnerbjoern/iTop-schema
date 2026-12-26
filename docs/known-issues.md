# Known schema limitations

The schemas are still incomplete. The examples below document known iTop data
model constructs that are not currently represented correctly.

Please check the project's
[open issues](https://github.com/rudnerbjoern/iTop-schema/issues) before
reporting another occurrence.

## Template menus in iTop 3.3

The 3.3 schema accepts `template_file` on a `TemplateMenuNode` for compatibility
with existing XML. iTop 3.3 ignores the value when compiling a menu and removes
the element when converting a 3.2 data model. See the iTop 3.3
[menu compiler](https://github.com/Combodo/iTop/blob/3.3.0/setup/compiler.class.inc.php#L2505-L2507)
and [format converter](https://github.com/Combodo/iTop/blob/3.3.0/setup/itopdesignformat.class.inc.php#L1006-L1023).

## Required elements in delta files

iTop evaluates mandatory class properties on the merged data model.
A new class introduced with `_delta="define"` supplies its definition.
An extension using `_delta="must_exist"` can add a field to an existing class
and rely on the parent and properties supplied by another module. The XSD
validates one file at a time. Use the iTop compiler to check the assembled
model. See the [XML reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:xml_reference#principles).

## `module_designs/module_design/bricks/brick`

The following example is expected to fail XSD validation in both versions.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <module_designs>
        <module_design id="itop-portal" xsi:type="portal">
            <bricks>
                <brick id="cis-for-portal-user" xsi:type="Combodo\iTop\Portal\Brick\ManageBrick">
                    <!-- brick content -->
                </brick>
            </bricks>
        </module_design>
    </module_designs>
</itop_design>
```

Returns this error:

> **cvc-attribute.3**: The value
> 'Combodo\iTop\Portal\Brick\ManageBrick' of attribute 'xsi:type' on element
> 'brick' is not valid with respect to its type, 'QName'.

iTop uses the PHP class name to select the brick implementation. Its namespace
separators (backslashes) are outside the character set allowed in an XML
`QName`, which XML Schema requires for `xsi:type`. This applies to bricks in
both model versions. See the [iTop portal reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:portal_xml#bricks).
