import os
import time
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

PORTAL_URL = "https://vbgramgrep.dord.gov.in/VBGRAMG/dynamic_work_details.aspx?payload=wHBHw9sGpU9dCeVb7CbCWlfJBfn7hig7XU8FC4UGwpQkRJwBX8A2K_hhzrq_zsG0eO6xzFzCVY34AjhzXNRJ57dvlAcIzfow8LszqaNcaIpYKJmMKeQak45zXOvP3dSsYi_iyJkphCBfRIKgEjNV06uUiFmJfMGoqYtmZu1Y1bnTdHVAeouK6dnaZhZH9OZl"

# भारतीय समय (IST) के अनुसार फ़ाइल का नाम
ist = timezone(timedelta(hours=5, minutes=30))
today_str = datetime.now(ist).strftime("%d-%m-%Y_%H-%M")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    page.goto(PORTAL_URL, timeout=60000)

    # 1. District: UDAIPUR चुनना
    page.locator("select").nth(1).select_option(label="UDAIPUR")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 2. Block: Semaari चुनना
    page.locator("select").nth(2).select_option(label="Semaari")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    # 3. Submit दबाना
    page.get_by_role("button", name="Submit").click()
    page.wait_for_load_state("networkidle")
    time.sleep(3)

    # 4. Download In Excel बटन दबाना
    with page.expect_download(timeout=60000) as download_info:
        page.locator("input[value='Download In Excel'], button:has-text('Download In Excel'), a:has-text('Download In Excel')").first.click()

    download = download_info.value
    ext = os.path.splitext(download.suggested_filename)[1] or ".xls"
    filename = f"VBGRAMG_R6_12_Semaari_{today_str}{ext}"
    download.save_as(filename)
    print(f"Downloaded: {filename}")
    browser.close()
