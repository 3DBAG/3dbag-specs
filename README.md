# 3DBAG Specifications

The specifications separate the meaning of 3DBAG attributes from their published
representation. Semantic attributes define logical types, descriptions, units,
precision, enumerations, nullability and array items. Each format projection
selects those attributes and specifies their containers, physical names, storage
types and encodings.

Install the package with `uv add /path/to/3dbag-specs` while developing this
breaking release. The package version is `2026.11.09`; release tags follow the
3DBAG release version. The pipeline migration pins a bundled wheel so it can be
used before a remote release is published.

## Python usage

```python
from bag3d.specs.semantic import load_attributes
from bag3d.specs.projections.cityjson import load_cityjson_projection
from bag3d.specs.projections.geopackage import load_geopackage_projection
from bag3d.specs.projections.ifc import load_ifc_projection
from bag3d.specs.projections.glb import load_glb_projection

attributes = load_attributes()
cityjson = load_cityjson_projection()
identifier = cityjson.objects["Building"]["identificatie"]
assert attributes["identificatie"].nullable is False
assert identifier.property == "identificatie"

geopackage = load_geopackage_projection()
glb = load_glb_projection()
```

Loaders return frozen models with read-only mappings. Use the defining modules
shown above; `bag3d.specs` has no re-exports. This release removes the previous
combined domain model and its physical type conversion helpers.

## Resources and commands

- `resources/attribute-specification.json` is the versioned entry point. Its relative URI references name the semantic catalogue and available projections.
- `resources/semantic/attributes.json` and its `.schema.json` define semantic attributes.
- `resources/projections/{cityjson,gpkg,glb,ifc}.json` and their `.schema.json` define the four format projections.
- `bag3d.specs.resources.resource_file("semantic/attributes.json")` locates a
  packaged resource; paths are relative to the resource root.

The wheel includes the manifest, semantic catalogue, all projections, and their
schemas. The tagged release archive contains the same full resources directory.
No source checkout is needed when loading installed resources.

```sh
uv run validate-specs-json -s resources/semantic/attributes.schema.json -j resources/semantic/attributes.json
uv run validate-specs-json -s resources/projections/gpkg.schema.json -j resources/projections/gpkg.json
uv run validate-specs-bundle resources/attribute-specification.json
uv run sort-specs-json -i resources/projections/gpkg.json -o /tmp/gpkg.json
```

The bundle validator resolves the manifest references, validates every document
schema, then checks cross-file names, storage compatibility, physical-name and
selector uniqueness, structural conflicts, temporal formats and categorical
keys. Sorting recursively sorts object keys and preserves array order.

## GLB projection

Bundle contract 2.0 uses `projections.glb` in the manifest in place of
`projections.ogc3dtiles`. The referenced document has top-level `format: "glb"`,
`class`, and `properties` fields. The same rules apply to standalone GLB and
GLB inside 3D Tiles. Export options select geometry LoDs.

To use different metadata rules for a product, create another manifest in the
bundle and point its `projections.glb` reference at the alternate document.
Both manifests can reference the same catalogue and other projections. The
bundle validator uses `projections/glb.schema.json` for every GLB document
relative to the manifest directory.

Python consumers migrate from
`bag3d.specs.projections.ogc3dtiles.load_ogc3dtiles_projection()` and its
`tilesets` collection to `bag3d.specs.projections.glb.load_glb_projection()`.
The loader resolves the packaged manifest and returns a `GlbProjection` with
`class_name` and `properties`.

## Updating the specification

To add an attribute, add its stable name to the semantic document. Supply `type`,
`description` (Dutch and English), `semanticType`, `source` and boolean `nullable`.
Optional properties are omitted when absent. Array `items` have their own type,
description, semantic type and nullability and may recursively contain arrays.
`precision` applies only to floats and float array items. It specifies decimal
places, rounded half-to-even in float64 before physical narrowing. Temporal
`valueFormat` uses Chrono/strftime and validates input strings; other types may
use descriptive formats. Years remain integers, including invalid calendar
years supplied by the source.

Add the actual input attribute name to the semantic catalogue and each intended
format container. Projection keys refer to that catalogue; attribute renaming is
not supported. Use the projection to choose storage types and supported
encodings. Use the `attribute__` prefix for GeoPackage attribute columns.
Validate the changed JSON against its adjacent schema, run
`uv run validate-specs-bundle resources/attribute-specification.json`, and run
`uv run pytest`. Migration comparisons are one-off checks, not permanent tests.

CityJSON semantic-surface attributes can declare a `lods` list of geometry LoD
strings. The loader exposes it as a tuple, with `None` meaning the attribute
applies at every LoD. On `RoofSurface`, `b3_azimut` and `b3_hellingshoek`
apply only at LoD `2.2`.

The GLB projection includes `b3_val3dity_lod22`. Val3dity arrays use
native CityJSON arrays and native 3D Tiles array properties; GeoPackage stores
arrays as JSON text. GeoPackage describes Tyler's current
`building_multisurface_lod0`, three `buildingpart_solid_lod*` layers, `semantics`
and hierarchy tables. Object and semantic attribute columns use `attribute__`.
Boolean columns can be declared as `BOOLEAN` or `INTEGER`, with values stored
as 0 or 1. Floats are REAL, temporal values TEXT, and arrays are JSON TEXT.
SQLite REAL does not guarantee float32 storage. Addresses are disabled
by the pipeline's exporter options, so there is no address container in this
projection. The schema supports the exporter's `addresses` table when enabled.

The `cjconvert` alpha7 GeoPackage uses an integer `geometry_id` on each feature
layer. BuildingPart rows link to `semantics` on `geometry_id`. Their `geom` can
be SQL NULL when the semantic surfaces represent the entire solid. LoD 0
Building rows carry their footprint in `geom` and have no corresponding
semantic surfaces. The `semantics` table stores nullable integer `solid_ix`,
`shell_ix` and `surface_ix` columns alongside `primitive_ix` to preserve the
original position of each surface.

The former GeoPackage-only derived attributes `b3_dd_id`, `b3_pand_deel_id` and
`labels` stay in the semantic catalogue but are not emitted by the current
exporter. BuildingPart identity and surface assignment are represented by
structural columns and hierarchy tables. Schema mismatches in existing products
are reported by validators; this migration does not change producer output.
OBJ remains geometry-only and has no attribute projection.

IFC4 (DesignTransferView) exports one file per LoD (`0`, `1.2`, `1.3` and
`2.2`). LoD 0 holds an `IfcBuilding` per building with an
`IfcBuildingElementProxy` footprint; LoD 1.2/1.3/2.2 hold an `IfcBuilding` per
building part (`CompositionType` `PARTIAL`) decomposed into `IfcWall`,
`IfcRoof`, `IfcSlab` and, in LoD 2.2, `IfcCovering` elements. Semantic
attributes are `IfcPropertySingleValue` items in the `3DBAG_attributes`
property set attached to each `IfcBuilding`; a native `Pset_BuildingCommon`
property set carries `BuildingID`, `NumberOfStories` and
`YearOfConstruction`. Floats are `IFCREAL`, integers `IFCINTEGER`, booleans
`IFCBOOLEAN`, and strings, dates, datetimes and JSON-text arrays are
`IFCLABEL`. Nullable attributes are omitted.

## License

Licensed under Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE)).
Unless explicitly stated otherwise, contributions are licensed under the same
terms, without additional conditions.
