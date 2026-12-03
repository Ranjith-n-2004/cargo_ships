
from pathlib import Path
from playwright.sync_api import sync_playwright

# Project folder
BASE_DIR = Path(__file__).resolve().parent

# Destination for the original EU MRV dataset
SAVE_FOLDER = BASE_DIR / "data" / "raw" / "emissions"
SAVE_FOLDER.mkdir(parents=True, exist_ok=True)

PORTAL_URL = "https://mrv.emsa.europa.eu/#public/emission-report"

print("Opening the official EU MRV portal...")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page(accept_downloads=True)

    page.goto(PORTAL_URL, wait_until="domcontentloaded")

    print("\nEU MRV portal opened.")
    print("Find the public downloadable dataset on the webpage.")
    print("Click its Excel / XLSX download option.")
    print("\nWaiting for your download...")

    try:
        with page.expect_download(timeout=180000) as download_event:
            input(
                "\nAfter the page loads, click the dataset download option. "
                "Press ENTER here when ready..."
            )

        download = download_event.value

        filename = download.suggested_filename
        destination = SAVE_FOLDER / filename

        download.save_as(str(destination))

        print("\nEU MRV dataset downloaded successfully!")
        print("Saved location:", destination)

    except Exception as error:
        print("\nDownload was not detected.")
        print("Error:", error)
        print("You can try again or download the file manually.")

    finally:
        browser.close()
