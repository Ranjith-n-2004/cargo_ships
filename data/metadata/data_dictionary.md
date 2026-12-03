# Data dictionary

This dictionary distinguishes confirmed source column names from expected
field descriptions. Raw files were not edited.

## FuelCast

The following exact column names and units are documented in the preserved
FuelCast README. Parquet schema inspection is still required because PyArrow
was unavailable in the runtime used for this audit.

| Source column | Description | Unit | Name status |
|---|---|---|---|
| `Ship_SpeedOverGround` | Vessel speed over ground | m/s | Documented source column |
| `Ship_SpeedThroughWater` | Vessel speed through water | m/s | Documented source column |
| `Ship_Heading` | Vessel heading | degrees | Documented source column |
| `Ship_DraftAft` | Aft draft | metres | Documented source column |
| `Ship_DraftFore` | Forward draft | metres | Documented source column |
| `Consumer_Total_ShaftPower` | Total consumer shaft power | watts | Documented source column |
| `Weather_WindSpeed10m` | Wind speed at 10 m | m/s | Documented source column |
| `Weather_WaveHeight` | Significant wave height | metres | Documented source column |
| `Weather_WavePeriod` | Wave period | seconds | Documented source column |
| `Weather_OceanCurrentVelocity` | Ocean-current velocity | m/s | Documented source column |
| `Consumer_Total_MomentaryFuel` | Total momentary fuel consumption; target | kg/s | Documented source column |

The user-provided unit for `Weather_WindSpeed10m` is m/s. The original README
table appears to show `m/2` for that row; resolve this source-documentation
discrepancy before treating the unit as independently validated. The README
describes the data interval as five minutes and uses an `index` as a
timestamp-equivalent; no timestamp interpretation should be inferred without
further validation.

## EU MRV 2024

The workbook sheets `2024 Full ERs` and `2024 Partial ERs` were verified.
Column headers were not inspected, so the items below are expected
descriptions, not confirmed source column names. Confirm exact labels and units
against the workbook before analysis.

| Expected description | Unit | Name status |
|---|---|---|
| IMO number | To be verified | Expected description |
| Vessel name | To be verified | Expected description |
| Ship type | To be verified | Expected description |
| Reporting period | To be verified | Expected description |
| Total fuel consumption | To be verified | Expected description |
| Total CO2 emissions | To be verified | Expected description |
| Total CO2-equivalent emissions | To be verified | Expected description |
| Distance travelled | To be verified | Expected description |
| Time at sea | To be verified | Expected description |
| Fuel consumption per distance | To be verified | Expected description |
| Emissions per transport work | To be verified | Expected description |

## Vessel specifications

Exact CSV column names below were checked against the CSV header. The source
README documents `length_m` and `beam_m` as metres and `engine_power_kw` as
kilowatts. Units for similarly named fields without a unit suffix are not
assumed.

| Expected description | Source column(s) | Unit | Notes |
|---|---|---|---|
| IMO number | `imo` | Identifier | Read as text |
| Vessel name | `ship_name` | To be verified | |
| MMSI | `mmsi` | Identifier | Read as text |
| Ship type | `ship_type` | To be verified | Source labels may vary |
| Flag | `flag` | To be verified | |
| Gross tonnage | `gross_tonnage` | To be verified | |
| Deadweight | `deadweight` | To be verified | |
| Year built | `year_built` | year | |
| Length | `length_m`, `length` | metres for `length_m`; otherwise To be verified | |
| Beam | `beam_m`, `beam` | metres for `beam_m`; otherwise To be verified | |
| Engine power, if available | `engine_power_kw` | kW | Column exists; source README reports it as empty in this release |

## UN/LOCODE

The three requested CSV files were sampled and their first records contain
data, not a header row. The listed items below are expected descriptions only;
the exact column-to-description mapping and units require source
documentation/schema validation. The first sampled record indicates a
12-field positional format; do not promote it to a header.

| Expected description | Unit | Name status |
|---|---|---|
| Country code | To be verified | Expected description |
| Location code | To be verified | Expected description |
| Location name | To be verified | Expected description |
| Function | To be verified | Expected description |
| Coordinates | To be verified | Expected description |
| Subdivision code | To be verified | Expected description |

## Other sources

No column dictionary is available for future AIS data or absent weather, ocean,
and fuel-reference datasets. Their field names and units are To be verified if
such data is later collected.
