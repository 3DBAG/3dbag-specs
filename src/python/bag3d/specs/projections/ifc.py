"""Per-LoD IFC attribute projections."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from bag3d.specs.resources import load_resource


@dataclass(frozen=True)
class IfcProperty:
    value_type: str


@dataclass(frozen=True)
class IfcPropertySet:
    applies_to: str
    native: bool
    attributes: Mapping[str, IfcProperty]


@dataclass(frozen=True)
class IfcLod:
    lod: str
    city_object_type: str
    elements: tuple[str, ...]


@dataclass(frozen=True)
class IfcProjection:
    schema: str | None
    view_definition: str | None
    projected_crs: str | None
    lods: tuple[IfcLod, ...]
    property_sets: Mapping[str, IfcPropertySet]


def load_ifc_projection() -> IfcProjection:
    data = load_resource("projections/ifc.json")
    return IfcProjection(
        data.get("schema"),
        data.get("viewDefinition"),
        data.get("projectedCRS"),
        tuple(
            IfcLod(
                entry["lod"],
                entry["cityObjectType"],
                tuple(entry["elements"]),
            )
            for entry in data["lods"]
        ),
        MappingProxyType(
            {
                name: IfcPropertySet(
                    entry["appliesTo"],
                    entry.get("native", False),
                    MappingProxyType(
                        {
                            prop_name: IfcProperty(prop["valueType"])
                            for prop_name, prop in entry["attributes"].items()
                        }
                    ),
                )
                for name, entry in data["propertySets"].items()
            }
        ),
    )
