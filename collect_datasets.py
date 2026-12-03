
from pathlib import Path
import csv

# Get the project folder
BASE_DIR = Path(__file__).resolve().parent

# Create required project folders
folders = [
    "data/raw/fuel_consumption",
    "data/raw/emissions",
    "data/raw/ais",
    "data/raw/weather",
    "data/raw/ocean",
    "data/raw/fuel_reference",
    "data/raw/vessels",
    "data/raw/ports",
    "data/processed",
    "data/sample",
    "models",
    "notebooks",
    "reports",
    "results"
]

for folder in folders:
    path = BASE_DIR / folder
    path.mkdir(parents=True, exist_ok=True)
    print("Created:", path)

# Create dataset inventory
datasets = [
    ["FuelCast", "Fuel consumption", "Hugging Face"],
    ["EU MRV", "Emissions", "EMSA"],
    ["AIS", "Vessel movement", "NOAA"],
    ["ERA5", "Weather", "Copernicus"],
    ["Copernicus Marine", "Ocean conditions", "Copernicus"],
    ["IMO Fuel Factors", "Emission factors", "IMO"],
    ["Marine Fuel Prices", "Fuel prices", "IMO"],
    ["Ship Particulars", "Vessel specifications", "IMO"],
    ["Port Data", "Port information", "NGA"]
]

inventory = BASE_DIR / "reports" / "dataset_inventory.csv"

with open(inventory, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Dataset", "Category", "Source"])
    writer.writerows(datasets)

print("\nProject folders created successfully!")
print("Inventory saved at:", inventory)


from huggingface_hub import snapshot_download

# Destination folder
fuelcast_folder = BASE_DIR / "data" / "raw" / "fuel_consumption"

print("\nStarting FuelCast dataset download...")

try:
    downloaded_path = snapshot_download(
        repo_id="krohnedigital/FuelCast",
        repo_type="dataset",
        local_dir=str(fuelcast_folder)
    )

    print("\nFuelCast downloaded successfully!")
    print("Location:", downloaded_path)

except Exception as error:
    print("\nDownload failed.")
    print("Error:", error)


