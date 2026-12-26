# iTop 3.3 property types under meta

## Validate a typed definition

This is Designer metadata. The [3.3 entry point](../3.3/itop_design.xsd)
reserves `meta` for Combodo's ITSM Designer. Use this example to inspect
schema behavior. Ordinary object fields use [classes/class/fields](datamodel.md).
The 3.2 schema has no `meta/property_types` section.

Select types using `xsi:type`. The example is extracted from the
[3.3 integration model](../tests/fixtures/3.3/datamodel.must-validate.xml).

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <meta>
        <property_types _delta="define">
            <property_type id="Dashlet" xsi:type="Combodo-AbstractPropertyType" />
            <property_type id="DashletBadge" xsi:type="Combodo-PropertyType">
                <extends>Dashlet</extends>
                <definition xsi:type="Combodo-ValueType-PropertyTree">
                    <nodes>
                        <node id="class" xsi:type="Combodo-ValueType-Class">
                            <label>Label</label>
                            <categories-csv>bizmodel</categories-csv>
                        </node>
                    </nodes>
                </definition>
            </property_type>
        </property_types>
    </meta>
</itop_design>
```

Expect success against both 3.3 schemas. The same section under a 3.2
root fails against 3.2. The XSD does not resolve `extends` or check that
the category exists. The local `property_type` declaration has no explicit
type. Without `xsi:type` it uses `xs:anyType`, so even a missing id can
pass. Select the most specific applicable type.

| Property type | Required structure |
| --- | --- |
| `Combodo-AbstractAbstractPropertyType` | Abstract base with required `id` and optional `_delta` from [itop-delta.xsd](../3.3/itop-delta.xsd) |
| `Combodo-AbstractPropertyType` | Concrete type with the base attributes and no definition body |
| `Combodo-PropertyType` | Base attributes, then `extends` and `definition` in that order |

## Describe a collection of choices

The [property module](../3.3/property_types.xsd) defines value descriptors.
The common sequence is optional `label`, `usage` (`optional` or `required`)
and `relevance-condition`. A descriptor id, when present, starts with an
ASCII letter and continues with letters, digits or underscores. This
restriction is distinct from the string id of the enclosing property.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <meta>
        <property_types>
            <property_type id="Columns" xsi:type="Combodo-PropertyType">
                <extends>Dashlet</extends>
                <definition xsi:type="Combodo-ValueType-CollectionOfValues">
                    <usage>required</usage>
                    <xml-format xsi:type="Combodo-XMLFormat-CSV"/>
                    <value-type xsi:type="Combodo-ValueType-Choice">
                        <values>
                            <value id="name"><label>Name</label></value>
                            <value id="status"><label>Status</label></value>
                        </values>
                    </value-type>
                </definition>
            </property_type>
        </property_types>
    </meta>
</itop_design>
```

Expect XSD success. This defines a descriptor, without testing rendering or
CSV conversion. Moving `usage` after `value-type` violates the sequence.
For negative examples see [missing id](../tests/use_cases/3.3/invalid/property-type-missing-id.xml),
[invalid usage](../tests/use_cases/3.3/invalid/property-type-invalid-usage.xml)
and [reversed children](../tests/use_cases/3.3/invalid/property-type-wrong-order.xml).

## Choose a value or format type

Prepend `Combodo-ValueType-` to each suffix in this table.

| Suffix | Content after common metadata |
| --- | --- |
| `Abstract`, `Leaf` | Common base and scalar base. Leaf adds optional `xml-format` |
| `Label`, `String`, `Text` | Leaf with optional positive `min-length`, `max-length` and `not-blank` |
| `Choice`, `ChoiceFromInput` | Optional `values`. If present, one or more `value` elements with id and label |
| `Boolean` | `on` then `off`, each with `label` then `value` |
| `Integer`, `OQL`, `ProfileName`, `Icon` | No additional children beyond Leaf |
| `Class` | Optional `categories-csv` |
| `ClassAttribute` | `class` then one or more `category` entries such as `numeric` or `displayable` |
| `ClassAttributeGroupBy`, `AggregateFunction` | Required `class` |
| `ClassAttributeValue` | `class` then `attribute` |
| `PropertyTree` | `nodes` containing zero or more `node` descriptors |
| `Collection` | Optional `xml-format` then `prototype` containing zero or more nodes |
| `CollectionOfValues` | Optional `xml-format` then a leaf `value-type` |

The `Combodo-XMLFormat-Abstract` base and `Combodo-XMLFormat-CSV` take no
children. `Combodo-XMLFormat-ValueAsId` requires `tag-name`.
`Combodo-XMLFormat-FlatArray` requires `count-tag` then `tag-format`
with template placeholders such as `$id$` and `$rank$`.
