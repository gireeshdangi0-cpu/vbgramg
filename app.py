import os
import time
from datetime import datetime
from flask import Flask, send_file, render_template_string
from playwright.sync_api import sync_playwright

app = Flask(__name__)

PORTAL_URL = "https://vbgramgrep.dord.gov.in/VBGRAMG/dynamic_work_details.aspx?payload=wHBHw9sGpU9dCeVb7CbCWlfJBfn7hig7XU8FC4UGwpQkRJwBX8A2K_hhzrq_zsG0eO6xzFzCVY34AjhzXNRJ57dvlAcIzfow8LszqaNcaIpYKJmMKeQak45zXOvP3dSsYi_iyJkphCBfRIKgEjNV06uUiFmJfMGoqYtmZu1Y1bnTdHVAeouK6dnaZhZH9OZl"

HTML_PAGE = """
<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VB-G Ram G | Report 6.12 Downloader</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f0f4f8; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 35px; border-radius: 14px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); text-align: center; max-width: 420px; width: 90%; }
        h2 { color: #1e3a8a; margin-bottom: 8px; }
        p { color: #475569; font-size: 14px; margin-bottom: 24px; }
        .btn { background: #2563eb; color: white; border: none; padding: 14px 28px; font-size: 16px; font-weight: 600; border-radius: 8px; cursor: pointer; width: 100%; transition: 0.2s; }
        .btn:hover { background: #1d4ed8; }
        .btn:disabled { background: #94a3b8; cursor: not-allowed; }
        #status { margin-top: 18px; font-size: 14px; color: #0f172a; font-weight: 500; display: none; }
    </style>
</head>
<body>
    <div class="card">
        <h2>VB-G Ram G रिपोर्ट 6.12</h2>
        <p>Block: <b>Semaari</b> | District: <b>Udaipur</b><br>वित्तीय वर्ष: <b>2026-2027 (Ongoing)</b></p>
        <button id="dlBtn" class="btn" onclick="startDownload()">📥 Download Excel Report</button>
        <div id="status">⏳ पोर्टल से लाइव डेटा निकाला जा रहा है...<br>(कृपया 15–20 सेकंड प्रतीक्षा करें)</div>
    </div>

    <script>
        function startDownload() {
            const btn = document.getElementById('dlBtn');
            const status = document.getElementById('status');
            btn.disabled = true;
            btn.innerText = "प्रोसेसिंग जारी है...";
            status.style.display = "block";
            window.location.href = "/download";
            setTimeout(() => {
                btn.disabled = false;
                btn.innerText = "📥 Download Excel Report";
                status.innerText = "✅ डाउनलोड शुरू हो गया है! (अपने Downloads फ़ोल्डर में देखें)";
            }, 22000);
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/download")
def download_report():
    today_str = datetime.now().strftime("%d-%m-%Y_%H-%M")
    temp_path = f"/tmp/VBGRAMG_R6_12_Semaari_{today_str}.xls"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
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

        # 4. Download In Excel पर क्लिक करना
        with page.expect_download(timeout=60000) as download_info:
            page.locator("input[value='Download In Excel'], button:has-text('Download In Excel'), a:has-text('Download In Excel')").first.click()

        download = download_info.value
        ext = os.path.splitext(download.suggested_filename)[1] or ".xls"
        final_file = f"/tmp/VBGRAMG_R6_12_Semaari_{today_str}{ext}"
        download.save_as(final_file)
        browser.close()

    return send_file(final_file, as_attachment=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
