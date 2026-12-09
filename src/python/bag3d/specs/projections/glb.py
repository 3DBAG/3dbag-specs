"""GLB EXT_structural_metadata projection."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from bag3d.specs.resources import load_resource


@dataclass(frozen=True)
class MetadataProperty:
    property: str
    component_type: str
    shape: str
    encoding: str | None
    no_data: int | float | str | bool | None
    null_encoding: str | None


@dataclass(frozen=True)
class GlbProjection:
    class_name: str
    properties: Mapping[str, MetadataProperty]


def load_glb_projection() -> GlbProjection:
    manifest = load_resource("attribute-specification.json")
    data = load_resource(manifest["projections"]["glb"])
    return GlbProjection(
        data["class"],
        MappingProxyType(
            {
                name: MetadataProperty(
                    prop.get("property", name),
                    prop["componentType"],
                    prop.get("shape", "scalar"),
                    prop.get("encoding"),
                    prop.get("noData"),
                    prop.get("nullEncoding"),
                )
                for name, prop in data["properties"].items()
            }
        ),
    )
