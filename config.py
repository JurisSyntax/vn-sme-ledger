import json, os, sys

APP_NAME = "VN SME Ledger"
APP_VERSION = "Alpha v1"
APP_DISPLAY_NAME = f"{APP_NAME} ({APP_VERSION})"

DEFAULT_SETTINGS = {
    "language": "vi",
    "country_code": "VN",
    "currency": "VND",
    "currency_decimals": 0,
    "company_name": "",
    "company_address": "",
    "company_province": "",
    "company_phone": "",
    "company_email": "",
    "company_tax_code": "",
    "company_legal_rep": "",
    "company_legal_rep_title": "Giám đốc",
    "bank_name": "Vietcombank",
    "bank_account": "",
    "payment_provider_type": "Ngân hàng",
    "payment_method": "Chuyển khoản ngân hàng",
    "invoice_type": "01GTGT",
    "invoice_start": 1,
    "vat_rate": 0.08,
    "cit_rate": 0.20,
    "cit_rate_mode": "auto",
    "cloud_sync_enabled": False,
    "update_check_enabled": False,
    "online_market_data_enabled": False,
    "exchange_rate_provider": "frankfurter",
    "online_document_fetch_enabled": False,
    "online_qr_enabled": False,
    "online_ocr_enabled": False,
    "ocr_provider": "ocr_space",
    "ocr_api_key": "",
    "online_embeddings_enabled": False,
    "jina_api_key": "",
    "jina_embedding_model": "jina-embeddings-v3",
    "supabase_url": "",
    "supabase_key": "",
    "ai_online_enabled": False,
    "ai_provider": "offline",
    "ai_model": "llama3-8b-8192",
    "ollama_base_url": "http://localhost:11434",
    "ai_local_file_scope": "ledger_and_selected_documents",
    "ai_api_key": "",
    "ai_base_url": "",
    "gemini_key": "",
    "claude_key": "",
    "invoice_series": "AA/26E",
}

NAPAS_BANKS = {
    "Vietcombank": "970436",
    "Vietinbank": "970415",
    "BIDV": "970418",
    "Agribank": "970405",
    "MBBank": "970422",
    "Techcombank": "970407",
    "ACB": "970416",
    "VPBank": "970432",
    "TPBank": "970423",
    "Sacombank": "970403",
    "HDBank": "970437",
    "VIB": "970441",
    "SHB": "970443",
}

# The list is intentionally local and editable. It is a payment-provider
# catalogue for data entry, not a promise that every provider supports every
# service. Online refresh remains opt-in and is never required at startup.
VIETNAM_PAYMENT_PROVIDERS = [
    ("Vietcombank", "Ngân hàng"), ("VietinBank", "Ngân hàng"),
    ("BIDV", "Ngân hàng"), ("Agribank", "Ngân hàng"),
    ("MB Bank", "Ngân hàng"), ("Techcombank", "Ngân hàng"),
    ("ACB", "Ngân hàng"), ("VPBank", "Ngân hàng"),
    ("TPBank", "Ngân hàng"), ("Sacombank", "Ngân hàng"),
    ("HDBank", "Ngân hàng"), ("VIB", "Ngân hàng"),
    ("SHB", "Ngân hàng"), ("OCB", "Ngân hàng"),
    ("MSB", "Ngân hàng"), ("Eximbank", "Ngân hàng"),
    ("SeABank", "Ngân hàng"), ("Nam A Bank", "Ngân hàng"),
    ("Bac A Bank", "Ngân hàng"), ("VietBank", "Ngân hàng"),
    ("KienlongBank", "Ngân hàng"), ("ABBank", "Ngân hàng"),
    ("BVBank", "Ngân hàng"), ("PVcomBank", "Ngân hàng"),
    ("LPBank", "Ngân hàng"), ("Public Bank Vietnam", "Ngân hàng"),
    ("HSBC Vietnam", "Ngân hàng"), ("Standard Chartered Vietnam", "Ngân hàng"),
    ("Shinhan Bank Vietnam", "Ngân hàng"), ("Woori Bank Vietnam", "Ngân hàng"),
    ("CIMB Vietnam", "Ngân hàng"), ("UOB Vietnam", "Ngân hàng"),
    ("MoMo", "Ví điện tử"), ("ZaloPay", "Ví điện tử"),
    ("ShopeePay", "Ví điện tử"), ("VNPAY", "Ví điện tử"),
    ("Payoo", "Ví điện tử"), ("Viettel Money", "Tiền di động"),
    ("VNPT Money", "Tiền di động"),
]

SUPPORTED_CURRENCIES = [
    ("VND", "Việt Nam đồng"), ("USD", "Đô la Mỹ"),
    ("EUR", "Euro"), ("CNY", "Nhân dân tệ"),
    ("JPY", "Yên Nhật"), ("KRW", "Won Hàn Quốc"),
    ("SGD", "Đô la Singapore"), ("THB", "Baht Thái"),
    ("AUD", "Đô la Úc"), ("GBP", "Bảng Anh"),
    ("CAD", "Đô la Canada"), ("CHF", "Franc Thụy Sĩ"),
]

LABELS = {
    "vi": {
        "tab_home": "Trang chủ",
        "tab_documents": "Chứng từ",
        "tab_directories": "Danh mục",
        "tab_invoices": "Hóa đơn",
        "tab_history": "Lịch sử Hóa đơn",
        "tab_ledger": "Sổ cái",
        "tab_reports": "Báo cáo",
        "tab_analytics": "Phân tích",
        "tab_payroll": "Nhân sự",
        "tab_tools": "Công cụ",
        "tab_settings": "Cài đặt",
        
        "sub_tax": "Tính thuế",
        "sub_legal": "Kho văn bản mẫu",
        "sub_manual": "Hướng dẫn sử dụng",
        "sub_ai": "Trợ lý AI",
        "sub_profiles": "Hồ sơ Nhân sự",
        "sub_timesheets": "Bảng Chấm công",
        "sub_payroll_calc": "Tính lương & Thuế thu nhập cá nhân",
        "sub_vsic": "Danh mục VSIC",

        "tab_ledger_legacy": "Chứng từ (Ledger)",
        "tab_directories_legacy": "Danh mục (Directories)",
        "tab_invoices_legacy": "Hóa đơn (Invoices)",
        "tab_reports_legacy": "Báo cáo (Reports)",
        "tab_history_legacy": "Lịch sử GD (History)",
        "tab_analytics_legacy": "Phân tích (Analytics)",
        "tab_settings_legacy": "Cài đặt (Settings)",
        "tab_tax": "Tính thuế",
        "tab_manual": "Hướng dẫn",
        "tab_mst_lookup": "🔍 Tra cứu MST",
        "niche_label": "Ngành nghề:",
        "date": "Ngày (Date):",
        "ref": "Số CT (Ref):",
        "note": "Diễn giải (Note):",
        "account": "Tài khoản (Account):",
        "debit": "Nợ (Debit):",
        "credit": "Có (Credit):",
        "post_btn": "Lưu chứng từ (Post Voucher)",
        "update_btn": "Cập nhật (Update)",
        "clear_btn": "Xóa mẫu (Clear)",
        "delete_btn": "Xóa (Delete)",
        "add_btn": "Thêm (Add)",
        "refresh_btn": "Làm mới (Refresh)",
        "edit_hint": "💡 Nhấp đúp để sửa (Double-click to Edit)",
        "client": "Khách hàng:",
        "gen_invoice_btn": "Xuất hóa đơn PDF",
        "add_line_btn": "Thêm dòng (Add Line)",
        "remove_line_btn": "Xóa dòng (Remove)",
        "running_balance": "Số dư (Balance)",
        "settings_lang": "Ngôn ngữ (Language):",
        "settings_currency": "Đơn vị tiền (Currency):",
        "settings_company": "Tên công ty:",
        "settings_address": "Địa chỉ DN:",
        "settings_province": "Tỉnh/Thành phố:",
        "settings_phone": "Điện thoại:",
        "settings_email": "Email:",
        "settings_tax": "Mã số thuế:",
        "settings_bank": "Ngân hàng:",
        "settings_bank_acc": "Số tài khoản:",
        "settings_inv_type": "Loại hóa đơn:",
        "settings_save": "Lưu cài đặt (Save)",
        "dashboard_title": APP_DISPLAY_NAME,
        "dashboard_subtitle": "HỆ THỐNG QUẢN TRỊ DOANH NGHIỆP",
        "profit_before_tax": "LỢI NHUẬN TRƯỚC THUẾ",
        "recent_activities": "🕒 HOẠT ĐỘNG",
        "quick_access": "🚀 TRUY CẬP NHANH",
        "smart_reminders": "🔔 NHẮC VIỆC THÔNG MINH",
        "support_footer": "Hỗ trợ: 1900-AI-SME | Made in 2026",
        "settings_cloud_title": "ĐỒNG BỘ ĐÁM MÂY (SUPABASE)",
        "settings_cloud_enable": "Bật đồng bộ đám mây:",
        "settings_supabase_url": "Supabase URL:",
        "settings_supabase_key": "Supabase Key:",
        "settings_ai_title": "TÀI KHOẢN TRỢ LÝ AI (CLOUD FALLBACK)",
        "settings_gemini_key": "Gemini API Key:",
        "settings_claude_key": "Claude API Key:",
        "settings_test_conn": "Kiểm tra kết nối",
        "settings_show_keys": "Hiển thị Key",
    },
    "en": {
        "tab_home": "Home",
        "tab_documents": "Documents",
        "tab_directories": "Directories",
        "tab_invoices": "Invoices",
        "tab_history": "Invoice History",
        "tab_ledger": "Ledger",
        "tab_reports": "Reports",
        "tab_analytics": "Analytics",
        "tab_payroll": "Human Resources",
        "tab_tools": "Tools",
        "tab_settings": "Settings",
        
        "sub_tax": "Tax Calculator",
        "sub_legal": "Legal Templates",
        "sub_manual": "User Manual",
        "sub_ai": "AI Assistant",
        "sub_profiles": "Employee Profiles",
        "sub_timesheets": "Timesheets",
        "sub_payroll_calc": "Payroll & Income Tax",
        "sub_vsic": "VSIC Classification",

        "tab_ledger_legacy": "Ledger",
        "tab_directories_legacy": "Directories",
        "tab_invoices_legacy": "Invoices",
        "tab_reports_legacy": "Reports",
        "tab_history_legacy": "Transaction History",
        "tab_analytics_legacy": "Analytics",
        "tab_settings_legacy": "Settings",
        "tab_tax": "Tax Calculator",
        "tab_manual": "User Manual",
        "tab_mst_lookup": "🔍 Tax ID Lookup",
        "niche_label": "Business Niche:",
        "date": "Date (YYYY-MM-DD):",
        "ref": "Ref No.:",
        "note": "Description:",
        "account": "Account Code:",
        "debit": "Debit:",
        "credit": "Credit:",
        "post_btn": "Post Voucher",
        "update_btn": "Update",
        "clear_btn": "Clear Form",
        "delete_btn": "Delete",
        "add_btn": "Add",
        "refresh_btn": "Refresh",
        "edit_hint": "💡 Double-click a row to Edit",
        "client": "Client:",
        "gen_invoice_btn": "Generate Invoice PDF",
        "add_line_btn": "Add Item",
        "remove_line_btn": "Remove",
        "running_balance": "Running Balance",
        "settings_lang": "Language:",
        "settings_currency": "Currency:",
        "settings_company": "Company Name:",
        "settings_address": "Business Address:",
        "settings_province": "Province / City:",
        "settings_phone": "Phone:",
        "settings_email": "Email:",
        "settings_tax": "Tax Code:",
        "settings_bank": "Bank Name:",
        "settings_bank_acc": "Bank Account No:",
        "settings_inv_type": "Invoice Type:",
        "settings_save": "Save Settings",
        "dashboard_title": APP_DISPLAY_NAME,
        "dashboard_subtitle": "ENTERPRISE RESOURCE PLANNING",
        "profit_before_tax": "PROFIT BEFORE TAX",
        "recent_activities": "🕒 ACTIVITIES",
        "quick_access": "🚀 QUICK ACCESS",
        "smart_reminders": "🔔 SMART REMINDERS",
        "support_footer": "Support: 1900-AI-SME | Made in 2026",
        "settings_cloud_title": "CLOUD SYNC (SUPABASE)",
        "settings_cloud_enable": "Enable Cloud Sync:",
        "settings_supabase_url": "Supabase URL:",
        "settings_supabase_key": "Supabase Key:",
        "settings_ai_title": "AI ASSISTANT KEYS (CLOUD FALLBACK)",
        "settings_gemini_key": "Gemini API Key:",
        "settings_claude_key": "Claude API Key:",
        "settings_test_conn": "Test Connection",
        "settings_show_keys": "Show Keys",
    }
}

def _settings_path():
    return "data/settings.json"

def load_settings():
    p = _settings_path()
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                s = json.load(f)
                merged = DEFAULT_SETTINGS.copy()
                merged.update(s)
                return merged
        except: pass
    return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    os.makedirs("data", exist_ok=True)
    path = _settings_path()
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp_path, path)

def get_labels(settings):
    lang = settings.get("language", "vi")
    base = LABELS["vi"].copy()
    if lang in LABELS and lang != "vi":
        base.update(LABELS[lang])
    
    # Safe dictionary wrapper to prevent KeyError crashes
    class SafeDict(dict):
        def __missing__(self, key):
            print(f"WARNING: Missing language key '{key}'")
            return key
            
    return SafeDict(base)

def fmt_currency(amount, settings):
    dec = settings.get("currency_decimals", 0)
    sym = settings.get("currency", "VND")
    if dec == 0:
        return f"{amount:,.0f} {sym}"
    return f"{amount:,.{dec}f} {sym}"
