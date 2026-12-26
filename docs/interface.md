# iTop presentation, menus and portal branding for 3.2 and 3.3

Validate each model against the [matching schema](quickstart.md). These
single-file examples should pass XSD validation. Their class names, assets,
queries and permissions must be checked separately in the assembled system.

## Define an index and display a field

Put SQL index columns in `properties/indexes/index/attributes` in index order.
Put visible fields under `presentation`. The `rank` of an item controls
its requested display order independently of column order.

[Test case](../tests/use_cases/3.2/valid/indexes-and-presentation.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2">
    <classes>
        <class id="ExamplePresentation" _delta="define">
            <properties>
                <indexes>
                    <index id="name_idx">
                        <attributes>
                            <attribute id="name"/>
                        </attributes>
                    </index>
                </indexes>
            </properties>
            <presentation>
                <details>
                    <items>
                        <item id="name"><rank>10</rank></item>
                    </items>
                </details>
                <search>
                    <items>
                        <item id="name"><rank>10</rank></item>
                    </items>
                </search>
                <list>
                    <items>
                        <item id="name"><rank>10</rank></item>
                    </items>
                </list>
            </presentation>
        </class>
    </classes>
</itop_design>
```

The example relies on a field named `name` for the index, details form,
search and result list. Supply that field before compiling the class.
A nested presentation item can contain `rank` followed by another `items`
group where the section uses `presentationItems`. A flat list cannot.
Validation creates no index and does not check field existence.

## Group search, creation and OQL menus

Use a concrete `xsi:type` because `MenuNode` is abstract. Each menu needs
an id. Here `parent` identifies a group and the child ranks order its entries.

[Test case](../tests/use_cases/3.3/valid/menu-types.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <menus>
        <menu id="ExampleGroup" xsi:type="MenuGroup" _delta="define">
            <rank>20</rank>
            <style>
                <decoration_classes>fas fa-flask</decoration_classes>
            </style>
        </menu>
        <menu id="ExampleSearch" xsi:type="SearchMenuNode" _delta="define">
            <rank>10</rank>
            <parent>ExampleGroup</parent>
            <class>ExampleObject</class>
        </menu>
        <menu id="ExampleNew" xsi:type="NewObjectMenuNode" _delta="define">
            <rank>20</rank>
            <parent>ExampleGroup</parent>
            <class>ExampleObject</class>
        </menu>
        <menu id="ExampleQuery" xsi:type="OQLMenuNode" _delta="define">
            <rank>30</rank>
            <parent>ExampleGroup</parent>
            <oql>SELECT ExampleObject WHERE status = "active"</oql>
            <do_search>1</do_search>
            <auto_reload>fast</auto_reload>
        </menu>
    </menus>
</itop_design>
```

Expect four structurally valid entries. `OQLMenuNode` accepts `none`,
`standard` or `fast` for `auto_reload`. Its `do_search` flag is `0` or `1`.
Check query syntax and visibility for each profile in iTop. For dashboards,
`DashboardMenuNode` supports a definition with cells and typed dashlets.
The [full 3.3 fixture](../tests/fixtures/3.3/datamodel.must-validate.xml)
includes dashboard layouts and other menu variants. Omit `template_file`
in new 3.3 template menus as explained in [known issues](known-issues.md).

## Select a portal module design

A `portals/portal` entry describes an entry point with settings such as
URL, handler and profile lists. A `module_designs/module_design` supplies
module configuration. For an installed `itop-portal` use the lowercase
type `portal`. It derives from `moduleDesignNode` and requires an id.

[Test case](../tests/use_cases/3.3/valid/portal-module-design.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <module_designs>
        <module_design id="itop-portal" xsi:type="portal" _delta="must_exist"/>
    </module_designs>
</itop_design>
```

This patch targets a module without changing its contents. It does not
test module installation. Some brick types in the
[portal reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:portal_xml#bricks)
contain PHP namespace separators that fail the XML QName check.
See the [rejected example](known-issues.md).

## Add a field to a portal list

Assume the portal already has a `UserRequest` class configuration with
a `default` list, and its `status` field is missing from that list. To
add the field without replacing the other entries, target the existing
nodes and define just the new item.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <module_designs>
        <module_design id="itop-portal" xsi:type="portal" _delta="must_exist">
            <classes>
                <class id="UserRequest" _delta="must_exist">
                    <lists>
                        <list id="default" _delta="must_exist">
                            <items>
                                <item id="status" _delta="define"><rank>30</rank></item>
                            </items>
                        </list>
                    </lists>
                </class>
            </classes>
        </module_design>
    </module_designs>
</itop_design>
```

Both schema versions accept this structure with their matching root
version. Check the actual list id and existing items before merging.
The [portal reference](https://www.itophub.io/wiki/page?id=3_2_0:customization:portal_xml)
describes `default` as the fallback for a class list. Check the result
in the portal with a profile that can see the related objects.

## Set logos and favicons

Supply a path as text or a single `fileref` with a required `ref`.
In this example `custom-favicon` refers to `files/file/@id` in the merged
model. The file's `name` may be different. The path is relative to the
modules root. See the [iTop files reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:xml_reference#files).

```xml
<itop_design version="3.2">
    <branding>
        <login_logo _delta="define">example-module/images/logo.svg</login_logo>
        <main_favicon _delta="define">
            <fileref ref="custom-favicon"/>
        </main_favicon>
    </branding>
</itop_design>
```

Compare [all image slots](../tests/use_cases/3.2/valid/branding-image-paths.xml)
and [multiple references](../tests/use_cases/3.2/invalid/branding-multiple-filerefs.xml),
which fail when placed in a single logo. The mixed-content declaration
also accepts empty logos or a path alongside a reference. Choose one
source and verify the referenced id, path and image in iTop.

## Import SCSS for one theme or all themes

Put per-theme imports under `themes/theme` and shared imports under
`themes_common`. Give every import an id, even without `xsi:type`.
Keep the path in the text content. The `variables` and `utilities` types
derive from `alteredIdString`.

[Test case](../tests/use_cases/3.3/valid/typed-theme-imports.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <branding>
        <themes>
            <theme id="example">
                <imports>
                    <import id="palette" xsi:type="variables" _delta="define">example/colors.scss</import>
                    <import id="mixins" xsi:type="utilities" _delta="define">example/mixins.scss</import>
                </imports>
            </theme>
        </themes>
        <themes_common>
            <imports>
                <import id="palette" xsi:type="variables" _delta="redefine">common/colors.scss</import>
                <import id="mixins" xsi:type="utilities" _delta="merge">common/mixins.scss</import>
            </imports>
        </themes_common>
    </branding>
</itop_design>
```

A [missing import id](../tests/use_cases/3.3/invalid/typed-theme-import-missing-id.xml)
fails. Verify the SCSS compilation and resulting theme with the target assets.
