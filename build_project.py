import subprocess
import sys
import os
import argparse
from pathlib import Path

import config

PROJECT_ROOT = Path(__file__).resolve().parent

def run_cmd(cmd):
    print(f"Executing: {cmd}")
    res = subprocess.run(cmd, shell=True, cwd=PROJECT_ROOT)
    if res.returncode != 0:
        print(f"Error: Command failed with return code {res.returncode}")
        sys.exit(res.returncode)

def add_data(source, destination):
    """Use absolute input paths because specs are written outside the project root."""
    return f'--add-data "{PROJECT_ROOT / source};{destination}"'

def main(argv=None):
    parser = argparse.ArgumentParser(description="Build VN SME Ledger artifacts.")
    parser.add_argument(
        "--qa-build",
        action="store_true",
        help="Deprecated compatibility flag; all builds now run the same non-blocking readiness advisory.",
    )
    parser.add_argument(
        "--build-root",
        type=Path,
        default=PROJECT_ROOT / "build",
        help="PyInstaller work/spec directory (can be outside the repo to keep it small).",
    )
    args = parser.parse_args(argv)

    build_root = args.build_root.expanduser()
    if not build_root.is_absolute():
        build_root = PROJECT_ROOT / build_root
    build_root = build_root.resolve()
    workpath = build_root / "release_pyqt6"
    specpath = build_root / "release_specs"
    if specpath.drive.casefold() != PROJECT_ROOT.drive.casefold():
        # PyInstaller computes paths relative to the generated spec, which
        # requires that the spec and source script share a Windows drive.
        specpath = PROJECT_ROOT / ".venv" / "pyinstaller_release_specs"

    venv_python = str(PROJECT_ROOT / ".venv" / "Scripts" / "python.exe")
    if not os.path.exists(venv_python):
        print(f"Error: {venv_python} not found. Please set up the virtual environment.")
        sys.exit(1)

    # Readiness remains visible to the owner, but is deliberately advisory.
    # Packaging must not be blocked by a stale checklist or an incomplete
    # legal-review record. The report never changes the manifest itself.
    if args.qa_build:
        print("Note: --qa-build is retained for compatibility; it no longer changes build behavior.")
    run_cmd(f'"{venv_python}" "{PROJECT_ROOT / "release_gate.py"}"')

    # Keep dist in place: it may contain the user's live database and exports.
    # PyInstaller overwrites only the named EXE outputs.
    print("--- Building without deleting dist data ---")

    font_data = add_data("assets/fonts", "assets/fonts")
    icon_path = PROJECT_ROOT / "logo.ico"
    common_excludes = '--exclude-module pytest --exclude-module _pytest --exclude-module scipy'
    original_path = os.environ.get("PATH")
    system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    controlled_path = os.pathsep.join(str(path) for path in (
        PROJECT_ROOT / ".venv" / "Scripts",
        PROJECT_ROOT / ".venv" / "Lib" / "site-packages" / "PyQt6" / "Qt6" / "bin",
        system_root / "System32",
        system_root,
        system_root / "System32" / "Wbem",
    ))
    os.environ["PATH"] = controlled_path
    try:
        print(f"--- Building PyQt6 release (in-app {config.APP_VERSION}) ---")
        run_cmd(
            f'"{venv_python}" -m PyInstaller --clean -y --noconfirm --noconsole --onefile '
            f'--name "VN_SME_Ledger_PyQt6" --icon "{icon_path}" '
            f'--distpath "dist" --workpath "{workpath}" --specpath "{specpath}" '
            f'{add_data("presets", "presets")} {add_data("locales", "locales")} '
            f'{add_data("config/countries", "config/countries")} {add_data("logo.ico", ".")} '
            f'{add_data("docs/ANNOTATION_ASSISTANT.md", "docs")} '
            f'{font_data} {common_excludes} --exclude-module tkinter --exclude-module _tkinter main_qt.py'
        )

        print("--- Running the PyQt6 packaged-app smoke test ---")
        run_cmd(f'"{venv_python}" test_exe.py')
    finally:
        if original_path is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = original_path
    print("PYQT6 BUILD AND SMOKE TEST COMPLETED SUCCESSFULLY!")
    print("Review the readiness advisory before representing an artifact as filing-certified.")

if __name__ == "__main__":
    main()
