# Schema releases

`schemas.json` is the canonical registry for schema versions:

- `latest` identifies the version referenced by `/itop_design.xsd`.
- `supported` lists stable versioned public schemas.
- `development` lists schemas that are maintained but not yet stable.

## Release checklist

1. Move the release version from `development` to `supported` in
   `schemas.json`.
2. Set `latest` to the newest released iTop version.
3. Update `/itop_design.xsd` so its schema version and `xs:include` target the
   configured latest release.
4. Regenerate distributions using the [Windows commands](../AGENTS.md).
5. Update the supported-version links in [README](../README.md), the
   [version matrix](versions.md), [examples](quickstart.md) and
   [Context7 configuration](../context7.json).
6. Run the [full suite](testing.md). Review every input alongside its
   generated output. The distribution tests compare bytes for every
   registered version. The manual combine workflow checks the Git diff.
7. Check the moving alias and each pinned path with matching XML before
   considering the release ready. A green build does not publish a release.

The stable paths `/itop_design.xsd` and `/<version>/itop_design.xsd` are a
public compatibility contract. Never move or remove them as part of routine
cleanup.
