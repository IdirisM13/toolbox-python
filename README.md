# ToolBox — Python Online Tools Website

A bilingual (Russian / English) online tools website built with **Python + Flask**. It includes 10 working tools, responsive pages, a search/filterable catalog, light/dark mode, SEO-friendly URLs, sitemap, QR generation and image compression.

## Included tools

1. Word Counter
2. Text Case Converter
3. JSON Formatter / Minifier / Validator
4. URL Encoder / Decoder
5. Base64 Encoder / Decoder (UTF-8 / Unicode safe)
6. Password Generator (browser Web Crypto API)
7. QR Code Generator (Python `qrcode`)
8. Image Compressor (Pillow; JPG, PNG, WebP)
9. Color Converter (HEX, RGB, HSL)
10. UUID v4 Generator

Most tools run entirely in the visitor's browser. QR and image requests are processed by the Python app in memory and are not saved to disk. The image upload limit is 10 MB.

## Requirements

- Python 3.10 or newer
- pip

## Run on Windows

1. Extract the ZIP archive.
2. Open the extracted `toolbox-python` folder.
3. In the folder address bar, type `cmd` and press Enter (or open PowerShell in this folder).
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

6. Start the website:

   ```powershell
   py app.py
   ```

7. Open this address in your browser:

   `http://127.0.0.1:5000`

## Run on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`.

## Languages and URLs

- Russian home page: `/ru/`
- English home page: `/en/`
- Tool pages: `/<language>/tools/<tool-slug>/`
- Sitemap: `/sitemap.xml`

The language switch in this starter version switches to the selected language's home page.

## Configuration

The development server binds to `127.0.0.1:5000` by default. To change the port, set the `PORT` environment variable. For local development only, set `FLASK_DEBUG=1` to enable Flask's debug mode.

For public deployment, do **not** use Flask's development server. Use a production WSGI server such as Waitress (Windows) or Gunicorn (Linux), put the app behind HTTPS, set a strong `SECRET_KEY`, add appropriate security headers, and review the privacy and legal pages for your own deployment. Example production start (Linux):

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:8000 app:app
```

## Notes before publishing

- Replace the placeholder privacy text with a policy that matches your hosting, analytics, cookies and advertising setup.
- Add your real domain to the sitemap/SEO setup when needed.
- No ad network is preconfigured. Apply for an ad network only after the site has useful original content and complies with the provider's policies.
- Check all tools on desktop and mobile before publishing.
- The sample app does not include user accounts, a database, or persistent upload storage.

## Project structure

```text
toolbox-python/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── tool.html
│   ├── info.html
│   └── 404.html
└── static/
    ├── css/style.css
    ├── js/app.js
    └── images/favicon.svg
```
