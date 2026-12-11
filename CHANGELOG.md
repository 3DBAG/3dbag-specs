# Changelog

## Unreleased

- Renamed `b3_woningtypering` to `b3_gebouwpositie`. Residential buildings use `vrijstaand`, `twee-onder-een-kap`, `hoek` or `tussen` to describe their position.
- Added `b3_aantal_vbo` for the number of residential BAG units linked to the building. Values greater than one identify buildings with multiple dwellings.


## Changes in attributes since specs version 2025.09.03 (previous release)

78 attributes in total: 60 kept, 12 added, 6 renamed. No attribute was removed without a replacement.

#### Added attributes (12)

| Group | Attributes |
| --- | --- |
| Overbouw / underpass | `b3_bevat_overbouw`, `b3_overbouw_betrouwbaarheidsscore`, `b3_overbouw_hoogtebron`, `b3_overbouw_is_doorgang` |
| AHN6 point cloud | `b3_mutatie_ahn5_ahn6`, `b3_nodata_fractie_ahn6`, `b3_nodata_radius_ahn6`, `b3_puntdichtheid_ahn6` |
| Elevation / height | `b3_h_gebouw` |
| Other | `b3_op_bag_lijnstuk`, `b3_woningtypering`, `fid` |

### Renamed attributes(6)

Elevation attributes were renamed from `h` (height) to `z` (NAP elevation):

`b3_h_50p` → `b3_z_dak_50p`, `b3_h_70p` → `b3_z_dak_70p`, `b3_h_max` → `b3_z_max`,
`b3_h_min` → `b3_z_dak_min`, `b3_h_nok` → `b3_z_nok`, `b3_h_maaiveld` → `b3_z_maaiveld`.


### Other catalogue changes

- `b3_pw_selectie_reden` enum value `_LATEST_BUT_OUTDATED` renamed to `_LATEST`
  (the `b3_kwaliteitsindicator` description references it and was updated too).
- Nullability was corrected for a handful of attributes.
- Descriptions were updated throughout, e.g. `b3_azimut` now documents LoD 2.2 and the
  CityJSON/GeoPackage availability.
- `b3_pand_deel_id` was only reordered (still present, still `int`/identifier).


