# FuelCast dataset technical audit

## Scope and method

Read-only audit of the three original Parquet files in `data/raw/fuel_consumption/fuelcast/`. No Parquet file, README, or source metadata was modified. PyArrow `26.0.1` read all three files. The project virtual environment's launcher could not start because its configured base Python executable is unavailable; the existing PyArrow package files were imported through a compatible Python 3.11.9 interpreter. No packages were installed and the virtual environment was not changed.

Feature meanings/units are taken from the preserved dataset README. A README unit typo/conflict is reported rather than silently corrected. Missing percentage treats both Parquet nulls and floating NaNs as missing; NaNs are also included in the non-finite numeric count. Numeric descriptive statistics use finite, non-null values only; standard deviation is sample standard deviation (`ddof=1`), and median is the exact Arrow 0.5 quantile.

Generated outputs: `fuelcast_schema.csv`, `fuelcast_missing_values.csv`, `fuelcast_statistics.csv`, and `fuelcast_vessel_comparison.csv`.

## File readability, size, row/column counts, and schema

| File | Size (MB, decimal) | Rows | Columns | Row groups | Read | Duplicate column names |
|---|---:|---:|---:|---:|---|---:|
| `CPS_Poseidon.parquet` | 10.860847 | 105422 | 65 | 1 | Yes | 0 |
| `CPS_Triton.parquet` | 3.154132 | 25351 | 62 | 1 | Yes | 0 |
| `OSS_Ceto.parquet` | 3.479421 | 43213 | 46 | 1 | Yes | 0 |

### CPS_Poseidon.parquet

Columns and PyArrow types:

`Consumer_Boiler1_FuelType` (large_string); `Consumer_Boiler1_MomentaryFuel` (double); `Consumer_Boiler2_FuelType` (large_string); `Consumer_Boiler2_MomentaryFuel` (double); `Consumer_GeneratorEngine1_FuelType` (large_string); `Consumer_GeneratorEngine1_MomentaryFuel` (double); `Consumer_GeneratorEngine1_RotationSpeed` (double); `Consumer_GeneratorEngine1_ShaftPower` (double); `Consumer_GeneratorEngine2_FuelType` (large_string); `Consumer_GeneratorEngine2_MomentaryFuel` (double); `Consumer_GeneratorEngine2_RotationSpeed` (double); `Consumer_GeneratorEngine2_ShaftPower` (double); `Consumer_GeneratorEngine3_FuelType` (large_string); `Consumer_GeneratorEngine3_MomentaryFuel` (double); `Consumer_GeneratorEngine3_RotationSpeed` (double); `Consumer_GeneratorEngine3_ShaftPower` (double); `Consumer_GeneratorEngine4_FuelType` (large_string); `Consumer_GeneratorEngine4_MomentaryFuel` (double); `Consumer_GeneratorEngine4_RotationSpeed` (double); `Consumer_GeneratorEngine4_ShaftPower` (double); `Consumer_GeneratorEngine5_FuelType` (large_string); `Consumer_GeneratorEngine5_MomentaryFuel` (double); `Consumer_GeneratorEngine5_RotationSpeed` (double); `Consumer_GeneratorEngine5_ShaftPower` (double); `Consumer_Total_MomentaryFuel` (double); `Consumer_Total_ShaftPower` (double); `Environment_SeaFloorDepth` (double); `Propeller_Port_RotationSpeed` (double); `Propeller_Port_ShaftPower` (double); `Propeller_Port_ShaftTorque` (double); `Propeller_Starboard_RotationSpeed` (double); `Propeller_Starboard_ShaftPower` (double); `Propeller_Starboard_ShaftTorque` (double); `Propeller_Total_ShaftPower` (double); `Ship_Bearing` (double); `Ship_Heading` (double); `Ship_SpeedOverGround` (double); `Ship_SpeedThroughWater` (double); `Weather_DiffuseRadiation` (double); `Weather_DirectNormalIrradiance` (double); `Weather_DirectRadiation` (double); `Weather_OceanCurrentDirection` (double); `Weather_OceanCurrentVelocity` (double); `Weather_Precipitation` (double); `Weather_RelativeHumidity2M` (double); `Weather_ShortwaveRadiation` (double); `Weather_SunshineDuration` (double); `Weather_SurfacePressure` (double); `Weather_SwellWaveDirection` (double); `Weather_SwellWaveHeight` (double); `Weather_SwellWavePeakPeriod` (double); `Weather_SwellWavePeriod` (double); `Weather_Temperature2M` (double); `Weather_WaveDirection` (double); `Weather_WaveHeight` (double); `Weather_WavePeriod` (double); `Weather_WeatherCode` (double); `Weather_WindDirection10M` (double); `Weather_WindGusts10M` (double); `Weather_WindSpeed10M` (double); `Weather_WindWaveDirection` (double); `Weather_WindWaveHeight` (double); `Weather_WindWavePeakPeriod` (double); `Weather_WindWavePeriod` (double); `index` (int64)


### CPS_Triton.parquet

Columns and PyArrow types:

`Consumer_Boiler_FuelType` (large_string); `Consumer_Boiler_MomentaryFuel` (double); `Consumer_GeneratorEngine1_FuelType` (large_string); `Consumer_GeneratorEngine1_MomentaryFuel` (double); `Consumer_GeneratorEngine1_ShaftPower` (double); `Consumer_GeneratorEngine2_FuelType` (large_string); `Consumer_GeneratorEngine2_MomentaryFuel` (double); `Consumer_GeneratorEngine2_ShaftPower` (double); `Consumer_MainEnginePort_FuelType` (large_string); `Consumer_MainEnginePort_MomentaryFuel` (double); `Consumer_MainEnginePort_RotationSpeed` (double); `Consumer_MainEnginePort_ShaftPower` (double); `Consumer_MainEngineStarboard_FuelType` (large_string); `Consumer_MainEngineStarboard_MomentaryFuel` (double); `Consumer_MainEngineStarboard_RotationSpeed` (double); `Consumer_MainEngineStarboard_ShaftPower` (double); `Consumer_Total_MomentaryFuel` (double); `Consumer_Total_ShaftPower` (double); `Environment_SeaFloorDepth` (double); `Propeller_Port_RotationSpeed` (double); `Propeller_Port_ShaftPower` (double); `Propeller_Port_ShaftTorque` (double); `Propeller_Starboard_RotationSpeed` (double); `Propeller_Starboard_ShaftPower` (double); `Propeller_Starboard_ShaftTorque` (double); `Propeller_Total_ShaftPower` (double); `Ship_AirTemperature` (double); `Ship_AnemometerWindDirection` (double); `Ship_AnemometerWindSpeed` (double); `Ship_Bearing` (double); `Ship_DraftAft` (double); `Ship_DraftFore` (double); `Ship_Heading` (double); `Ship_SpeedOverGround` (double); `Ship_SpeedThroughWater` (double); `Weather_DiffuseRadiation` (double); `Weather_DirectNormalIrradiance` (double); `Weather_DirectRadiation` (double); `Weather_OceanCurrentDirection` (double); `Weather_OceanCurrentVelocity` (double); `Weather_Precipitation` (double); `Weather_RelativeHumidity2M` (double); `Weather_ShortwaveRadiation` (double); `Weather_SunshineDuration` (double); `Weather_SurfacePressure` (double); `Weather_SwellWaveDirection` (double); `Weather_SwellWaveHeight` (double); `Weather_SwellWavePeakPeriod` (double); `Weather_SwellWavePeriod` (double); `Weather_Temperature2M` (double); `Weather_WaveDirection` (double); `Weather_WaveHeight` (double); `Weather_WavePeriod` (double); `Weather_WeatherCode` (double); `Weather_WindDirection10M` (double); `Weather_WindGusts10M` (double); `Weather_WindSpeed10M` (double); `Weather_WindWaveDirection` (double); `Weather_WindWaveHeight` (double); `Weather_WindWavePeakPeriod` (double); `Weather_WindWavePeriod` (double); `index` (int64)


### OSS_Ceto.parquet

Columns and PyArrow types:

`Consumer_DeckSupply_FuelType` (large_string); `Consumer_DeckSupply_MomentaryFuel` (double); `Consumer_EngineRoom1_FuelType` (large_string); `Consumer_EngineRoom1_MomentaryFuel` (double); `Consumer_EngineRoom1_RotationSpeed` (double); `Consumer_EngineRoom1_ShaftPower` (double); `Consumer_EngineRoom2_FuelType` (large_string); `Consumer_EngineRoom2_MomentaryFuel` (double); `Consumer_EngineRoom2_RotationSpeed` (double); `Consumer_EngineRoom2_ShaftPower` (double); `Consumer_Incinerator_FuelType` (large_string); `Consumer_Incinerator_MomentaryFuel` (double); `Consumer_Total_MomentaryFuel` (double); `Consumer_Total_ShaftPower` (double); `Environment_SeaFloorDepth` (double); `Ship_Bearing` (double); `Ship_DraftAft` (double); `Ship_DraftFore` (double); `Ship_SpeedOverGround` (double); `Weather_DiffuseRadiation` (double); `Weather_DirectNormalIrradiance` (double); `Weather_DirectRadiation` (double); `Weather_OceanCurrentDirection` (double); `Weather_OceanCurrentVelocity` (double); `Weather_Precipitation` (double); `Weather_RelativeHumidity2M` (double); `Weather_ShortwaveRadiation` (double); `Weather_SunshineDuration` (double); `Weather_SurfacePressure` (double); `Weather_SwellWaveDirection` (double); `Weather_SwellWaveHeight` (double); `Weather_SwellWavePeakPeriod` (double); `Weather_SwellWavePeriod` (double); `Weather_Temperature2M` (double); `Weather_WaveDirection` (double); `Weather_WaveHeight` (double); `Weather_WavePeriod` (double); `Weather_WeatherCode` (double); `Weather_WindDirection10M` (double); `Weather_WindGusts10M` (double); `Weather_WindSpeed10M` (double); `Weather_WindWaveDirection` (double); `Weather_WindWaveHeight` (double); `Weather_WindWavePeakPeriod` (double); `Weather_WindWavePeriod` (double); `index` (int64)


Exact schema comparison: schemas identical across all three files = **false**. 32 exact column names are shared by all files, out of 92 distinct names in their union. Names and types are in `fuelcast_schema.csv`; vessel-specific names are also in the comparison CSV.

## Time information and sampling

No calendar timestamp/date-time column was found by Arrow data type or timestamp/date/time-style field name. Each file has an `index` (`int64`), which the README describes as a five-minute timestamp equivalent starting at 0. Thus the results below are index-derived, not absolute calendar dates. Calendar earliest/latest timestamps and real-world date coverage cannot be supplied from these files.

| Vessel | First/last non-null index in file order | Index min–max | Implied span | Expected | Observed positive index gaps | Missing index positions | Rows with null index | Duplicate index values | Irregular gaps | File order non-monotone steps |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| CPS_Poseidon | 0 / 105421 | 0–105421 | 366 days, 1:05:00 | 5 min/index step (README) | 5 min × 105421 | 0 | 0 | 0 | 0 | 0 |
| CPS_Triton | 0 / 25346 | 0–25346 | 88 days, 0:10:00 | 5 min/index step (README) | 5 min × 25346 | 0 | 4 | 0 | 0 | 0 |
| OSS_Ceto | 0 / 43204 | 0–43204 | 150 days, 0:20:00 | 5 min/index step (README) | 5 min × 43204 | 0 | 8 | 0 | 0 | 0 |

Observed intervals are differences between sorted unique non-null index values multiplied by the README interval of five minutes. A gap larger than one index step indicates missing index positions; null index rows and duplicate index values are reported separately. All observed non-null steps are five minutes, with no gaps or duplicate index values. This does not establish missing wall-clock timestamps because no calendar timestamp exists. See `fuelcast_vessel_comparison.csv` for exact values.

## Missing data and data quality

| Vessel | Missing cells (%) | Duplicate full rows beyond first copy | Constant non-missing columns | All-missing columns | Numeric columns with non-finite values |
|---|---:|---:|---|---|---|
| CPS_Poseidon | 1.632005 | 0 | None | None | `Environment_SeaFloorDepth` (2273) |
| CPS_Triton | 0.548365 | 0 | `Consumer_Boiler_FuelType`=HVO 30, `Consumer_GeneratorEngine1_FuelType`=HVO 30, `Consumer_GeneratorEngine2_FuelType`=HVO 30, `Consumer_MainEnginePort_FuelType`=HVO 30, `Consumer_MainEngineStarboard_FuelType`=HVO 30, `Ship_SpeedThroughWater`=0.51444 | None | `Environment_SeaFloorDepth` (10) |
| OSS_Ceto | 4.758934 | 0 | `Consumer_DeckSupply_FuelType`=DM, `Consumer_EngineRoom1_FuelType`=DM, `Consumer_EngineRoom2_FuelType`=DM, `Consumer_Incinerator_FuelType`=DM | `Weather_SwellWavePeakPeriod`, `Weather_WindWavePeakPeriod` | `Environment_SeaFloorDepth` (9) |

Per-column null/NaN counts and percentages are in `fuelcast_missing_values.csv`. Numeric minimum, maximum, mean, median, sample standard deviation, finite count, missing count, non-finite count, zero count, and negative count are in `fuelcast_statistics.csv`. Non-finite values and negative values are flagged only; no values were removed or changed.

Notable verified quality findings:

- `Environment_SeaFloorDepth` contains NaNs in all three files: 2,273 in Poseidon, 10 in Triton, and 9 in Ceto. These are counted as both missing and non-finite.
- Triton and Ceto have 4 and 8 rows, respectively, with a null `index`; the remaining non-null index sequences are continuous.
- Poseidon's three starboard propeller measurements each have 20,170 missing values (19.133%); its corresponding port propeller measurements each have 3,916 missing values (3.715%).
- Triton's `Weather_SwellWavePeakPeriod` and `Weather_WindWavePeakPeriod` each have 3,699 missing values (14.591%). Ceto's same two fields are entirely missing.
- `Ship_SpeedThroughWater` in Triton is constant at 0.514444 m/s wherever present (10 missing rows). This warrants source/sensor validation; it has not been treated as invalid or altered.
- Poseidon's minimum `Ship_Heading` is approximately 9.18e-41 degrees, effectively near zero but unusually small; verify source precision/encoding. No threshold-based correction was applied.

## Fuel target: `Consumer_Total_MomentaryFuel`

The preserved README names `Consumer_Total_MomentaryFuel` as the prediction target and explicitly documents its unit as **kg/s** (“measured fuel consumption of all consumers together”). This is a documented source claim; independently validating calibration/measurement provenance is outside this file-level audit.

| Vessel | Type | Finite n | Missing | Min | Max | Mean | Median | Sample std. dev. | Zero | Negative | Non-finite |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CPS_Poseidon | double | 105422 | 0 | 0 | 2.39159616 | 0.782055215 | 0.675905382 | 0.446528887 | 27 | 0 | 0 |
| CPS_Triton | double | 25351 | 0 | 0 | 0.351613298 | 0.176421734 | 0.200448263 | 0.0649133306 | 20 | 0 | 0 |
| OSS_Ceto | double | 43213 | 0 | 0 | 0.749981337 | 0.187658546 | 0.175317546 | 0.104251493 | 27 | 0 | 0 |

Negative or non-finite rates would be suspicious and should be investigated; zero rates may be legitimate depending on operating state. Maximum-rate plausibility cannot be certified without engine/consumer capacity, calibration bounds, and the precise measurement semantics. The measured target is a rate, not an already-integrated fuel mass.

## Requested operational and environmental features

Availability is matched case-insensitively to reveal capitalization variants; the actual source column name is shown. Statistics are over finite numeric values. Units are reported only where documented in the README. The README spells `Weather_WindSpeed10m` as `m/2`; the stored Parquet spelling is capitalized `...10M`. The unit is therefore left unresolved, not corrected to m/s.

| Vessel | Requested feature | Actual column | Type | Missing % | Min | Max | Mean | README unit/status |
|---|---|---|---|---:|---:|---:|---:|---|
| CPS_Poseidon | `Ship_SpeedOverGround` | `Ship_SpeedOverGround` | double | 2.157045 | 0 | 12.0997332 | 4.92043736 | m/s |
| CPS_Poseidon | `Ship_SpeedThroughWater` | `Ship_SpeedThroughWater` | double | 2.157045 | 0 | 12.3981113 | 5.06927523 | m/s |
| CPS_Poseidon | `Ship_Heading` | `Ship_Heading` | double | 2.157045 | 9.18340949e-41 | 359.839996 | 184.99197 | degrees |
| CPS_Poseidon | `Ship_DraftAft` | Absent | — | — | — | — | — | To be verified |
| CPS_Poseidon | `Ship_DraftFore` | Absent | — | — | — | — | — | To be verified |
| CPS_Poseidon | `Consumer_Total_ShaftPower` | `Consumer_Total_ShaftPower` | double | 0.000000 | 0 | 41805833.3 | 12932854.2 | W |
| CPS_Poseidon | `Weather_WindSpeed10m` | `Weather_WindSpeed10M` | double | 0.171691 | 0 | 16.98 | 3.73164405 | m/2 (README literal; unresolved discrepancy) |
| CPS_Poseidon | `Weather_WaveHeight` | `Weather_WaveHeight` | double | 0.171691 | 0.02 | 4.48 | 0.719562797 | m |
| CPS_Poseidon | `Weather_WavePeriod` | `Weather_WavePeriod` | double | 0.171691 | 1.5 | 16.7 | 5.28868031 | s |
| CPS_Poseidon | `Weather_OceanCurrentVelocity` | `Weather_OceanCurrentVelocity` | double | 0.171691 | 0 | 2.14 | 0.26450881 | m/s |
| CPS_Poseidon | `Environment_SeaFloorDepth` | `Environment_SeaFloorDepth` | double | 2.156096 | 5.6243098 | 347.327052 | 127.576715 | m |
| CPS_Triton | `Ship_SpeedOverGround` | `Ship_SpeedOverGround` | double | 0.039446 | 0 | 8.96161448 | 5.21347323 | m/s |
| CPS_Triton | `Ship_SpeedThroughWater` | `Ship_SpeedThroughWater` | double | 0.039446 | 0.514444 | 0.514444 | 0.514444 | m/s |
| CPS_Triton | `Ship_Heading` | `Ship_Heading` | double | 0.039446 | 0 | 359 | 172.296369 | degrees |
| CPS_Triton | `Ship_DraftAft` | `Ship_DraftAft` | double | 0.039446 | 3.4936 | 4.79 | 4.03248475 | m |
| CPS_Triton | `Ship_DraftFore` | `Ship_DraftFore` | double | 0.039446 | 4.6184 | 7 | 6.31426912 | m |
| CPS_Triton | `Consumer_Total_ShaftPower` | `Consumer_Total_ShaftPower` | double | 0.000000 | 0 | 5592040 | 2292181.11 | W |
| CPS_Triton | `Weather_WindSpeed10m` | `Weather_WindSpeed10M` | double | 0.149895 | 0.1 | 22 | 6.16393553 | m/2 (README literal; unresolved discrepancy) |
| CPS_Triton | `Weather_WaveHeight` | `Weather_WaveHeight` | double | 0.149895 | 0.02 | 5.7 | 0.947705922 | m |
| CPS_Triton | `Weather_WavePeriod` | `Weather_WavePeriod` | double | 0.149895 | 1.55 | 14.55 | 6.77037491 | s |
| CPS_Triton | `Weather_OceanCurrentVelocity` | `Weather_OceanCurrentVelocity` | double | 0.149895 | 0 | 0.9 | 0.139256113 | m/s |
| CPS_Triton | `Environment_SeaFloorDepth` | `Environment_SeaFloorDepth` | double | 0.039446 | 4.99901804 | 342.898569 | 82.809861 | m |
| OSS_Ceto | `Ship_SpeedOverGround` | `Ship_SpeedOverGround` | double | 0.020827 | 0 | 7.93273327 | 0.842344948 | m/s |
| OSS_Ceto | `Ship_SpeedThroughWater` | Absent | — | — | — | — | — | To be verified |
| OSS_Ceto | `Ship_Heading` | Absent | — | — | — | — | — | To be verified |
| OSS_Ceto | `Ship_DraftAft` | `Ship_DraftAft` | double | 0.020827 | 1.75381384 | 8.39116707 | 7.28839492 | m |
| OSS_Ceto | `Ship_DraftFore` | `Ship_DraftFore` | double | 0.020827 | 3.52140269 | 8.44670773 | 7.70157097 | m |
| OSS_Ceto | `Consumer_Total_ShaftPower` | `Consumer_Total_ShaftPower` | double | 0.000000 | 0 | 14577400 | 2607313.66 | W |
| OSS_Ceto | `Weather_WindSpeed10m` | `Weather_WindSpeed10M` | double | 0.148104 | 0 | 15.71 | 3.76664303 | m/2 (README literal; unresolved discrepancy) |
| OSS_Ceto | `Weather_WaveHeight` | `Weather_WaveHeight` | double | 0.148104 | 0.02 | 3.82 | 0.835511136 | m |
| OSS_Ceto | `Weather_WavePeriod` | `Weather_WavePeriod` | double | 0.148104 | 2.25 | 13.9 | 6.65336103 | s |
| OSS_Ceto | `Weather_OceanCurrentVelocity` | `Weather_OceanCurrentVelocity` | double | 0.148104 | 0 | 1.91 | 0.365357482 | m/s |
| OSS_Ceto | `Environment_SeaFloorDepth` | `Environment_SeaFloorDepth` | double | 0.020827 | 5.9478921 | 300.125047 | 94.2531767 | m |

## Additional potentially useful fields

Other observed fields include `Ship_Bearing`; per-consumer fuel type and momentary-fuel columns; per-engine shaft power and rotation speed; `Propeller_Total_ShaftPower`, port/starboard propeller power, rotation speed and torque; `Environment_SeaFloorDepth`; and weather fields for temperature, humidity, pressure, precipitation, wind, waves, swell, radiation, sunshine, and ocean-current direction/velocity. Availability and exact types are recorded in the schema CSV; field definitions and units should follow the source README and be verified against its exact capitalization.

## Cross-vessel comparison

See `fuelcast_vessel_comparison.csv` for row/column counts, index-derived coverage, sampling, missing-cell percentages, target status, requested feature availability, schema compatibility, and file hashes. Schema differences include vessel-specific consumers and missing navigation/draft fields; the three files are **not schema-identical**. Exact per-vessel columns and types are listed above and in `fuelcast_schema.csv`.

## ML suitability assessment (no model trained)

- The target exists as a numeric measurement in all three files and is documented in kg/s, so it is a plausible prediction target for research after validation. The feature's real-world measurement/calibration bounds remain unknown.
- The README-listed environmental/navigation inputs are plausible predictors, and the files include power, propulsion, draft, weather, wave, and current information. Missingness, actual timing, and availability at the intended prediction horizon must be considered.
- Row counts support a chronological experimental split in principle, particularly per vessel. The index offers ordering and implied cadence but no calendar dates, so no calendar-based season/route coverage or drift assessment is possible from these files alone.
- Potential leakage: per-consumer `Consumer_*_MomentaryFuel` fields may directly compose the total target and should not be used as predictors for this target without a strict use-case justification. `Consumer_Total_ShaftPower` and propulsion fields may be contemporaneous measurements; availability timing must be checked for the intended forecast horizon. Exclude the target itself and consider excluding `index` as a predictor unless its role is explicitly justified.
- Analyze vessels separately at first because schemas, installed consumers, and available draft/navigation features differ. Any pooled or cross-vessel model needs an explicit common feature set and vessel/domain evaluation.
- These observations do not establish production readiness or generalization to other vessels, routes, operating regimes, fuels, or future conditions. No production-suitability claim is made.

## Unresolved issues and limitations

- No calendar timestamp column is present; only the README-described integer `index` is available for approximate time ordering.
- The README unit for wind speed is literally `m/2`; its intended unit is To be verified against the dataset source. Do not silently interpret it as m/s.
- Physical limits and calibration/measurement metadata for fuel and power are not included in the inspected source documentation.
- Schema compatibility is incomplete; see per-vessel schema. The source consumer names represent different installed equipment.
- No rows or values were cleaned, imputed, transformed, or removed. No model was trained.
