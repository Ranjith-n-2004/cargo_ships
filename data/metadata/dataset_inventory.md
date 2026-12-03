# Dataset inventory and audit

## Scope and preservation

This inventory records the dataset payloads, accompanying source documentation,
and known duplicate dataset copies found in the workspace. All payload files
were moved or renamed only; their contents were not cleaned, converted,
repacked, merged, or rewritten. No file was deleted, no data was downloaded,
and no application or ML code was changed. Original and current paths are
recorded in `dataset_inventory.csv`.

All paths in the CSV are relative to the project root. Sizes are decimal MB
(bytes divided by 1,000,000). `To be verified` marks details that were not
substantiated by the files available during the audit.

## Available datasets and intended use

| Dataset | Available content | Use |
|---|---|---|
| FuelCast | Three Parquet files for Poseidon, Triton, and Ceto, plus the original README and source metadata | High-frequency operational and environmental observations for fuel-consumption analysis. `Consumer_Total_MomentaryFuel` is documented as the target in kg/s. |
| EU MRV 2024 | One Excel workbook with `2024 Full ERs` and `2024 Partial ERs` sheets | Annual aggregated vessel fuel consumption, emissions, and operational-performance analysis. Exact workbook columns and units still need validation. |
| Vessel specifications | Vessel master CSV and original README | Vessel identity and characteristics; exact observed header is retained and documented in `data_dictionary.md`. |
| UN/LOCODE | Three separate CSV parts plus additional release representations and subdivision files | Port and transport-location reference information. The original CSV parts remain separate and retain their no-header format. |
| IMO guideline | MEPC.391(81) PDF | Reference for life-cycle GHG intensity of marine fuels and emission-factor interpretation. PDF page count and metadata were not inspected. |

### Operational versus annual and reference data

- **Operational data:** FuelCast contains high-frequency ship operational and
  environmental observations. Its README describes a five-minute index-based
  interval; exact Parquet schema and row counts remain unverified.
- **Annual emissions data:** EU MRV 2024 is an annual emissions/performance
  workbook. It contains two expected sheets, but its headers and units still
  need inspection.
- **Reference information:** Vessel specifications provide vessel master
  attributes; UN/LOCODE provides port/location reference records; the IMO
  guideline provides fuel/emission-pathway reference material.
- **Missing operational data:** No AIS, standalone weather, ocean-condition,
  or fuel-reference dataset was found in the corresponding raw folders.

## Dataset relationships and limitations

- Vessel specifications and EU MRV may be related by IMO number, after
  validating that both sources use compatible identifiers and coverage.
- FuelCast files contain vessel-specific operational observations, but the
  inspected README does not establish a joinable IMO/MMSI key for these files.
  Do not assume a direct vessel-master or MRV join.
- UN/LOCODE is identified by country code plus location code; exact field
  positions and code semantics still require source documentation.
- AIS can describe vessel movement when collected and may relate through MMSI
  and, where available, IMO number. Neither AIS data nor a verified mapping is
  currently available.
- IMO emission guidelines relate emission factors to fuel type and emission
  pathway. Applying them requires a validated fuel classification and
  compatible accounting boundary; the guideline PDF was not parsed in this
  audit.
- These datasets differ in temporal grain, identifiers, coverage, definitions,
  and units. Do not assume that all datasets can be joined directly or that
  similarly named measures are equivalent.

## Validation and unresolved issues

- **FuelCast:** Files, extensions, sizes, and SHA-256 were audited. The
  original README documents the target and fields; Parquet schemas, row counts,
  and columns were not verified because PyArrow is unavailable in the usable
  Python runtime. The archived virtual environment's interpreter could not be
  launched because its configured base Python executable is unavailable.
- **EU MRV:** Both sheet names and workbook XML dimensions were inspected.
  The workbook headers and source publisher/license still need validation.
- **Vessel CSV:** Header and sample records were inspected. The original README
  is preserved. No license file existed in the original source; license is
  To be verified. The added `LICENSE` file is a status note, not a license.
- **UN/LOCODE:** Each part was sampled. The CSV parts have no header row and
  were not modified. The exact column mapping, source release, and license are
  To be verified. Other existing release formats were preserved separately in
  `source_documentation/`.
- **IMO PDF:** PDF signature and extension were checked. Page count, PDF
  metadata, and text were not inspected because PyPDF/PyMuPDF are unavailable.
- **Licensing:** FuelCast's original README declares
  `CC-BY-NC-ND-4.0`; its license terms should be verified before redistribution.
  Exact license terms for the other datasets are To be verified.
- **Other datasets:** `data/raw/weather/`, `data/raw/ocean/`,
  `data/raw/fuel_reference/`, and `data/raw/vessels/` were empty at inspection.
  These are not evidence of datasets. The AIS folder was empty and now contains
  a placeholder README only. No processed datasets were present.
- **Libraries:** PyArrow, openpyxl, pypdf, PyPDF2, and PyMuPDF were unavailable
  in the Python runtime that could be launched. No packages were installed.

## File-level audit findings

- The three FuelCast `.parquet` files, the EU MRV `.xlsx`, vessel `.csv`, and
  UN/LOCODE `.csv` extensions match their expected names. The IMO PDF begins
  with a valid `%PDF-` signature. Format-level validation was not possible for
  Parquet without PyArrow.
- Exact duplicate files were identified by SHA-256 and were **not deleted**.
  Nine files under `myenv/release/` are byte-for-byte copies of the matching
  files under the original `data/release/` tree. The canonical `data/release/`
  files were moved into the organized raw port tree; copies in `myenv/release/`
  remain untouched inside the Python environment.
- Duplicate hashes (SHA-256):

  | Duplicate filename | SHA-256 |
  |---|---|
  | `SubdivisionCodes.csv` | `3ec327f6b3294817375d00ae75234434dc62684c428ca953e08e1d778fefcb11` |
  | `UNLOCODE CodeListPart1.csv` | `a578f1caa76850f0d46ff7dab71bed53be84f8a0b0b3b6157e7de6d169ba37f2` |
  | `UNLOCODE CodeListPart2.csv` | `b63c997fd42acfffbc8b3d8dd4ad6d97182dd8a0f123f6fa29bad41219b68dcc` |
  | `UNLOCODE CodeListPart3.csv` | `65898aef20602d63b5394af4ebb2ddb1f0d0ad2ee0841c07040046b111a9371d` |
  | `SubdivisionCodes.txt` | `89c203e993b0c59efbcc9e58ff1715d6a8296766f3c6e6fb71ece5cee4ff21ae` |
  | `UNLOCODE CodeList.txt` | `7143a82dc327ddd8ee9720437412d4c20095556bcd1ed20bdc80728ae7aaf28a` |
  | `UNLOCODE Codelist.xml` | `d74eebb86be7dcae53106775d756cd1da0d78a58407aa5b9cb0e82c1a1f96287` |
  | `UNLOCODE CodeList.mdb` | `4df8fcf3b15bf3c897d57db24baf7a16dc8809bae676d670e13622d34d189d33` |
  | `UNLOCODE.ttl` | `8ab8a5d263a838c4f1ea15619f1c13435b330dcee8a7b07b3a4d60553a71d0da` |
- No suspicious suffix-based duplicate names (for example, `copy`, `(1)`, or
  numbered variants) were found among the audited dataset files. The nine
  duplicate copies have the same basenames as the canonical files and are
  located under the unexpected `myenv/release/` path.
- No other exact duplicates were found among the audited dataset payloads.
  Similar names and cache metadata are not treated as duplicate payloads
  without matching hashes.
- Empty directories found before organization: `data/processed`,
  `data/sample`, `data/raw/ais`, `data/raw/fuel_reference`,
  `data/raw/ocean`, `data/raw/ports`, `data/raw/vessels`, and
  `data/raw/weather`. AIS is now a documented placeholder; `data/processed`
  now has category subdirectories but no files. The empty weather, ocean, fuel
  reference, vessel, and sample directories remain empty.
- Original FuelCast and vessel README files are preserved. No original LICENSE
  files were found. Added LICENSE notes state the available license status and
  do not replace or claim to reproduce source terms.
- The pre-existing `reports/dataset_inventory.csv` was not overwritten; it
  contains a high-level source list, not a file-level inventory.

## Missing datasets

No AIS, separate weather, ocean-condition, or fuel-reference payloads were
present. No Barcelona AIS data was downloaded. No processed datasets were
present before or after organization. Whether additional datasets were
intended is To be verified.

## Original dataset layout (before moves)

```text
MEPC.391(81).pdf
data/
├── processed/                         [empty]
├── raw/
│   ├── ais/                            [empty]
│   ├── emissions/
│   │   └── 2024-v254-28102026-EU MRV Publication of information.xlsx
│   ├── fuel_consumption/
│   │   ├── CPS_Poseidon.parquet
│   │   ├── CPS_Triton.parquet
│   │   ├── OSS_Ceto.parquet
│   │   ├── README.md
│   │   ├── .gitattributes
│   │   └── .cache/                     [Hugging Face metadata]
│   ├── fuel_reference/                 [empty]
│   ├── ocean/                          [empty]
│   ├── ports/                          [empty]
│   ├── vessels/                        [empty]
│   └── weather/                        [empty]
├── release/
│   ├── UNLOCODE CodeList.mdb
│   ├── UNLOCODE.ttl
│   ├── csv/
│   │   ├── SubdivisionCodes.csv
│   │   └── UNLOCODE CodeListPart1.csv
│   │       UNLOCODE CodeListPart2.csv
│   │       UNLOCODE CodeListPart3.csv
│   └── txt/
│       ├── SubdivisionCodes.txt
│       ├── UNLOCODE CodeList.txt
│       └── UNLOCODE Codelist.xml
└── vessels-main/
    ├── README.md
    └── data/vessels.csv
```

The identical `myenv/release/` duplicate copies are outside the managed
`data/` tree and remain unchanged.

## Organized dataset layout (after moves)

```text
data/
├── metadata/
│   ├── data_dictionary.md
│   ├── data_sources.csv
│   ├── dataset_inventory.csv
│   └── dataset_inventory.md
├── processed/
│   ├── ais/
│   ├── emission_factors/
│   ├── emissions/
│   ├── fuel_consumption/
│   ├── ports/
│   └── vessel_specifications/
└── raw/
    ├── ais/README.md
    ├── emission_factors/imo/MEPC.391_81.pdf
    ├── emissions/eu_mrv/2024/EU_MRV_2024.xlsx
    ├── fuel_consumption/fuelcast/
    │   ├── CPS_Poseidon.parquet
    │   ├── CPS_Triton.parquet
    │   ├── OSS_Ceto.parquet
    │   ├── README.md
    │   ├── LICENSE
    │   └── source_documentation/
    ├── other/
    ├── ports/unlocode/
    │   ├── UNLOCODE_CodeListPart1.csv
    │   ├── UNLOCODE_CodeListPart2.csv
    │   ├── UNLOCODE_CodeListPart3.csv
    │   └── source_documentation/
    └── vessel_specifications/vessels/
        ├── vessels.csv
        ├── README.md
        └── LICENSE
```

The raw dataset files are unchanged. The processed category directories are
empty and reserved for future derived data.
