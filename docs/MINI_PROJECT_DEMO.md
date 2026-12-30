# Green Fleet mini-project demonstration

Use the startup instructions in the root README. The local frontend is at http://127.0.0.1:3000/ when started on port 3000. Sign in or register. Keep backend/.env private and exclude it from your submission.

## 1. Run the trained model

Open Fuel Prediction and choose **Run fuel evaluation**. No manual entry of the 28 input features is needed. Django loads the saved QPSO-tuned XGBoost model and predicts instantaneous fuel use on the chronological test set. The target column is used only for scoring. The table includes one measured and predicted example for each research vessel.

| Chronological test | Records | MAE kg/s | RMSE kg/s | R² |
|---|---:|---:|---:|---:|
| All vessels | 26,087 | 0.02954 | 0.05601 | 0.99003 |
| CPS_Poseidon | 15,810 | 0.03663 | 0.06977 | 0.98046 |
| CPS_Triton | 3,800 | 0.01581 | 0.02024 | 0.87731 |
| OSS_Ceto | 6,477 | 0.02030 | 0.02265 | 0.95887 |

MAE is the mean absolute error. RMSE gives larger errors more weight. R² describes the variation explained on this test set. It is not a percentage of fuel saved. These results cover cruise and offshore support data. Future cargo voyages lack validated shaft power and aligned environmental measurements.

Keep these files in their original locations when transferring the project.

- data/Phase_6_ML_Dataset_Preparation/Cell_35_Chronological_Data_Splits/Test.parquet
- data/Phase_7_XGBoost_Model_Development/XGBoost_QPSO_FullData_Model.json
- data/Phase_7_XGBoost_Model_Development/Operational_XGBoost_QPSO_Deployment_Metadata.json

The comparison report is data/Phase_7_XGBoost_Model_Development/XGBoost_QPSO_Final_Test_Report.json. Keep the Phase 8 and 9 research files and notebooks for the optimization demo too.

## 2. Enter an illustrative voyage

Use fresh IDs or reuse saved records. The following invented inputs are for classroom arithmetic only. The distance is hypothetical and provides no navigation guidance.

| Screen | Example inputs |
|---|---|
| Vessel Management | TEST001, Demo Mariner, General Cargo, deadweight 30000 t, capacity 20000 t, draft 9 m, length 160 m, breadth 25 m, service speed 14 kn, VLSFO, SFOC 180 g/kWh, base rate 900 kg/h, auxiliary rate 60 kg/h, Active |
| Cargo Management | CGTEST01, Steel coils, 1250 t, 700 m³, Port Everglades to Nassau, delivery 10 March 2027, allowable draft 10 m |
| Voyage Management | VOY01, select Demo Mariner and CGTEST01, same ports, departure 8 March 2027 10:00 UTC, deadline 9 March 2027 12:00 UTC |
| Add Segment | Port Everglades to Nassau, 140 nautical miles, 14 knots. Save the voyage. |
| Fuel Prediction | Under Voyage estimate select VOY01. Enter illustrative price 80 INR/kg and emissions factor 3 kg CO2/kg. |

Check the arithmetic aloud. Travel takes 140 / 14 = 10 hours. Constant fuel use gives (900 + 60) × 10 = 9,600 kg. At the assumed price and factor the results are INR 768,000 and 28,800 kg CO2. These values exclude weather, load changes and time in port. The calculator does not write accounting records. The model evaluation above is independent of this calculation.

## 3. Show the optimization experiment

Open **Research Demo (Simulated)**. Run MO-QPSO with population 12, 10 iterations and seed 20261208. Inspect the Pareto points, six voyage assignments and run provenance. Compare with QIEA or NSGA-II at the same settings. A Pareto solution cannot improve one objective without worsening another among the alternatives evaluated. The benchmark uses five synthetic vessels and six synthetic voyages, independently of VOY01. One run cannot establish algorithm superiority.

## Presentation checklist

- Slide 15 can show Django REST Framework, React, TypeScript, Vite and XGBoost with 121,730 training rows, 26,085 validation rows and 26,087 test rows.
- Replace the sign-in screenshot on slide 17 with the saved voyage and the accounting screenshot on slide 19 with the evaluation and simulated Pareto results.
- On slides 20 and 22 distinguish the measured test errors from unmeasured real-world fuel savings. Keep operational route generation, cargo-specific ML validation and live fleet recommendations as future work.
