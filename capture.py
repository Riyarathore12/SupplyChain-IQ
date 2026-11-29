
from playwright.sync_api import sync_playwright
from pathlib import Path
import re

folder = Path("screenshots")
folder.mkdir(exist_ok=True)

dataset = Path("DataCoSupplyChainDataset.csv").resolve()

with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=True,
        args=["--no-sandbox"]
    )

    page = browser.new_page(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=1
    )

    page.goto(
        "http://127.0.0.1:8501",
        timeout=120000,
        wait_until="domcontentloaded"
    )

    page.wait_for_timeout(15000)

    uploader = page.locator('input[type="file"]')

    if uploader.count() > 0:

        if not dataset.exists():
            raise FileNotFoundError(str(dataset))

        print("Uploading dataset...")

        uploader.first.set_input_files(
            str(dataset),
            timeout=120000
        )

    else:
        print("No uploader detected. Checking dashboard...")

    try:
        page.wait_for_selector(
            '[data-testid="stPlotlyChart"]',
            timeout=180000
        )

    except Exception:
        page.screenshot(
            path="/content/dashboard_debug.png"
        )

        print(page.locator("body").inner_text()[:3000])
        browser.close()
        raise RuntimeError("Dashboard charts not loaded")

    page.wait_for_timeout(5000)

    page.screenshot(
        path="screenshots/01_Executive_Overview.png",
        full_page=True
    )

    print("Overview captured")

    tabs = page.get_by_role("tab")

    if tabs.count() > 0:

        for i in range(tabs.count()):

            name = tabs.nth(i).inner_text()
            safe = re.sub(r"[^a-zA-Z0-9]+", "_", name)

            tabs.nth(i).click()
            page.wait_for_timeout(5000)

            page.screenshot(
                path=f"screenshots/{i+2:02d}_{safe}.png",
                full_page=True
            )

            print("Captured:", name)

    else:

        radios = page.locator(
            '[data-testid="stSidebar"] '
            '[data-testid="stRadio"] label'
        )

        for i in range(radios.count()):

            name = radios.nth(i).inner_text()
            safe = re.sub(r"[^a-zA-Z0-9]+", "_", name)

            radios.nth(i).click()
            page.wait_for_timeout(5000)

            page.screenshot(
                path=f"screenshots/{i+2:02d}_{safe}.png",
                full_page=True
            )

            print("Captured:", name)

    browser.close()

print("Screenshot capture completed!")
