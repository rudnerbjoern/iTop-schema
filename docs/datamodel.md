# iTop DataModel XML reference for 3.2 and 3.3

Each example is a complete **single-file XSD check**. Use the
[matching versioned schema](quickstart.md) and expect validation success.
The tests also check these examples with the other supported version after
changing the root version. Synthetic names stand for classes and fields
that your installed modules must supply.

## Root and sections

Use an unqualified `itop_design` with required `version="3.2"` or
`version="3.3"`. Optional `load` accepts `lax` or `strict`. It does not
switch off constraints in the XSD validator. The root uses `xs:all`.
Each section below can occur once, in any order. An empty root is valid.

[Test case](../tests/use_cases/3.2/valid/minimal-design.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2"/>
```

| Section | Contents |
| --- | --- |
| `classes` | Class definitions, inheritance, relationships, [lifecycle and methods](lifecycle.md) |
| `menus`, `branding`, `portals`, `module_designs` | [Console and portal configuration](interface.md) |
| `user_rights` | `groups/group` for class sets and `profiles/profile` for grants |
| `files`, `dictionaries` | Embedded files and dictionary entries |
| `constants`, `snippets` | Typed constants and PHP snippet metadata |
| `module_parameters` | `parameters` with module id and lax child validation |
| `events`, `event_listeners` | Event contracts and global subscriptions |
| `meta` | Designer metadata including [3.3 property types](property-types.md) |

## Define a child class and scalar fields

Set `parent` to the base class. Map the class and its fields to SQL names
in `properties` and `fields`. For an existing class use `must_exist`
as in the [inventory example](quickstart.md). Here the new class is based
on the [inheritance fixture](../tests/use_cases/3.2/valid/class-inheritance.xml).

```xml
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="InventoryItem" _delta="define">
            <parent>cmdbAbstractObject</parent>
            <properties>
                <category>bizmodel,searchable</category>
                <abstract>false</abstract>
                <key_type>autoincrement</key_type>
                <db_table>inventory_item</db_table>
                <db_key_field>id</db_key_field>
                <db_final_class_field>finalclass</db_final_class_field>
                <naming><attributes><attribute id="name"/></attributes></naming>
            </properties>
            <fields>
                <field id="name" xsi:type="AttributeString">
                    <sql>name</sql>
                    <default_value/>
                    <is_null_allowed>false</is_null_allowed>
                    <tracking_level>all</tracking_level>
                </field>
                <field id="count" xsi:type="AttributeInteger">
                    <sql>item_count</sql>
                    <default_value>0</default_value>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

A class requires `id`. The class key combines `id` and `_delta` in one
`classes` container. Two definitions of the same id with `_delta="define"`
[fail](../tests/use_cases/3.3/invalid/duplicate-class.xml).
The XSD allows partial classes to support patches. It cannot verify the
parent, SQL layout or completeness of a new class after merging.

## Choose a field type

The local `field` declaration itself is open. Supply `xsi:type` to apply
a concrete field contract. Types derived from `AttributeDefinition`
require `id` and allow delta metadata. Many child elements are optional
to support changes to previously defined fields.
Use the [field type reference](attributes.md) to look up all 40 built-in
field types declared by these schemas and example properties for each.

| Need | Type and constraint | Complete example |
| --- | --- | --- |
| Text, numbers, switches | `AttributeString`, `AttributeInteger`, `AttributeBoolean`. Use XML booleans such as `true` for `is_null_allowed` | [Scalars](../tests/use_cases/3.3/valid/scalar-attributes.xml) |
| Class selector | `AttributeClass` adds `class_category` and `more_values` | [Classes](../tests/use_cases/3.2/valid/attribute-class.xml) |
| Stored query | `AttributeOQL` extends `AttributeText`. Format is `text` or `html`. Use CDATA for literal less-than signs | [OQL](../tests/use_cases/3.3/valid/attribute-oql.xml) |
| Styled choice | `AttributeEnum` supports `code`, `label` or `rank` sorting | [Enum](../tests/use_cases/3.3/valid/enum-with-style.xml) |
| Elapsed time | `AttributeStopWatch` tracks states and thresholds. `AttributeSubItem` exposes `timespent` or `100_deadline` | [Stopwatch](../tests/use_cases/3.3/valid/stopwatch-and-subitems.xml) |

Scalar tracking accepts `none` or `all`. Linked sets additionally accept
`list` and `details`. Unknown typed properties, unsupported tracking
levels and [invalid formats](../tests/use_cases/3.2/invalid/attribute-oql-invalid-format.xml)
fail. Even invalid query text can pass a string constraint.

For example, extend an existing class with a target selector, stored query
and display mode. The XSD accepts the following document. At runtime,
check that `Server` is available and the query returns the intended records.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="InventoryItem" _delta="must_exist">
            <fields>
                <field id="target" xsi:type="AttributeClass" _delta="define">
                    <sql>target</sql>
                    <default_value>Server</default_value>
                    <class_category>bizmodel</class_category>
                </field>
                <field id="scope" xsi:type="AttributeOQL" _delta="define">
                    <sql>scope</sql>
                    <default_value><![CDATA[SELECT Server WHERE id < 100]]></default_value>
                    <format>text</format>
                </field>
                <field id="mode" xsi:type="AttributeEnum" _delta="define">
                    <sql>mode</sql>
                    <values>
                        <value id="list"><code>list</code></value>
                        <value id="table"><code>table</code></value>
                    </values>
                    <default_value>list</default_value>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

## Add external keys, reverse links and neighbours

Assume `Organization` exists and `Contact.example_id` points back to
`ExampleRelation`. Use `AttributeExternalKey` for the stored reference and
`AttributeLinkedSet` for the reverse collection.

[Test case](../tests/use_cases/3.3/valid/external-relations.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="ExampleRelation" _delta="define">
            <fields>
                <field id="org_id" xsi:type="AttributeExternalKey">
                    <sql>org_id</sql>
                    <target_class>Organization</target_class>
                    <is_null_allowed>true</is_null_allowed>
                    <on_target_delete>DEL_MANUAL</on_target_delete>
                </field>
                <field id="contacts_list" xsi:type="AttributeLinkedSet">
                    <linked_class>Contact</linked_class>
                    <ext_key_to_me>example_id</ext_key_to_me>
                    <tracking_level>all</tracking_level>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

The XSD accepts `DEL_MANUAL`, `DEL_AUTO`, `DEL_MOVEUP` or `DEL_SILENT`
for `on_target_delete`. The latter two are marked for internal use.
Confirm the deletion policy for the relation before deploying it.
For indirect links supply a link class with both `ext_key_to_me` and
`ext_key_to_remote`. To project a remote property, pair `extkey_attcode`
and `target_attcode` on `AttributeExternalField`.

The following separate patch assumes the previous class has been loaded.
The class-level `relations` section describes navigation. Each relation
needs `neighbours` containing at least one identified `neighbour`.
Use `attribute` or describe traversal with `query_down` and `query_up`.
The direction, if supplied, is `both` or `down`.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="ExampleRelation" _delta="must_exist">
            <fields>
                <field id="org_name" xsi:type="AttributeExternalField" _delta="define">
                    <extkey_attcode>org_id</extkey_attcode>
                    <target_attcode>name</target_attcode>
                </field>
                <field id="assets" xsi:type="AttributeLinkedSetIndirect" _delta="define">
                    <linked_class>lnkExampleToAsset</linked_class>
                    <ext_key_to_me>example_id</ext_key_to_me>
                    <ext_key_to_remote>asset_id</ext_key_to_remote>
                </field>
            </fields>
            <relations>
                <relation id="impacts" _delta="merge">
                    <neighbours>
                        <neighbour id="organization" _delta="define">
                            <attribute>org_id</attribute>
                            <direction>down</direction>
                        </neighbour>
                    </neighbours>
                </relation>
            </relations>
        </class>
    </classes>
</itop_design>
```

The XSD cannot resolve the link class, verify reverse keys or compute
the relation graph. For index definitions and display order see
[indexes and presentation](interface.md).

## Apply delta operations

Choose the operation based on what earlier modules have loaded at the
same path and id. This patch changes the sort direction for an existing
column. Both `id` and `ascending` are required even on a replacement.

[Test case](../tests/use_cases/3.3/valid/delta-order-column.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3">
    <classes>
        <class id="Server" _delta="must_exist">
            <properties>
                <order>
                    <columns>
                        <column id="name" ascending="true" _delta="redefine"/>
                    </columns>
                </order>
            </properties>
        </class>
    </classes>
</itop_design>
```

| `_delta` | Intended effect during iTop assembly |
| --- | --- |
| `merge` | Default on `alteredNode`. Create the node if absent and process child changes |
| `must_exist` | Require a matching node before processing children |
| `if_exists` | Process children only when the target exists |
| `define` | Introduce a new subtree |
| `define_if_not_exists` | Supply a subtree only if absent |
| `redefine` | Replace an existing subtree as a whole |
| `force` | Supply a definition regardless of prior existence |
| `delete` | Remove a required target |
| `delete_if_exists` | Remove the target if present |

Do not put child operations inside `define` or `redefine`. iTop treats the
contents as a definition. For deletion identify the target without children.
Some XSD types still require children in a deletion patch. Check the
[3.2 reference](https://www.itophub.io/wiki/page?id=3_2_0:customization:xml_reference#principles)
or [3.3 reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:xml_reference#principles)
for merge behavior. An [unknown operation](../tests/use_cases/3.3/invalid/delta-style-icon-unknown-operation.xml)
on an altered node fails XSD validation. A missing target in another
module is a compiler concern.

## Group classes for a profile and name a field

Assume the inventory class exists. A group lists classes by id. The
profile references the group and names each grant with an action code.
Put the translated field name in an entry for the target dictionary.

```xml
<itop_design version="3.3">
    <user_rights>
        <groups>
            <group id="InventoryGroup" _delta="define">
                <classes><class id="InventoryItem"/></classes>
            </group>
        </groups>
        <profiles>
            <profile id="InventoryReader" _delta="define">
                <name>Inventory reader</name>
                <description>Inspect inventory items</description>
                <groups>
                    <group id="InventoryGroup">
                        <actions><action id="action:read">allow</action></actions>
                    </group>
                </groups>
            </profile>
        </profiles>
    </user_rights>
    <dictionaries>
        <dictionary id="EN US">
            <entries>
                <entry id="Class:InventoryItem/Attribute:name" _delta="define">Item name</entry>
            </entries>
        </dictionary>
    </dictionaries>
</itop_design>
```

Expect XSD success. Check the effective permissions of a test account
and verify the label in iTop. The XSD checks the action id but does not
compute grants or check the dictionary key against the field. For a
portable delta apply changes to individual class entries. See the
[container difference](versions.md) between 3.2 and 3.3.

## Set typed constants

Constants require an id. The numeric constant types allow empty content.
`bool` accepts `true`, `false` or empty content. Unlike `xs:boolean`, it
rejects `1` and `0`. Action parameters can use shared types without a
constant id. This fixture exercises lexical forms in isolation.

[Test case](../tests/use_cases/3.2/valid/typed-constants.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <constants>
        <constant id="LABEL" _delta="define">Example label</constant>
        <constant id="EXPRESSION" xsi:type="string" _delta="redefine"><![CDATA[A < B]]></constant>
        <constant id="OFFSET" xsi:type="integer" _delta="define">-42</constant>
        <constant id="RATIO" xsi:type="float" _delta="define">1.25</constant>
        <constant id="ENABLED" xsi:type="bool" _delta="define">true</constant>
        <constant id="DISABLED" xsi:type="bool">false</constant>
        <constant id="UNSET_INTEGER" xsi:type="integer"/>
        <constant id="UNSET_FLOAT" xsi:type="float"/>
        <constant id="UNSET_BOOL" xsi:type="bool"/>
    </constants>
</itop_design>
```
