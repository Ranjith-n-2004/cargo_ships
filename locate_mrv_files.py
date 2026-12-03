
from pathlib import Path
from datetime import datetime

# Places where browser downloads are commonly saved
locations = [
    Path.home() / "Downloads",
    Path.home() / "Desktop",
    Path(__file__).resolve().parent,
]

print("\nSearching for EU MRV downloaded files...\n")

found = []

for folder in locations:
    if not folder.exists():
        continue

    for file in folder.rglob("*"):
        if not file.is_file():
            continue

        name = file.name.lower()

        # Find likely MRV files and spreadsheet/archive downloads
        if (
            "mrv" in name
            or file.suffix.lower() in [".xlsx", ".xls", ".csv", ".zip"]
        ):
            try:
                modified = datetime.fromtimestamp(
                    file.stat().st_mtime
                ).strftime("%d-%m-%Y %H:%M")

                found.append(file)

                print("File:", file.name)
                print("Location:", file)
                print("Modified:", modified)
                print("-" * 60)

            except OSError:
                pass

if not found:
    print("No matching files found in the searched folders.")

print("\nSearch completed.")
