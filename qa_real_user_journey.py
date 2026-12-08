"""Deterministic real-user journey runner for local QA builds.

This is intentionally local and disposable. It simulates a small business day
through the same backend contracts used by the UI, then launches both packaged
artifacts for process-level smoke coverage. It does not touch the user's real
ledger because the accounting journey uses a temporary database.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path

import db


def _launch(executable: Path, seconds: float = 3.0, run_dir: Path | None = None) -> dict:
    if not executable.is_file():
        return {
            "path": str(executable),
            "started": False,
            "survived_startup": False,
            "startup_exit_code": None,
            "terminated_for_test": False,
            "termination_exit_code": None,
            "elapsed_seconds": 0.0,
            "error": "Missing packaged executable",
        }
    started = time.perf_counter()
    process = subprocess.Popen([str(executable)], cwd=str(run_dir or executable.parent.parent))
    time.sleep(seconds)
    running = process.poll() is None
    startup_exit_code = None if running else process.returncode
    if running:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
    return {
        "path": str(executable),
        "started": True,
        "survived_startup": running,
        "startup_exit_code": startup_exit_code,
        "terminated_for_test": running,
        "termination_exit_code": process.returncode,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
    }


def run_local_accounting_journey(root: Path) -> dict:
    """Run customer -> stock -> invoice -> settlement -> payroll -> documents."""
    conn = db.init_db(str(root / "ledger.db"))
    try:
        client_id = db.add_client(
            conn, "Cửa hàng Minh An", "0101234567", "0900000001", "Hà Nội"
        )
        supplier_id = db.add_supplier(
            conn, "Nhà cung cấp Sao Việt", "0107654321", "Hà Nội", payment_terms_days=30
        )
        db.add_inventory(conn, "Giấy A4", "ram", "ram", 1, 0, 0, 150000, "LOT-01")
        item_id = int(db.get_inventory(conn).iloc[0]["id"])

        from core.inventory import post_stock_in

        post_stock_in(conn, item_id, 10, 100000, date="2026-08-13", note="Nhập lô LOT-01")
        from core import order_flow

        quote = order_flow.create_document(
            conn,
            "BG-QA-0001",
            "QUOTE",
            "SALE",
            "2026-08-13",
            client_id,
            [{"item_id": item_id, "qty": 2, "unit_price": 150000, "unit_cost": 100000}],
            operator="Kế toán QA",
        )
        quote = order_flow.confirm_document(conn, quote["id"], "Kế toán QA")
        sales_order = order_flow.create_document(
            conn,
            "SO-QA-0001",
            "SALES_ORDER",
            "SALE",
            "2026-08-13",
            client_id,
            [{
                "item_id": item_id,
                "qty": 2,
                "unit_price": 150000,
                "unit_cost": 100000,
                "source_line_id": quote["lines"][0]["id"],
            }],
            quote["id"],
            operator="Kế toán QA",
        )
        sales_order = order_flow.confirm_document(conn, sales_order["id"], "Kế toán QA")
        delivery = order_flow.create_document(
            conn,
            "GH-QA-0001",
            "DELIVERY",
            "SALE",
            "2026-08-13",
            client_id,
            [{
                "item_id": item_id,
                "qty": 2,
                "unit_price": 150000,
                "unit_cost": 100000,
                "source_line_id": sales_order["lines"][0]["id"],
            }],
            sales_order["id"],
            operator="Kho QA",
        )
        delivery = order_flow.confirm_document(conn, delivery["id"], "Kho QA")
        delivery_result = order_flow.commit_document(conn, delivery["id"], "Kho QA")
        assert delivery_result["movement"] == "OUT"
        assert delivery_result["total_cost"] == 200000

        invoice = db.save_invoice(
            conn,
            "HD-QA-0001",
            "01GTGT",
            client_id,
            "2026-08-13",
            json.dumps(
                [{"item_id": item_id, "name": "Giấy A4", "qty": 2, "price": 150000}],
                ensure_ascii=False,
            ),
            300000,
            24000,
            324000,
            str(root / "HD-QA-0001.pdf"),
            auto_post=True,
        )
        assert invoice["inventory_cogs"] == 200000
        assert db.validate_ledger_integrity(conn)["ok"] is True

        payment_id = db.post_entry(
            conn,
            "2026-08-13",
            "PT-QA-0001",
            "Khách hàng thanh toán một phần",
            [("111", 200000, 0), ("131", 0, 200000)],
            "Cash Receipt",
            client_id=client_id,
        )
        invoice_id = int(
            conn.execute("SELECT id FROM invoices WHERE inv_number=?", ("HD-QA-0001",)).fetchone()[0]
        )
        linked_order = order_flow.link_invoice_to_document(
            conn, sales_order["id"], invoice_id, "Kế toán QA"
        )
        assert linked_order["invoice_links"][0]["invoice_id"] == invoice_id
        assert order_flow.get_document(conn, sales_order["id"])["status"] == "COMPLETED"
        db.allocate_settlement(conn, payment_id, invoice_id, 200000, "Thanh toán đợt 1")
        open_invoice = db.get_open_invoices(conn, client_id=client_id)
        assert float(open_invoice.iloc[0]["outstanding"]) == 124000

        from core import payment_promises
        from core.cash_forecast import build_cash_forecast

        promise = payment_promises.create_payment_promise(
            conn,
            invoice_id,
            "2026-09-05",
            124000,
            "Kế toán QA",
            "2026-08-30",
            "Đối tác hẹn chuyển khoản",
            created_by="Kế toán QA",
        )
        queue = payment_promises.get_collection_queue(conn, as_of="2026-08-29")
        assert queue and queue[0]["id"] == promise["id"]
        assert queue[0]["forecast_amount"] == 124000
        forecast = build_cash_forecast(conn, as_of="2026-08-29", horizon_days=14)
        promise_event = next(event for event in forecast["events"] if event["promise_id"] == promise["id"])
        assert promise_event["date"] == "2026-09-05"
        assert promise_event["amount"] == 124000
        assert float(db.get_open_invoices(conn, client_id=client_id).iloc[0]["outstanding"]) == 124000
        payment_promises.update_payment_promise(
            conn, promise["id"], "Kế toán QA", status="CONFIRMED"
        )
        promise_payment_id = db.post_entry(
            conn,
            "2026-09-04",
            "PT-QA-PROMISE",
            "Thu phần còn lại theo lời hứa",
            [("111", 124000, 0), ("131", 0, 124000)],
            "Cash Receipt",
            client_id=client_id,
        )
        settlement = payment_promises.link_payment_to_promise(
            conn, promise["id"], promise_payment_id, 124000, "Kế toán QA"
        )
        assert settlement["completed"] is True
        assert payment_promises.get_collection_queue(conn, as_of="2026-09-05") == []
        open_after_promise = db.get_open_invoices(conn, client_id=client_id)
        assert open_after_promise.empty

        supplier_payment = db.post_entry(
            conn,
            "2026-08-13",
            "PC-QA-0001",
            "Thanh toán nhà cung cấp",
            [("331", 100000, 0), ("111", 0, 100000)],
            "Cash Payment",
            supplier_id=supplier_id,
        )
        assert supplier_payment > 0

        from core.payroll import calculate_payroll_row

        payroll = calculate_payroll_row(
            {"code": "E-QA", "name": "Nguyễn Văn An", "salary": 26000000, "dependents": 1},
            {
                "month": "08/2026",
                "code": "E-QA",
                "work_days": 26,
                "ot_hours": 2,
                "ot_weekend_hours": 2,
                "ot_holiday_hours": 0,
                "ot_approved": True,
                "advance": 1000000,
            },
            effective_date="2026-08-13",
        )
        assert payroll["ot_pay"] > 0
        assert payroll["pit"] >= 0
        assert payroll["net"] > 0

        from core.document_templates import fill_docx_template, prepare_editable_docx
        from docx import Document

        source = root / "source.docx"
        prepared = root / "prepared.docx"
        filled = root / "filled.docx"
        document = Document()
        document.add_paragraph("Tên người bán: ................................")
        document.save(source)
        source_before = source.read_bytes()
        fields = prepare_editable_docx(source, prepared)
        fill_docx_template(prepared, filled, {"SELLER_NAME": "Công ty QA"})
        assert "SELLER_NAME" in fields
        assert source.read_bytes() == source_before
        assert filled.exists() and filled.stat().st_size > 0

        return {
            "customer_id": client_id,
            "supplier_id": supplier_id,
            "item_id": item_id,
            "invoice_cogs": invoice["inventory_cogs"],
            "order_document_no": sales_order["document_no"],
            "delivery_cost": delivery_result["total_cost"],
            "receivable_outstanding": float(open_after_promise["outstanding"].sum()) if not open_after_promise.empty else 0.0,
            "payment_promise_id": promise["id"],
            "promise_forecast_amount": promise_event["amount"],
            "payroll_net": payroll["net"],
            "document_fields": fields,
            "ledger_integrity": True,
        }
    finally:
        conn.close()


def main() -> int:
    workspace = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="vn_sme_qa_") as temp:
        root = Path(temp)
        journey = run_local_accounting_journey(root)
        launch_root = root / "packaged_app_runs"
        launch_root.mkdir()
        launches = [
            _launch(workspace / "dist" / "VN_SME_Ledger_Stable.exe", run_dir=launch_root),
            _launch(workspace / "dist" / "VN_SME_Ledger_PyQt6.exe", run_dir=launch_root),
        ]
        result = {"journey": journey, "executables": launches}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if all(row["survived_startup"] for row in launches) else 1


if __name__ == "__main__":
    raise SystemExit(main())
