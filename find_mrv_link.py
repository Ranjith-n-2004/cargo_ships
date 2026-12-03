
from playwright.sync_api import sync_playwright

URL = "https://mrv.emsa.europa.eu/#public/emission-report"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_timeout(20000)

    print("\nPAGE URL:")
    print(page.url)

    print("\nPAGE TITLE:")
    print(page.title())

    print("\nVISIBLE PAGE TEXT:")
    print(page.locator("body").inner_text()[:12000])

    print("\nALL LINKS:")
    for link in page.locator("a").evaluate_all("""
        elements => elements.map(a => ({
            text: a.innerText.trim(),
            url: a.href
        }))
    """):
        if link["text"] or link["url"]:
            print(link)

    print("\nIFRAMES:")
    for frame in page.frames:
        print(frame.url)

    input("\nReview the output, then press ENTER to close the browser...")
    browser.close()
