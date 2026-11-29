
from playwright.sync_api import sync_playwright
from pathlib import Path
import re

folder = Path("screenshots")
folder.mkdir(exist_ok=True)

dataset = Path("DataCoSupplyChainDataset.csv").resolve()

assert dataset.exists(), "Dataset not found"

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
        timeout=120000
    )

    page.locator('input[type="file"]').first.set_input_files(
        str(dataset),
        timeout=120000
    )

    page.wait_for_selector(
        '[data-testid="stPlotlyChart"]',
        timeout=180000
    )

    page.wait_for_timeout(5000)

    page.screenshot(
        path="screenshots/01_Executive_Overview.png",
        full_page=True
    )

    tabs = page.get_by_role("tab")
    radios = page.locator(
        '[data-testid="stSidebar"] [role="radio"]'
    )

    controls = tabs if tabs.count() else radios

    names = controls.all_text_contents()

    for i in range(len(names)):

        name = names[i].strip() or f"Section_{i+1}"
        safe = re.sub(r"[^a-zA-Z0-9]+", "_", name)

        try:
            controls.nth(i).click(timeout=10000)
            page.wait_for_timeout(5000)

            page.screenshot(
                path=f"screenshots/{i+2:02d}_{safe}.png",
                full_page=True
            )

            print("Captured:", name)

        except Exception as e:
            print("Skipped:", name, str(e))

    browser.close()

print("Screenshot capture completed!")
