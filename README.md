# 🇻🇳 VN SME Ledger

**Alpha v1 · Windows desktop · Python 3.13 · Tiếng Việt / English**

Offline-first accounting software for Vietnamese small businesses, with an image and document annotation workspace built into the desktop app.

[Features](#features) · [Screenshots](#screenshots) · [Quick start](#quick-start) · [Privacy](#privacy--release-status)

> **Pre-release:** this project is not certified for tax filing or legal compliance. Review accounting, payroll, tax, and legal outputs with qualified professionals and current Vietnamese rules before relying on them.

## Screenshots

<p align="center">
  <img src="assets/readme/dashboard.png" alt="VN SME Ledger dashboard with fictional demo data" width="49%" />
  <img src="assets/readme/annotation-assistant.png" alt="Image annotation workspace with a synthetic traffic scene and example boxes" width="49%" />
</p>

*Screenshots show the actual PyQt6 app. Ledger values are fictional demo data; the annotation image is a generated illustration.*

## Features

- **Bookkeeping:** double-entry journal, Vietnamese account mapping, vouchers, invoices, customers, suppliers, inventory, receivables, and payables.
- **Reports:** financial summaries, cash-flow outlook, and accounting dashboards based on posted ledger data.
- **Image and document annotation:** open images or extract embedded images from Word and Excel; draw, move, resize, and label boxes; save projects locally.
- **Annotation exports:** YOLO datasets, COCO for CVAT, Label Studio JSON, and Word or Excel review reports.
- **Optional local AI:** object and OCR suggestions run on the PC when their local model and dependencies are available. Suggestions stay editable and require human review. The default detector recognizes common COCO classes; custom labels need a model trained for those classes.
- **Vietnamese-first UI:** English and Vietnamese labels are available across the desktop app.

## Quick start

Recommended environment: Windows and Python 3.13.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt PyQt6
python main_qt.py
```

### Local annotation setup

Open **Công cụ → Trợ lý gán nhãn**, then load images, a folder, or embedded images from a Word/Excel file. The optional local detector can download its model from the workspace. Vietnamese OCR also requires a local Tesseract installation with the Vietnamese language data installed. Hosted inference is only used when the user explicitly chooses it and configures it.

## Build Windows executables

With dependencies installed in `.venv`, run:

```powershell
.\build_exe.bat
```

The build script creates the PyQt6 executable under `dist/` and runs an isolated startup smoke check. The older Tkinter Stable executable is retired. Keep local `data/`, logs, customer exports, and settings out of GitHub releases.

## Privacy & release status

- The app is offline-first. Optional online services are user-controlled.
- **Shopee/Grab live sync is not included in this public pre-release.** Any future direct connection is for authorized merchants only and requires the platform's developer/partner access and the merchant's shop/store authorization. No platform credentials are bundled. Public users can import compatible files they provide where the import profile supports them.
- Ledger and annotation projects are local files. Treat database files, settings, exports, logs, and backups as private business data.
- AI detections and OCR text are suggestions, not verified accounting or legal facts.
- The release-readiness record is currently **ADVISORY**; the application has not been independently certified for Vietnamese tax, payroll, or filing compliance.

See [the annotation assistant guide](docs/ANNOTATION_ASSISTANT.md) for detailed formats, model setup, and workflows.
