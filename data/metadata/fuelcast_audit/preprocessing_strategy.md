# FuelCast preprocessing strategy

## 1. Dataset preparation overview

This is a proposed, pre-implementation strategy for the three original FuelCast
files. Keep `CPS_Poseidon`, `CPS_Triton`, and `OSS_Ceto` separate for the first
experiments. Do not alter the original Parquet files; future derived data, if
approved, belongs in a separate processed-data location.

The technical audit successfully read all three files. They contain 105,422
rows and 65 columns (Poseidon), 25,351 rows and 62 columns (Triton), and 43,213
rows and 46 columns (Ceto). Their schemas are not identical. The audit reports
32 column names shared by all three and 92 distinct names across their union.
See `fuelcast_audit_report.md` and the schema/comparison CSVs in this folder for
the full verified schema, missingness, and statistics.

The source README is the primary reference for feature descriptions and units.
It describes a five-minute index-based sequence, but provides no calendar
timestamps. Do not add calendar dates, infer unverified units, or convert the
target to interval fuel mass until the questions in section 9 are resolved.

## 2. Fuel target interpretation

The README calls `Consumer_Total_MomentaryFuel` the measured fuel consumption
of all consumers together, names it as the prediction target, and gives its
unit as kg/s. It does **not** establish whether a stored value is:

- an instantaneous/point sample of flow at a particular time;
- an average flow over the preceding, following, or centered five-minute
  interval; or
- a filtered or otherwise aggregated telemetry value.

“Momentary” suggests a momentary flow rate, but is not sufficient evidence to
choose among these measurement semantics. Confirm the logger/measurement
definition and interval alignment with source documentation or the data
provider. Until then, keep the target as the recorded rate in kg/s; do not
relabel it as five-minute fuel mass.

For a validated interval-average rate `q_i` in kg/s over a complete 300-second
interval, interval fuel mass is `m_i = 300 * q_i` kg. This is valid for that
interval average, subject to confirmation of interval boundaries and that
samples cover the full interval.

If `q_i` is an instantaneous point sample, multiplying by 300 assumes the rate
is constant throughout the interval and is not an exact integration. With
instantaneous endpoint samples and a justified linear-between-samples
assumption, the trapezoidal estimate for adjacent samples is:

`m_i ≈ (300 / 2) * (q_i + q_(i+1))` kg.

That is an approximation, not an exact conversion; it requires valid adjacent
samples exactly 300 seconds apart and careful handling of boundaries and gaps.
A single point sample cannot establish interval fuel mass. Preserve the rate
target unless the measurement semantics and desired prediction target are
explicitly decided.

## 3. Time-index handling

The README documents `index` as an `int64` five-minute timestep index, starting
at 0, with each index acting as a timestamp equivalent. It is not a calendar
timestamp. For valid indices, elapsed relative time can be computed as
`(index_b - index_a) * 300` seconds, provided the documented five-minute cadence
is confirmed for the records being compared. Do not derive a calendar date.

The audit found:

- Poseidon: no null index rows.
- Triton: 4 null index rows.
- Ceto: 8 null index rows.
- For non-null indices, all three sequences are ordered and continuous, with
  five-minute differences and no duplicate index values.

For future derived tables, preserve the source row identity/order and the
original index. Sort rows with valid indices by `index` using a stable sort
before time-dependent operations. Do not fill null indices from neighboring
rows or row number: their time cannot be established from the available
evidence. Retain and report those source records separately, but exclude them
from chronological splits and time-window calculations unless authoritative
source data supplies their index.

If duplicate indices or gaps appear in later data, retain them for diagnosis.
Resolve duplicate-index meaning with the source before choosing a record or
aggregating. For a gap, retain the actual elapsed interval; do not invent
intermediate rows or interpolate across it by default. Segment sequences at
gaps for lags, rolling windows, and rate integration, and do not let a
window/target interval silently cross a gap.

## 4. Missing-value strategy

Never replace missing or non-finite values with zero by default. Keep a
missingness indicator when a field is retained, and fit any statistical
imputation using the training partition only.

| Category | Verified state | Proposed handling |
|---|---|---|
| Missing `index` | 4 rows in Triton; 8 in Ceto; none in Poseidon | Do not impute. Keep for audit/source reconciliation, exclude from time-ordered samples until the true index is established. |
| `Environment_SeaFloorDepth` | NaNs in all three files: 2,273 Poseidon, 10 Triton, 9 Ceto | Retain as a candidate common feature after confirming NaN means unavailable rather than a source-specific sentinel. Prefer a validated spatial/source lookup if supported by source data. If unavailable, use a training-only imputation value plus a missingness flag; compare with complete-case results. Never use zero as a default. |
| Propeller measurements | Poseidon has 20,170 missing rows in each starboard measurement (19.133%) and 3,916 in each port measurement (3.715%). Equipment columns differ by vessel. | Exclude individual propeller columns from the initial common-feature set. For a vessel-specific follow-up, first determine whether missingness means sensor outage, equipment absence, or operating state. Retain with missingness flags and train-only imputation only if justified; do not impute structurally absent equipment fields. |
| Entirely missing peak-period fields | Ceto has 100% missing `Weather_SwellWavePeakPeriod` and `Weather_WindWavePeakPeriod`. | Exclude these fields from Ceto’s model input; do not impute all-missing columns. Keep them in the schema/audit record and revisit only if validated source values become available. |
| Partially missing numerical features | Missingness varies by vessel and feature; see `fuelcast_missing_values.csv`. Triton also has 3,699 missing values (14.591%) in each of `Weather_SwellWavePeakPeriod` and `Weather_WindWavePeakPeriod`. | Preserve original values and distinguish null/NaN from valid zero. Retain a feature when it is available at prediction time and its missingness can be handled without leakage. Use training-only imputation plus a missingness flag, or a separately evaluated complete-case baseline. Check whether missingness reflects operating state before treating it as random. |
| Feature absent from a vessel schema | Examples: Poseidon lacks the two draft fields; Ceto lacks speed-through-water and heading. | Treat as unavailable, not as row-level missingness. Use a common feature subset for comparisons or a vessel-specific model; do not create an imputed column that pretends the sensor/measurement exists. |

Triton’s `Ship_SpeedThroughWater` is constant at 0.514444 m/s wherever present,
with 10 missing rows. Exclude it from Triton’s initial model because a constant
feature has no within-vessel predictive variation, but preserve it in the raw
data and verify whether this is a source/sensor issue before later use.

## 5. Feature selection

Define the prediction contract first: a same-time estimate (“nowcast”) and a
future forecast have different permissible inputs. A field is a candidate only
if it is available at the actual prediction decision time and has a verified
meaning/unit.

The following table covers the requested operational and environmental
features. “Present” is based on the audited Parquet schemas; the wind-speed
field is present under a capitalization variant, but its unit is unresolved.

| Candidate feature | CPS Poseidon | CPS Triton | OSS Ceto | Initial recommendation |
|---|---|---|---|---|
| `Ship_SpeedOverGround` | Present | Present | Present | Common candidate; use only if the speed observation is available at the prediction time. README unit: m/s. |
| `Ship_SpeedThroughWater` | Present | Present, constant at 0.514444 where non-null | Absent | Exclude from common baseline; exclude for Triton pending verification; consider for Poseidon only in a vessel-specific variant. README unit: m/s. |
| `Ship_Heading` | Present | Present | Absent | Exclude from common baseline; vessel-specific candidate if available at prediction time. README unit: degrees. |
| `Ship_DraftAft` | Absent | Present | Present | Vessel-specific candidate only; README unit: m. |
| `Ship_DraftFore` | Absent | Present | Present | Vessel-specific candidate only; README unit: m. |
| `Consumer_Total_ShaftPower` | Present | Present | Present | Conditional candidate, not in the leakage-safe baseline until timing is confirmed; README unit: W. |
| `Weather_WindSpeed10m` | Present as `Weather_WindSpeed10M` | Present as `Weather_WindSpeed10M` | Present as `Weather_WindSpeed10M` | Exclude until its unit is verified. README prints `m/2`; do not assume m/s. |
| `Weather_WaveHeight` | Present | Present | Present | Common candidate if its source availability matches the prediction horizon; README unit: m. |
| `Weather_WavePeriod` | Present | Present | Present | Common candidate if source availability matches; README unit: s. |
| `Weather_OceanCurrentVelocity` | Present | Present | Present | Common candidate if source availability matches; README unit: m/s. |
| `Environment_SeaFloorDepth` | Present; NaNs | Present; NaNs | Present; NaNs | Common candidate with an explicit missing-value strategy; README unit: m. |

The README’s stated input set also includes `Weather_Temperature2M`,
`Weather_WindDirection10M`, `Weather_WaveDirection`, and
`Weather_OceanCurrentDirection`; these are present in all three audited
schemas (case as shown in the Parquet schema). Their README units are
respectively °C and degrees. They are common candidates only when the data
source and timing are suitable for the prediction contract. Weather/reanalysis
values must not be assumed to have been available in real time merely because
they are present in historical records.

Common-feature baseline candidates are `Ship_SpeedOverGround`,
`Weather_Temperature2M`, `Weather_WindDirection10M`, `Weather_WaveHeight`,
`Weather_WaveDirection`, `Weather_WavePeriod`,
`Weather_OceanCurrentVelocity`, `Weather_OceanCurrentDirection`, and
`Environment_SeaFloorDepth`, subject to prediction-time availability and the
missingness/unit checks above. Hold wind speed out until its unit is verified.
Test total shaft power and other contemporaneous machinery/propeller signals
in a separate, explicitly defined nowcast variant.

Potential vessel-specific candidates include the present draft, heading,
speed-through-water, consumer/engine configuration, and propeller fields.
Keep each vessel’s column availability and missingness explicit; do not
silently convert the three schemas into one by dropping arbitrary fields.

## 6. Leakage prevention

- Exclude `Consumer_Total_MomentaryFuel` from all input features; it is the
  target.
- Exclude consumer-specific `Consumer_*_MomentaryFuel` columns from the
  initial predictor set. They are components of the measured total fuel
  consumption and may directly reveal or reconstruct the target.
- `Consumer_Total_ShaftPower`, individual consumer shaft power, and propeller
  power/torque are not proven to be direct mathematical copies of the target,
  but they are likely contemporaneous measurements. Use them only in a
  same-time estimate if available at the operational decision point. For a
  future forecast, use only appropriately lagged values that precede the
  target horizon and are available at prediction time.
- Speed, heading, draft, wind, waves, and currents may also be contemporaneous.
  Their presence in the row does not establish that they were known before
  predicting that row’s target. For a future forecast, align inputs to the
  forecast issue/decision time; do not use realized future weather or
  reanalysis values as if they were forecasts.
- Use `index` to order/split data, not as a default numeric predictor. It is a
  sequence counter, not a calendar or causal feature.
- Build imputers, scalers, encoders, feature selection, and any target
  transformations from training data only. Apply frozen transformations to
  validation/test. Do not compute rolling features across a partition boundary
  using future rows.

## 7. Vessel-specific recommendations

Start with three separate vessel datasets and separate first-experiment models.
This avoids concealing vessel-specific equipment, feature availability, and
data-quality differences. Use the same documented common-feature definition
for comparable baselines; evaluate vessel-specific extensions separately.

| Feature group | Poseidon | Triton | Ceto | Recommendation |
|---|---|---|---|---|
| Core speed / environment | SOG and STW present; heading present | SOG, STW, heading present | SOG present; STW and heading absent | SOG is common. Keep STW/heading vessel-specific; Triton STW is constant and should be excluded pending verification. |
| Draft | Aft/fore draft absent | Aft/fore draft present | Aft/fore draft present | Vessel-specific only; no fabricated Poseidon values. |
| Total shaft power | Present | Present | Present | Common conditional feature; include only in a variant whose prediction timing permits contemporaneous power. |
| Weather, waves, currents | Core wave/current/weather fields present | Core wave/current/weather fields present | Core wave/current/weather fields present | Common candidates subject to source timing and missingness. Wind-speed unit unresolved for all vessels. |
| Propeller / consumer equipment | Vessel-specific engine/propeller columns; starboard propeller fields have substantial missingness | Main-engine and propeller fields present | Different engine-room/consumer fields; two peak-period fields all missing | Exclude equipment-specific fuel-rate fields from predictors; use other machinery fields only in separate, validated variants. |

The source schemas have 32 common names and 92 names in their union, with no
type differences among the shared names. A later pooled experiment could use a
strict common feature set and explicit vessel evaluation, but should not
replace the separate-vessel baseline.

## 8. Train, validation, and test split

Use an initial **chronological 70% / 15% / 15% split per vessel**, based on
ascending valid `index` range (or distinct valid indices), not a random row
split. The percentages are a proposed starting point, not a claim that each
period represents a season, route, or independent operating regime. Inspect
the resulting per-vessel ranges before accepting them. Keep null-index rows
out of these time partitions until reconciled.

Reserve the earliest segment for training, the next for validation, and the
latest for a final test. Assign samples by target time/interval; do not allow
an interval or target horizon to straddle partitions. Choose an embargo at
each boundary at least as long as the prediction horizon. If features use
rolling windows or lag histories that overlap a boundary, purge enough
additional indices to prevent future information or overlapping target
windows from leaking across it. The precise gap depends on the eventual
forecast horizon and feature window; it is not established by the current
audit.

Keep all derived lags/windows within the chronological sequence and account
for actual index gaps. Do not bridge gaps by interpolation for targets or
time-dependent features. Fit all preprocessing steps on the training segment
only; use validation for choices and evaluate the final test once. Do not mix
vessels across these first splits.

## 9. Unresolved questions requiring manual verification

1. Does each `Consumer_Total_MomentaryFuel` value represent an instantaneous
   flow sample, a five-minute interval average, or a filtered measurement?
   What is the interval alignment (start, end, or midpoint) and are flow
   sensors internally averaged?
2. Is the README’s `Weather_WindSpeed10m` unit `m/2` a typographical error?
   Confirm the actual source unit and whether Parquet’s `...10M` name is
   simply capitalization.
3. Why is Triton’s `Ship_SpeedThroughWater` constant at 0.514444 m/s? Is this
   an actual sensor value, a placeholder, or an upstream conversion issue?
4. Do NaNs in `Environment_SeaFloorDepth` mean unavailable spatial matching,
   or another source-specific condition? Are missing propeller values due to
   equipment, sensor outages, or operational state?
5. Are weather and ocean values forecasts available at a real decision time,
   or historical/reanalysis values only? Define what is available for the
   intended prediction horizon.
6. What forecast horizon and operational use case are intended: same-time
   estimate, next-interval forecast, or longer horizon? This determines
   permissible contemporaneous features and target integration.
7. Can source logs or provider documentation reconcile the 12 null index rows?
   Are any calendar timestamps available from the source outside these files?
8. What engineering limits, calibration records, and consumer aggregation
   rules are available to assess fuel/power plausibility and whether the
   consumer-specific fuel rates sum to the target?

## 10. Proposed implementation sequence

1. Preserve and verify the original Parquet files and this source-derived
   schema; write any later work only to a separate processed output.
2. Obtain authoritative answers for target measurement semantics, wind-speed
   unit, Triton STW, and feature availability at prediction time.
3. Define the prediction horizon, target (rate versus interval mass), and
   allowable input-availability contract.
4. For each vessel separately, retain valid index values, reconcile or
   quarantine null-index rows, check ordering/gaps, and define contiguous
   segments without inventing timestamps.
5. Set the initial common feature list; exclude direct fuel-component leakage,
   unresolved wind speed, Triton’s constant STW, structurally absent fields,
   and Ceto’s all-missing peak-period fields from that baseline.
6. Preserve missingness indicators. Decide imputation per feature from
   verified missingness meaning; fit any imputer on training rows only.
7. Create per-vessel chronological train/validation/test boundaries and
   horizon/window-based embargoes before fitting transformations.
8. In a separately approved preprocessing task, generate derived data and
   validation logs, then compare per-vessel baseline and carefully isolated
   feature variants. Do not overwrite or replace raw values.

No preprocessing code, transformed datasets, or models are created by this
strategy document.
