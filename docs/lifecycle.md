# iTop lifecycle, methods and events in 3.2 and 3.3

## Connect a stimulus, a transition and a method

Validate this [model](quickstart.md) as a structural example. In the merged
class, `properties/fields_semantic/state_attribute` must identify an enum
whose values cover the states. See the [styled status field](../tests/use_cases/3.3/valid/enum-with-style.xml).
Provide the referenced fields, method implementations and access rights
before testing the workflow in iTop.

[Test case](../tests/use_cases/3.2/valid/lifecycle-and-method.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="ExampleLifecycle" _delta="define">
            <lifecycle>
                <stimuli>
                    <stimulus id="ev_close" xsi:type="StimulusUserAction"/>
                </stimuli>
                <states>
                    <state id="new">
                        <transitions>
                            <transition id="ev_close">
                                <target>closed</target>
                            </transition>
                        </transitions>
                    </state>
                    <state id="closed"/>
                </states>
            </lifecycle>
            <methods>
                <method id="GetDisplayLabel">
                    <static>false</static>
                    <access>public</access>
                    <type>Overload-cmdbAbstractObject</type>
                    <code><![CDATA[return $this->Get('name');]]></code>
                </method>
            </methods>
        </class>
    </classes>
</itop_design>
```

Expect XSD success. `ev_close` identifies the user stimulus and the transition
from `new` to `closed`. Use `StimulusInternal` for a programmatic stimulus.
A method is declared separately under `methods`. The fixture's PHP body
illustrates CDATA. It does not attach that method to the transition.
Method `access` accepts `public`, `protected` or `private`. Use the method
type and PHP signature appropriate to your implementation.

## Run an action and set a field flag

Assume `ExampleLifecycle`, `ev_close`, both states and a `closed_at` field
exist. Apply this patch to the existing transition.

```xml
<itop_design version="3.3" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <classes>
        <class id="ExampleLifecycle" _delta="must_exist">
            <lifecycle>
                <states>
                    <state id="new" _delta="must_exist">
                        <transitions>
                            <transition id="ev_close" _delta="must_exist">
                                <actions>
                                    <action id="stamp" _delta="define">
                                        <verb>SetCurrentDate</verb>
                                        <params><param xsi:type="string">closed_at</param></params>
                                    </action>
                                </actions>
                            </transition>
                        </transitions>
                    </state>
                    <state id="closed" _delta="must_exist">
                        <flags><attribute id="closed_at"><read_only/></attribute></flags>
                    </state>
                </states>
            </lifecycle>
        </class>
    </classes>
</itop_design>
```

Expect schema success. A state flag describes the field in that state.
Transition flags apply to the change. Transition actions accept an optional
`id` and delta metadata. Give actions stable ids for later patches.
Compare [anonymous actions](../tests/use_cases/3.3/valid/transition-actions-optional-id.xml)
and an [invalid action attribute](../tests/use_cases/3.3/invalid/transition-action-unknown-attribute.xml).
The XSD cannot execute a verb, type-check PHP or prove that a state is reachable.

## Describe an event payload

Use top-level `events` to declare event metadata, including source identifiers
and named payload entries. A global listener belongs under `event_listeners`.
Class subscriptions live under `classes/class/event_listeners`.

[Test case](../tests/use_cases/3.3/valid/event-definition.xml)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<itop_design version="3.3">
    <events>
        <event id="EXAMPLE_EVENT" _delta="define">
            <name>Example event</name>
            <description>An anonymized event contract.</description>
            <sources>
                <source id="ExampleObject">ExampleObject</source>
            </sources>
            <replaces>ExampleObject::LegacyHook</replaces>
            <event_data>
                <event_datum id="object">
                    <description>The affected object</description>
                    <type>DBObject</type>
                </event_datum>
                <event_datum id="is_new">
                    <description>Whether the object is new</description>
                    <type>boolean</type>
                </event_datum>
            </event_data>
        </event>
    </events>
</itop_design>
```

Expect a valid contract containing two payload descriptions. There is no
dispatch or callback invocation during validation. Verify actual sources and
listener behavior in the target installation using the
[iTop XML reference](https://www.itophub.io/wiki/page?id=3_3_0:customization:xml_reference).

## Subscribe to a built-in event

The global listener's `event` field uses a fixed enumeration. Declaring
`EXAMPLE_EVENT` above does not add it to that enumeration. This example
uses an accepted built-in event and assumes an existing callback.

```xml
<itop_design version="3.3">
    <event_listeners>
        <event_listener id="InventoryAudit" _delta="define">
            <event>EVENT_DB_AFTER_WRITE</event>
            <rank>20</rank>
            <callback>OnInventoryWrite</callback>
        </event_listener>
    </event_listeners>
</itop_design>
```

Expect validation success. Replacing the event with `EXAMPLE_EVENT`
fails the enumeration check. A successful check cannot verify that
`OnInventoryWrite` is callable.
