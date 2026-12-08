"""Create a source archive without local data, caches, or build output."""

import os
import zipfile
from pathlib import Path


IGNORED_DIR_NAMES = {
    ".venv", "dist", "build", "__pycache__", ".git", ".gemini",
    ".pytest_cache", ".gradle", ".idea", "backups", "invoices",
    "contracts", "logs", "scratch", "temp", "qa_docx",
}
IGNORED_DATA_FILES = {
    "settings.json", "ai_profiles.json", "ai_skills.json", "market_cache.json",
}
IGNORED_FILES = {
    "vn_sme_ledger_source.zip", "creds.json", ".env", "signing.properties",
    "desktop.ini", "thumbs.db", ".ds_store", "build_pyqt6.err",
    "build_pyqt6.log", "lbl_output.txt",
}


def is_excluded(relative_path, *, is_dir=False):
    """Match known generated or user-private paths without substring false hits."""
    relative_path = Path(relative_path)
    parts = relative_path.parts
    parent_parts = parts if is_dir else parts[:-1]
    if any(part.casefold() in IGNORED_DIR_NAMES for part in parent_parts):
        return True
    if is_dir:
        return False

    name = relative_path.name.casefold()
    if name in IGNORED_FILES or relative_path.suffix.casefold() in {".pyc", ".pyo", ".log", ".err"}:
        return True
    if name.startswith("release-keystore.") or relative_path.suffix.casefold() in {".key", ".pem", ".p12", ".pfx"}:
        return True
    if parts and parts[0].casefold() == "data":
        if relative_path.suffix.casefold() == ".db" or name in IGNORED_DATA_FILES:
            return True
    if len(parts) == 1 and relative_path.suffix.casefold() == ".png":
        if name.startswith("qa_") or name.startswith("ui_review_ledger_") or name == "legal_before_fix.png":
            return True
    return False


def iter_source_files(project_dir):
    """Yield safe archive inputs as (absolute path, relative path) pairs."""
    project_dir = Path(project_dir).resolve()
    for current, directories, filenames in os.walk(project_dir):
        current_path = Path(current)
        relative_dir = current_path.relative_to(project_dir)
        directories[:] = [
            name for name in directories
            if not is_excluded(relative_dir / name, is_dir=True)
        ]
        for filename in filenames:
            relative_path = relative_dir / filename
            if not is_excluded(relative_path):
                yield current_path / filename, relative_path


def create_source_zip(project_dir, zip_path):
    project_dir = Path(project_dir).resolve()
    zip_path = Path(zip_path).resolve()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file_path, relative_path in iter_source_files(project_dir):
            archive.write(file_path, relative_path.as_posix())
    return zip_path


def clean_and_zip():
    project_dir = Path(__file__).resolve().parent
    zip_path = project_dir / "VN_SME_Ledger_Source.zip"
    print("Cleaning and packaging project source...")
    create_source_zip(project_dir, zip_path)
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"Created: {zip_path}")
    print(f"Archive size: {size_mb:.2f} MB")


if __name__ == "__main__":
    clean_and_zip()
