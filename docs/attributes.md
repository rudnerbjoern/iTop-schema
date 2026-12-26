# iTop field types for datamodel XML in 3.2 and 3.3

Use these type names on `itop_design/classes/class/fields/field/@xsi:type`.
The untyped `field` element is open. A concrete type enables the editor to
check its children. The shared `AttributeDefinition` base requires `id`
and provides delta attributes. Its derived types allow partial definitions
so a patch can change one property.

## Change one property on an existing field

Assume a previous module defines `Server.inventory_code` as an
`AttributeString` and already sets `tracking_level`. This delta changes
only that setting. Keep the existing type and both identifiers.

```xml
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="Server" _delta="must_exist">
            <fields>
                <field id="inventory_code" xsi:type="AttributeString" _delta="must_exist">
                    <tracking_level _delta="redefine">none</tracking_level>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

Expect XSD success. Switching `none` to `details` fails because the field
is scalar. A missing target field is detected only when assembling the
modules. For a new field use [the definition example](quickstart.md).

## Select a type and its properties

These tables cover the field types in both versioned XSDs. The right
column lists selected supported child elements for each type. It is not
a list of mandatory properties. For example, `is_null_allowed` is checked
as a boolean, while `default_value` on `AttributeInteger` is text in the
XSD. Check actual default values in iTop.

### Scalar and formatted fields

| Field type | Example child elements |
| --- | --- |
| `AttributeString` | `sql`, `default_value`, `validation_pattern`, `is_null_allowed` |
| `AttributeBoolean` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeInteger` | `sql`, `default_value`, `tracking_level` |
| `AttributeDecimal` | `sql`, `digits`, `decimals` |
| `AttributePercentage` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeDuration` | `sql`, `default_value`, `tracking_level` |
| `AttributeDate` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeDateTime` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeDeadline` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeText` | `width`, `height`, `format` |
| `AttributeLongText` | `width`, `height`, `sql` |
| `AttributeHTML` | `width`, `height`, `sql` |
| `AttributeOQL` | `default_value`, `format`, `dependencies` |
| `AttributeClass` | `class_category`, `more_values`, `validation_pattern` |
| `AttributeCaseLog` | `sql`, `is_null_allowed`, `tracking_level` |
| `AttributeIPAddress` | `sql`, `default_value`, `is_null_allowed` |
| `AttributeEmailAddress` | `sql`, `validation_pattern` |
| `AttributePhoneNumber` | `sql`, `validation_pattern` |
| `AttributeURL` | `sql`, `target`, `validation_pattern` |
| `AttributePassword` | `sql`, `validation_pattern` |
| `AttributeOneWayPassword` | `sql`, `validation_pattern` |
| `AttributeEncryptedPassword` | `sql`, `validation_pattern` |
| `AttributeEncryptedString` | `sql`, `validation_pattern` |

`AttributeDeadline` inherits from `AttributeDateTime`, `AttributePassword`
from `AttributeString` and `AttributeOQL` from `AttributeText`.
For `AttributeOQL` and `AttributeText`, `format` accepts `text` or `html`.
The schema does not parse OQL or enforce application password behavior.

### Choices, files and custom content

| Field type | Example child elements |
| --- | --- |
| `AttributeEnum` | `values`, `sort_type`, `display_style`, `default_style` |
| `AttributeEnumSet` | `values`, `max_items`, `default_value` |
| `AttributeMetaEnum` | `values`, `mappings`, `default_style` |
| `AttributeTagSet` | `max_items`, `tag_code_max_len` |
| `AttributeBlob` | `sql`, `is_null_allowed`, `tracking_level` |
| `AttributeImage` | `display_max_width`, `storage_max_height`, `default_image` |
| `AttributeCustomFields` | `handler_class`, `tracking_level` |
| `AttributeDashboard` | `is_user_editable`, `definition_file`, `definition` |

A module-specific `xsi:type` such as `AttributeMyOwnDefinition` requires
a [custom XSD](versions.md#use-the-custom-type-from-the-readme).
`AttributeCustomFields` is a separate built-in field with a handler.

### Links, timing and derived values

| Field type | Example child elements |
| --- | --- |
| `AttributeExternalKey` | `target_class`, `sql`, `on_target_delete`, `filter` |
| `AttributeExternalField` | `extkey_attcode`, `target_attcode` |
| `AttributeHierarchicalKey` | `sql`, `filter`, `on_target_delete` |
| `AttributeObjectKey` | `sql`, `class_attcode` |
| `AttributeLinkedSet` | `linked_class`, `ext_key_to_me`, `edit_mode`, `edit_when` |
| `AttributeLinkedSetIndirect` | `linked_class`, `ext_key_to_me`, `ext_key_to_remote` |
| `AttributeRedundancySettings` | `relation_code`, `from_class`, `neighbour_id`, `min_up` |
| `AttributeStopWatch` | `states`, `goal`, `working_time`, `thresholds` |
| `AttributeSubItem` | `target_attcode`, `item_code` |

For a complete relationship patch see [external keys and reverse links](datamodel.md#add-external-keys-reverse-links-and-neighbours).
For linked sets, `tracking_level` also allows `list` and `details`.

## Expose a stopwatch deadline

In this schema example, a stopwatch defines a threshold of 100 and a
subitem refers to that threshold. The target model needs matching lifecycle
states, a goal implementation and the action stimulus.

[Test case](../tests/use_cases/3.3/valid/stopwatch-and-subitems.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="ExampleServiceTarget" _delta="define">
            <fields>
                <field id="response_time" xsi:type="AttributeStopWatch">
                    <always_load_in_tables>true</always_load_in_tables>
                    <states>
                        <state id="new"/>
                        <state id="assigned"/>
                    </states>
                    <working_time/>
                    <goal>ExampleMetricComputer</goal>
                    <thresholds>
                        <threshold id="75">
                            <highlight>
                                <code>warning</code>
                                <persistent>false</persistent>
                            </highlight>
                            <actions/>
                        </threshold>
                        <threshold id="100">
                            <highlight>
                                <code>critical</code>
                                <persistent>true</persistent>
                            </highlight>
                            <actions>
                                <action>
                                    <verb>ApplyStimulus</verb>
                                    <params><param>ev_timeout</param></params>
                                </action>
                            </actions>
                        </threshold>
                    </thresholds>
                </field>
                <field id="response_deadline" xsi:type="AttributeSubItem">
                    <target_attcode>response_time</target_attcode>
                    <item_code>100_deadline</item_code>
                </field>
                <field id="response_time_spent" xsi:type="AttributeSubItem">
                    <target_attcode>response_time</target_attcode>
                    <item_code>timespent</item_code>
                </field>
            </fields>
        </class>
    </classes>
</itop_design>
```

Expect validation success. The XSD requires a threshold id from 0 to 100.
It checks the form of `100_deadline` but cannot confirm the matching
threshold exists on the referenced stopwatch. Test the timing calculation
and action in iTop.
