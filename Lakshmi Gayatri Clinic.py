import streamlit as st
import requests
import base64
import os
import json
import html
import threading
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG & TIMEZONE
# -----------------------------------------------------------------------------
_favicon_path = next(
    (x for x in ("transperent.png", "transparent.png", "logo.png", "logo.jpg", "logo.jpeg", "logo.webp") if os.path.isfile(x)),
    None,
)
st.set_page_config(
    page_title="Lakshmi Gayatri Clinic",
    page_icon=_favicon_path or "🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

IST = ZoneInfo("Asia/Kolkata")
CLINIC_NAME = "Lakshmi Gayatri Clinic"
CLINIC_ADDRESS = "Beside PEN School, Akkayyapalem, Visakhapatnam – 530016"
DOCTOR_NAME = "Dr K.V.Ram Kumar"
DOCTOR_SIGN_NAME = "Dr K.V.Ram Kumar"

def today_ist() -> date:
    return datetime.now(IST).date()

def now_ist_str() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")

def normalize_iso_date(d_val) -> str:
    if not d_val:
        return ""
    if isinstance(d_val, datetime):
        return d_val.date().strftime("%Y-%m-%d")
    if isinstance(d_val, date):
        return d_val.strftime("%Y-%m-%d")
    s = str(d_val).strip()
    if len(s) >= 10 and s[4] in ("-", "/") and s[7] in ("-", "/"):
        parts = s[:10].replace("/", "-").split("-")
        if len(parts) == 3 and len(parts[0]) == 4:
            return f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
    if len(s) >= 10 and s[2] in ("/", "-") and s[5] in ("/", "-"):
        parts = s[:10].replace("-", "/").split("/")
        if len(parts) == 3 and len(parts[2]) == 4:
            return f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
    return s

def format_ddmmyyyy(d_val) -> str:
    iso = normalize_iso_date(d_val)
    if len(iso) >= 10 and iso[4] == "-" and iso[7] == "-":
        parts = iso[:10].split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return str(d_val or "").strip()

_LOGO_CANDIDATES = [
    "transperent.png", "transparent.png",
    "logo.png", "logo.jpg", "logo.jpeg", "logo.webp",
]

DEFAULT_MEDICINES = [
    "Oint, Abonil Lotion", "Tab, Aceful-P", "Tab, Acerus-P", "Tab, Acerut-SP",
    "Tab, Aciron 400", "Tab, Aciron 800", "Tab, Aldosmin 500 mg", "Tab, Allegra 180",
    "Syp, Alvect", "Tab, Alzil 5", "Tab, Amaryl MV 2", "Inj, Amiza-250",
    "Inj, Amiza-500", "Tab, Amlokind 5", "Tab, Amlokind-AT", "Tab, Amlot 2.5",
    "Tab, Amlot 5", "Tab, Amlot-AT", "Tab, Amoxirut-CV 625 LB", "Tab, Apixaban Eliquis 2.5 mg",
    "Syp, Aristozyme Liquid", "Syp, Ascoril D Plus", "Tab, Atim-800", "Tab, Ativan 1",
    "Tab, Atorcam 10", "Tab, Atorcam 20", "Tab, Atorcam 40", "Inj, Avil",
    "Tab, Azilstate 40", "Tab, Azulix DM 10/2/500", "Tab, Dolo 650", "Tab, Pan 40",
    "Cap, Pantop D", "Tab, Azithral 500", "Tab, Montek LC", "Tab, Telma 40",
]

# -----------------------------------------------------------------------------
# 2. CSS & BANNER
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    .stDeployButton,
    button[kind="header"],
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0.65rem !important;
        min-height: 0.65rem !important;
    }
    .stApp {
        background: linear-gradient(180deg, #e6f2f1 0%, #eef2f7 360px) !important;
    }
    .block-container {
        padding-top: 0.6rem !important;
        padding-bottom: 1.2rem !important;
        max-width: 1320px !important;
    }
    .top-banner {
        background: linear-gradient(120deg, #0f766e 0%, #155e75 55%, #1e3a8a 100%) !important;
        border-bottom: 4px solid #f59e0b;
        padding: 0.7rem 1.15rem;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 0.65rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.22);
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.1rem, 2.1vw, 1.65rem);
        font-weight: 800;
        line-height: 1.2;
    }
    .banner-subtitle {
        margin: 2px 0 0 0;
        color: #ccfbf1;
        font-size: clamp(0.8rem, 1.1vw, 0.95rem);
        font-weight: 600;
    }
    .station-pill {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.38);
        padding: 5px 12px;
        border-radius: 20px;
        font-weight: 800;
        font-size: 0.78rem;
        color: #ffffff;
        white-space: nowrap;
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-left: 5px solid #2b6cb0;
        border-radius: 12px;
        padding: 8px 14px;
    }
    .stButton button {
        border-radius: 10px;
        font-weight: 700;
    }
    .vitals-strip {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-left: 4px solid #0f766e;
        border-radius: 12px;
        padding: 10px 12px;
        margin-bottom: 8px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }
    .preview-card {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 14px;
        padding: 10px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
        position: sticky;
        top: 0.75rem;
    }
    .preview-hdr {
        background: linear-gradient(90deg, #0f766e, #155e75);
        color: #ffffff;
        font-size: 0.82rem;
        font-weight: 800;
        padding: 6px 12px;
        border-radius: 9px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    @media print {
        .top-banner, .stForm, .vitals-strip, .preview-hdr, .stButton, [data-testid="stExpander"], [data-testid="stMetric"] {
            display: none !important;
        }
        .preview-card {
            position: static !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
        }
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def get_logo_base64():
    for fname in _LOGO_CANDIDATES:
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                ext = fname.split(".")[-1]
                if ext == "jpg":
                    ext = "jpeg"
                return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    return ""

logo_src = get_logo_base64()
logo_html = (
    f'<img src="{logo_src}" alt="Logo" '
    f'style="width:58px;height:58px;border-radius:50%;object-fit:contain;background:#ffffff;padding:3px;box-shadow:0 2px 8px rgba(0,0,0,0.22);flex-shrink:0;" />'
    if logo_src
    else '<div style="width:58px;height:58px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

# -----------------------------------------------------------------------------
# 3. SECRETS, AUTH & ZERO-BLOCKING BACKEND SYNC
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "").strip()
OWNER_PIN = str(st.secrets.get("OWNER_PIN", "1111")).strip()
DOCTOR_PIN = str(st.secrets.get("DOCTOR_PIN", OWNER_PIN)).strip()

PHARMACY_STAFF = ["RAVI", "Kotesh"]
PHARMACY_PINS = {
    "ravi": str(st.secrets.get("RAVI_PIN", "2222")).strip(),
    "kotesh": str(st.secrets.get("KOTESH_PIN", "3333")).strip(),
}
_secret_pins = st.secrets.get("STAFF_PINS", {})
if isinstance(_secret_pins, dict):
    for k, v in _secret_pins.items():
        if str(k).strip() and str(v).strip():
            PHARMACY_PINS[str(k).strip().lower()] = str(v).strip()

@st.cache_resource(show_spinner=False)
def _get_http_session():
    sess = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_connections=8, pool_maxsize=16, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    return sess

def _parse_api_response(resp: requests.Response) -> dict:
    raw = (resp.text or "").strip()
    if not raw:
        return {"status": "error", "message": f"Empty response (HTTP {resp.status_code})"}
    try:
        data = resp.json()
        return data if isinstance(data, dict) else {"status": "error", "message": "Invalid JSON"}
    except Exception:
        return {"status": "error", "message": raw[:180]}

@st.cache_resource(show_spinner=False)
def _get_hub():
    return {"data": None, "epoch": -1, "ts": 0.0, "in_flight": False}

def _bg_fetch_hub(url: str, epoch: int):
    hub = _get_hub()
    try:
        resp = _get_http_session().post(url, json={"action": "get_all_data"}, timeout=8, allow_redirects=True)
        parsed = _parse_api_response(resp)
        if parsed.get("status") == "success":
            hub["data"] = parsed
            hub["epoch"] = epoch
            hub["ts"] = datetime.now().timestamp()
    except Exception:
        pass
    finally:
        hub["in_flight"] = False

def trigger_bg_refresh(epoch: int):
    if not APPS_SCRIPT_URL:
        return
    hub = _get_hub()
    if hub.get("in_flight"):
        return
    hub["in_flight"] = True
    threading.Thread(target=_bg_fetch_hub, args=(APPS_SCRIPT_URL, epoch), daemon=True).start()

def fetch_all_data_fast(epoch: int) -> dict:
    if not APPS_SCRIPT_URL:
        return {"status": "success", "prescriptions": [], "catalog_items": DEFAULT_MEDICINES}
    hub = _get_hub()
    now_ts = datetime.now().timestamp()
    if hub["data"] is not None:
        if hub["epoch"] != epoch or (now_ts - hub["ts"]) > 90:
            trigger_bg_refresh(epoch)
        return hub["data"]
    trigger_bg_refresh(epoch)
    return {"status": "pending", "prescriptions": [], "catalog_items": DEFAULT_MEDICINES}

def post_backend_async(payload: dict):
    if not APPS_SCRIPT_URL:
        return
    def _worker():
        try:
            resp = _get_http_session().post(APPS_SCRIPT_URL, json=payload, timeout=12, allow_redirects=True)
            parsed = _parse_api_response(resp)
            if parsed.get("status") == "success" and isinstance(parsed.get("catalog_items"), list) and len(parsed["catalog_items"]) > 0:
                hub = _get_hub()
                if isinstance(hub.get("data"), dict):
                    hub["data"]["catalog_items"] = parsed["catalog_items"]
        except Exception:
            pass
    threading.Thread(target=_worker, daemon=True).start()

def patch_hub_rx(rx_row: dict, delete_id: str = None):
    hub = _get_hub()
    data = hub.get("data")
    if not isinstance(data, dict):
        return
    rows = list(data.get("prescriptions") or [])
    if delete_id:
        rows = [r for r in rows if str(r.get("entry_id", "")) != str(delete_id)]
    elif rx_row:
        rid = str(rx_row.get("entry_id", ""))
        idx = next((i for i, r in enumerate(rows) if str(r.get("entry_id", "")) == rid), None)
        if idx is None:
            rows.append(rx_row)
        else:
            rows[idx] = rx_row
    data["prescriptions"] = rows

# -----------------------------------------------------------------------------
# 4. MEDICINE CATALOG
# -----------------------------------------------------------------------------
def _sort_meds(med_iterable) -> list:
    unique_map = {}
    for m in med_iterable:
        s = str(m or "").strip()
        if s:
            unique_map[s.casefold()] = s
    return sorted(unique_map.values(), key=lambda x: x.split(", ", 1)[-1].casefold())

def get_medicine_list() -> list:
    if isinstance(st.session_state.get("catalog_items"), list) and len(st.session_state["catalog_items"]) > 0:
        return _sort_meds(st.session_state["catalog_items"])
    hub_items = (_get_hub().get("data") or {}).get("catalog_items")
    if isinstance(hub_items, list) and len(hub_items) >= 20:
        st.session_state["catalog_items"] = _sort_meds(hub_items)
        return st.session_state["catalog_items"]
    return _sort_meds(DEFAULT_MEDICINES)

def render_medicine_manager():
    types = ["Tab", "Syp", "Inj", "Oint", "Cap", "Neb", "Sol"]
    with st.expander("💊 Medicine Collection — Add / Edit / Remove / Save", expanded=False):
        if st.session_state.get("_catalog_msg"):
            st.success(st.session_state.pop("_catalog_msg"))
        meds = get_medicine_list()
        st.caption(f"Total Medicines in Catalog: **{len(meds)}**")
        pick = st.selectbox("Search / Select Medicine", ["➕ Add New Medicine"] + meds, key="med_pick")
        is_new = pick.startswith("➕")
        if is_new:
            type0, name0 = "Tab", ""
        else:
            parts = pick.split(", ", 1)
            type0 = parts[0] if parts[0] in types else "Tab"
            name0 = parts[1] if len(parts) > 1 else parts[0]
        c1, c2 = st.columns([1, 3])
        m_type = c1.selectbox("Type", types, index=types.index(type0) if type0 in types else 0, key=f"med_type_{pick}")
        name = c2.text_input("Medicine Name", value=name0, key=f"med_name_{pick}").strip()
        b1, b2 = st.columns(2)
        save = b1.button("💾 Save Medicine", key="med_save", type="primary", use_container_width=True)
        remove = b2.button("🗑️ Delete Medicine", key="med_remove", disabled=is_new, use_container_width=True)
        if not (save or remove):
            return
        new_med = f"{m_type}, {name}"
        if save and (not name or (new_med.casefold() != pick.casefold() and new_med.casefold() in [m.casefold() for m in meds])):
            st.warning("Enter a valid medicine name that is not already in the list.")
            return

        cur_map = {m.casefold(): m for m in meds}
        if not is_new:
            cur_map.pop(pick.casefold(), None)
        if save:
            cur_map[new_med.casefold()] = new_med

        updated_list = _sort_meds(cur_map.values())
        st.session_state["catalog_items"] = updated_list
        hub = _get_hub()
        if isinstance(hub.get("data"), dict):
            hub["data"]["catalog_items"] = updated_list

        post_backend_async({
            "action": "catalog_change",
            "remove": None if is_new else pick,
            "add": new_med if save else None,
            "base_medicines": updated_list,
        })
        st.session_state["_catalog_msg"] = f"✅ {'Saved: ' + new_med if save else 'Deleted: ' + pick}"
        st.rerun()

# -----------------------------------------------------------------------------
# 5. PRESCRIPTION HELPERS & LIVE RIGHT-SIDE PREVIEW
# -----------------------------------------------------------------------------
def _parse_medicines_list(raw_meds) -> list:
    if isinstance(raw_meds, list):
        return raw_meds
    try:
        parsed = json.loads(str(raw_meds or "[]"))
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []

def _format_rx_summary_text(raw_meds) -> str:
    meds = _parse_medicines_list(raw_meds)
    if not meds:
        return "—"
    parts = []
    for m in meds:
        nm = str(m.get("name", "") or "").strip()
        ds = str(m.get("dosage", "") or "").strip()
        dy = str(m.get("days", "") or "").strip()
        if nm:
            item = nm + (f" ({ds}" + (f", {dy}" if dy else "") + ")" if ds else "")
            parts.append(item)
    return ", ".join(parts) if parts else "—"

def _fmt_vital(val, unit: str) -> str:
    v = str(val or "").strip()
    if not v or v == "-":
        return "-"
    return v if unit.lower() in v.lower() else f"{v} {unit}"

def _extract_rx_time(rx: dict) -> str:
    for fld in ("visit_time", "updated_at", "created_at"):
        raw = str(rx.get(fld, "") or "").strip()
        if "T" in raw:
            raw = raw.split("T", 1)[1]
        if " " in raw:
            raw = raw.split(" ", 1)[1]
        raw = raw.replace("Z", "").strip()
        if ":" in raw:
            parts = raw.split(":")
            try:
                hh, mm = int(parts[0]), int(parts[1][:2])
                if 0 <= hh <= 23 and 0 <= mm <= 59:
                    return datetime(2000, 1, 1, hh, mm).strftime("%I:%M %p")
            except Exception:
                pass
    return datetime.now(IST).strftime("%I:%M %p")

def get_next_token_today(rx_records: list, today_str: str) -> int:
    today_tokens = []
    for r in rx_records:
        if normalize_iso_date(r.get("date", "")) == today_str:
            try:
                t = int(float(r.get("token_no", 0) or 0))
                if t > 0:
                    today_tokens.append(t)
            except Exception:
                pass
    return (max(today_tokens) + 1) if today_tokens else 1

def _build_letterhead_html(rx: dict, auto_print: bool = False, show_print_btn: bool = True, height: int = 560):
    meds = _parse_medicines_list(rx.get("medicines_json", "[]"))
    common_days_hdr = str(rx.get("common_days", "") or "").strip()
    if not common_days_hdr and meds:
        non_stat = [
            str(m.get("days", "") or "").strip()
            for m in meds
            if str(m.get("days", "") or "").strip() and str(m.get("dosage", "") or "").strip().upper() != "STAT"
        ]
        if non_stat:
            common_days_hdr = Counter(non_stat).most_common(1)[0][0]

    med_rows_html = ""
    for idx, m in enumerate(meds, start=1):
        m_name = html.escape(str(m.get("name", "")))
        dose_text = str(m.get("dosage", "") or "").strip()
        ml_text = str(m.get("ml", "") or "").strip()
        if ml_text and ml_text not in dose_text:
            dose_text = f"{ml_text} · {dose_text}" if dose_text else ml_text
        m_days = str(m.get("days", "") or "").strip()
        m_food = str(m.get("food", "") or "").strip()
        timing_cell = f"{m_food} ({m_days})" if (m_days and common_days_hdr and m_days != common_days_hdr and dose_text.upper() != "STAT" and m_food) else m_food
        med_rows_html += f"""
        <tr>
            <td style="padding:5px 4px;">{idx}.</td>
            <td style="padding:5px 4px; font-weight:700;">{m_name}</td>
            <td style="padding:5px 4px;">{html.escape(dose_text)}</td>
            <td style="padding:5px 4px;">{html.escape(timing_cell)}</td>
        </tr>
        """

    p_name = html.escape(str(rx.get("patient_name", "") or "—"))
    p_age = html.escape(str(rx.get("age", "") or "—"))
    p_gender = html.escape(str(rx.get("gender", "") or "Male"))
    p_date = str(rx.get("date", "") or "")
    disp_date = f"{p_date[8:10]}-{p_date[5:7]}-{p_date[0:4]}" if len(p_date) >= 10 and p_date[4] == "-" else p_date
    disp_time = html.escape(_extract_rx_time(rx))
    p_token = html.escape(str(rx.get("token_no", "")))
    sign_disp = html.escape(DOCTOR_SIGN_NAME)

    bp_disp = html.escape(_fmt_vital(rx.get("bp", ""), "mmHg"))
    temp_disp = html.escape(_fmt_vital(rx.get("temp", ""), "°F"))
    pulse_disp = html.escape(str(rx.get("pulse_spo2", "") or "-").strip() or "-")
    rbs_disp = html.escape(_fmt_vital(rx.get("rbs", ""), "mg/dL"))

    diag_html = html.escape(str(rx.get("diagnosis", "") or "").strip()).replace("\n", "<br>") or "&nbsp;"
    comp_html = html.escape(str(rx.get("complaints", "") or "").strip()).replace("\n", "<br>") or "&nbsp;"
    advice_html = html.escape(str(rx.get("advice_notes", "") or "").strip()).replace("\n", "<br>")

    btn_html = (
        '<div class="no-print" style="display:flex; justify-content:flex-end; margin-bottom:6px;">'
        '<button class="print-btn" onclick="window.print()">🖨️ Print Prescription</button>'
        '</div>'
        if show_print_btn else ""
    )

    slip_html = f"""
    <!DOCTYPE html><html><head><meta charset="utf-8"><style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 6px; color: #000; background: #ffffff; }}
        .sheet-wrap {{ max-width: 820px; margin: auto; color: #000; padding: 6px 8px; }}
        .meta {{ display:flex; justify-content:space-between; font-size:12.5px; padding:6px 9px; border:1.5px solid #000; border-radius:6px; margin-bottom:6px; flex-wrap:wrap; gap:6px; }}
        .vitals {{ background:#f1f5f9; padding:6px 9px; border-radius:6px; font-size:12px; margin-bottom:6px; border:1.2px solid #475569; }}
        .clinical-box {{ border:1px solid #94a3b8; border-radius:6px; padding:6px 9px; margin-bottom:8px; font-size:12.5px; }}
        .clinical-row {{ margin-bottom:4px; padding-bottom:3px; border-bottom:1px dashed #cbd5e1; }}
        .clinical-row:last-child {{ margin-bottom:0; padding-bottom:0; border-bottom:none; }}
        .clinical-lbl {{ font-size:11px; font-weight:800; text-transform:uppercase; color:#0f766e; }}
        .split {{ display:flex; min-height:210px; padding-top:4px; }}
        .left-rx {{ width:78%; padding-right:8px; }}
        .right-adv {{ width:22%; border-left:1px solid #94a3b8; padding-left:8px; }}
        table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
        thead tr {{ border-bottom:1.5px solid #000; }}
        th {{ text-align:left; padding:4px 3px; font-size:11.5px; font-weight:800; }}
        .print-btn {{ background:#0f766e; color:#fff; border:none; padding:7px 14px; font-size:13px; font-weight:700; border-radius:8px; cursor:pointer; }}
        .sign-area {{ margin-top:34px; display:flex; justify-content:flex-end; page-break-inside:avoid; }}
        .sign-box {{ border-top:1.2px solid #000; padding-top:4px; min-width:195px; text-align:center; font-size:13px; font-weight:800; }}
        @page {{ size: A4; margin: 65mm 10mm 30mm 10mm; }}
        @media print {{ .no-print {{ display:none !important; }} body {{ padding:0; }} }}
    </style></head><body>
        {btn_html}
        <div class="sheet-wrap">
            <div class="meta">
                <div><strong>Patient:</strong> {p_name} &nbsp;|&nbsp; <strong>Age/Sex:</strong> {p_age} / {p_gender}</div>
                <div><strong>Token:</strong> #{p_token} &nbsp;|&nbsp; <strong>Date:</strong> {disp_date} &nbsp;|&nbsp; <strong>Time:</strong> {disp_time}</div>
            </div>
            <div class="vitals"><strong>Vitals:</strong> BP: <strong>{bp_disp}</strong> &bull; Temp: <strong>{temp_disp}</strong> &bull; Pulse/SpO2: <strong>{pulse_disp}</strong> &bull; RBS: <strong>{rbs_disp}</strong></div>
            <div class="clinical-box">
                <div class="clinical-row"><div class="clinical-lbl">Diagnosis</div><div>{diag_html}</div></div>
                <div class="clinical-row"><div class="clinical-lbl">Complaints</div><div>{comp_html}</div></div>
            </div>
            <div class="split">
                <div class="left-rx">
                    <div style="font-size:17px;font-weight:800;margin-bottom:4px;color:#0f766e;">℞</div>
                    <table><thead><tr><th style="width:7%;">No.</th><th style="width:45%;">Medicine / Inj Name</th><th style="width:22%;">Dosage</th><th style="width:26%;">{html.escape(common_days_hdr + " · " if common_days_hdr else "")}Timing</th></tr></thead><tbody>{med_rows_html}</tbody></table>
                </div>
                <div class="right-adv"><div style="font-size:13px;font-weight:800;margin-bottom:4px;text-decoration:underline;color:#0f766e;">Advice</div><div style="font-size:12px;line-height:1.45;">{advice_html}</div></div>
            </div>
            <div class="sign-area"><div class="sign-box">{sign_disp}</div></div>
        </div>
        {"<script>(function(){ if(window.__lgPrinted) return; window.__lgPrinted=true; setTimeout(function(){ window.print(); }, 400); })();</script>" if auto_print else ""}
    </body></html>
    """
    components.html(slip_html, height=height, scrolling=True)

def render_letterhead_prescription_print(rx: dict, auto_print: bool = False):
    _build_letterhead_html(rx, auto_print=auto_print, show_print_btn=True, height=540)

def render_live_doctor_preview(token_no: int, disp_date: str, disp_time: str, sign_name: str, initial_rx: dict = None):
    init_json = json.dumps(initial_rx or {"days": 5, "lines": [], "auto_print": False}).replace("</", "<\\/")
    live_html = f"""
    <!DOCTYPE html><html><head><meta charset="utf-8"><style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 6px; color: #000; background: #ffffff; }}
        .sheet-wrap {{ max-width: 820px; margin: auto; color: #000; padding: 6px 8px; }}
        .meta {{ display:flex; justify-content:space-between; font-size:12.5px; padding:6px 9px; border:1.5px solid #000; border-radius:6px; margin-bottom:6px; flex-wrap:wrap; gap:6px; }}
        .vitals {{ background:#f1f5f9; padding:6px 9px; border-radius:6px; font-size:12px; margin-bottom:6px; border:1.2px solid #475569; }}
        .clinical-box {{ border:1px solid #94a3b8; border-radius:6px; padding:6px 9px; margin-bottom:8px; font-size:12.5px; }}
        .clinical-row {{ margin-bottom:4px; padding-bottom:3px; border-bottom:1px dashed #cbd5e1; }}
        .clinical-row:last-child {{ margin-bottom:0; padding-bottom:0; border-bottom:none; }}
        .clinical-lbl {{ font-size:11px; font-weight:800; text-transform:uppercase; color:#0f766e; }}
        .split {{ display:flex; min-height:220px; padding-top:4px; }}
        .left-rx {{ width:78%; padding-right:8px; }}
        .right-adv {{ width:22%; border-left:1px solid #94a3b8; padding-left:8px; }}
        table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
        thead tr {{ border-bottom:1.5px solid #000; }}
        th {{ text-align:left; padding:4px 3px; font-size:11.5px; font-weight:800; }}
        .print-btn {{ background:#0f766e; color:#fff; border:none; padding:6px 12px; font-size:12px; font-weight:700; border-radius:8px; cursor:pointer; }}
        .sign-area {{ margin-top:34px; display:flex; justify-content:flex-end; }}
        .sign-box {{ border-top:1.2px solid #000; padding-top:4px; min-width:195px; text-align:center; font-size:13px; font-weight:800; }}
        @page {{ size: A4; margin: 65mm 10mm 30mm 10mm; }}
        @media print {{ .no-print {{ display:none !important; }} }}
    </style></head><body>

        <div class="sheet-wrap">
            <div class="meta">
                <div><strong>Patient:</strong> <span id="lp_name">—</span> &nbsp;|&nbsp; <strong>Age/Sex:</strong> <span id="lp_age">—</span> / <span id="lp_sex">Male</span></div>
                <div><strong>Token:</strong> #{token_no} &nbsp;|&nbsp; <strong>Date:</strong> {html.escape(disp_date)} &nbsp;|&nbsp; <strong>Time:</strong> {html.escape(disp_time)}</div>
            </div>
            <div class="vitals"><strong>Vitals:</strong> BP: <strong id="lp_bp">-</strong> &bull; Temp: <strong id="lp_temp">-</strong> &bull; Pulse/SpO2: <strong id="lp_pulse">-</strong> &bull; RBS: <strong id="lp_rbs">-</strong></div>
            <div class="clinical-box">
                <div class="clinical-row"><div class="clinical-lbl">Diagnosis</div><div id="lp_diag">&nbsp;</div></div>
                <div class="clinical-row"><div class="clinical-lbl">Complaints</div><div id="lp_comp">&nbsp;</div></div>
            </div>
            <div class="split">
                <div class="left-rx">
                    <div style="font-size:17px;font-weight:800;margin-bottom:4px;color:#0f766e;">℞</div>
                    <table><thead><tr><th style="width:7%;">No.</th><th style="width:45%;">Medicine / Inj Name</th><th style="width:22%;">Dosage</th><th style="width:26%;" id="lp_timing_hdr">5 Days · Timing</th></tr></thead><tbody id="lp_meds_body"></tbody></table>
                </div>
                <div class="right-adv"><div style="font-size:13px;font-weight:800;margin-bottom:4px;text-decoration:underline;color:#0f766e;">Advice</div><div style="font-size:12px;line-height:1.45;" id="lp_adv"></div></div>
            </div>
            <div class="sign-area"><div class="sign-box">{html.escape(sign_name)}</div></div>
        </div>
        <script>
        let latestRxPayload = {init_json};
        function esc(s) {{ return String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }}
        function fmtVital(val, unit) {{
            const v = String(val||"").trim();
            if (!v || v === "-") return "-";
            return v.toLowerCase().includes(unit.toLowerCase()) ? v : (v + " " + unit);
        }}
        function readParentVal(ariaLabel) {{
            try {{
                const doc = window.parent.document;
                const el = doc.querySelector('input[aria-label="' + ariaLabel + '"]') || doc.querySelector('textarea[aria-label="' + ariaLabel + '"]');
                return el ? (el.value || "") : "";
            }} catch(e) {{ return null; }}
        }}
        function readParentSex() {{
            try {{
                const sel = window.parent.document.querySelector('div[data-testid="stSelectbox"]');
                if (!sel) return null;
                const txt = (sel.innerText || "").trim();
                if (txt.includes("Female")) return "Female";
                if (txt.includes("Other")) return "Other";
                return "Male";
            }} catch(e) {{ return null; }}
        }}
        function renderMedsTable(parsed) {{
            const cDays = parseInt((parsed && parsed.days) || 5, 10) || 5;
            const cDaysHdr = cDays === 1 ? "1 Day" : (cDays + " Days");
            document.getElementById("lp_timing_hdr").textContent = cDaysHdr + " · Timing";
            const tbody = document.getElementById("lp_meds_body");
            let rowsHtml = "", idx = 0;
            ((parsed && parsed.lines) || []).forEach(line => {{
                const nm = String(line.name || "").trim();
                if (!nm) return;
                idx += 1;
                let dos = String(line.dosage || "").trim();
                const ml = String(line.ml || "").trim();
                if (ml && !dos.includes(ml)) dos = dos ? (ml + " · " + dos) : ml;
                const cd = String(line.custom_days || "").replace(/\\D/g, "");
                const dStr = cd ? (parseInt(cd,10)===1?"1 Day":(parseInt(cd,10)+" Days")) : (dos.toUpperCase()==="STAT"?"1 Day":cDaysHdr);
                const food = String(line.food || "").trim();
                const timingCell = (dStr && dStr !== cDaysHdr && dos.toUpperCase() !== "STAT" && food) ? (food + " (" + dStr + ")") : food;
                rowsHtml += '<tr><td style="padding:5px 3px;">' + idx + '.</td><td style="padding:5px 3px;font-weight:700;">' + esc(nm) + '</td><td style="padding:5px 3px;">' + esc(dos) + '</td><td style="padding:5px 3px;">' + esc(timingCell) + '</td></tr>';
            }});
            tbody.innerHTML = rowsHtml;
        }}
        function updateLivePreview() {{
            const pName = readParentVal("Patient Name*");
            const ptName = (pName !== null ? pName : (latestRxPayload.patient_name || "")).trim();
            const pAge = readParentVal("Age");
            const ptAge = (pAge !== null ? pAge : (latestRxPayload.age || "")).trim();
            const pSex = readParentSex();
            const ptSex = pSex || latestRxPayload.gender || "Male";

            const pBp = readParentVal("BP");
            const bp = pBp !== null ? pBp : (latestRxPayload.bp || "");
            const pTmp = readParentVal("Temp");
            const temp = pTmp !== null ? pTmp : (latestRxPayload.temp || "");
            const pPls = readParentVal("Pulse/SpO2");
            const pulse = (pPls !== null ? pPls : (latestRxPayload.pulse_spo2 || "")).trim() || "-";
            const pRbs = readParentVal("RBS");
            const rbs = pRbs !== null ? pRbs : (latestRxPayload.rbs || "");

            const pDiag = readParentVal("Diagnosis");
            const diag = (pDiag !== null ? pDiag : (latestRxPayload.diagnosis || "")).trim();
            const pComp = readParentVal("Complaints");
            const comp = (pComp !== null ? pComp : (latestRxPayload.complaints || "")).trim();
            const pAdv = readParentVal("Advice");
            const adv = (pAdv !== null ? pAdv : (latestRxPayload.advice_notes || "")).trim();

            document.getElementById("lp_name").textContent = ptName || "—";
            document.getElementById("lp_age").textContent = ptAge || "—";
            document.getElementById("lp_sex").textContent = ptSex || "Male";
            document.getElementById("lp_bp").textContent = fmtVital(bp, "mmHg");
            document.getElementById("lp_temp").textContent = fmtVital(temp, "°F");
            document.getElementById("lp_pulse").textContent = pulse;
            document.getElementById("lp_rbs").textContent = fmtVital(rbs, "mg/dL");
            document.getElementById("lp_diag").innerHTML = diag ? esc(diag).replace(/\\n/g, "<br>") : "&nbsp;";
            document.getElementById("lp_comp").innerHTML = comp ? esc(comp).replace(/\\n/g, "<br>") : "&nbsp;";
            document.getElementById("lp_adv").innerHTML = adv ? esc(adv).replace(/\\n/g, "<br>") : "";

            const rxRaw = readParentVal("RX_DATA_SYNC");
            if (rxRaw) {{
                try {{
                    const parsed = JSON.parse(rxRaw);
                    latestRxPayload = Object.assign({{}}, latestRxPayload, parsed);
                }} catch(e) {{}}
            }}
            renderMedsTable(latestRxPayload);
        }}
        window.addEventListener("message", function(ev) {{
            const d = ev && ev.data;
            if (d && d.type === "LG_RX_LIVE" && d.payload) {{
                latestRxPayload = Object.assign({{}}, latestRxPayload, d.payload);
                updateLivePreview();
            }} else if (d && d.type === "LG_TRIGGER_PRINT") {{
                updateLivePreview();
                setTimeout(function() {{ window.print(); }}, 120);
            }}
        }});
        setInterval(updateLivePreview, 120);
        updateLivePreview();
        if (latestRxPayload && latestRxPayload.auto_print) {{
            setTimeout(function() {{ window.print(); }}, 350);
        }}
        </script>
    </body></html>
    """
    components.html(live_html, height=620, scrolling=True)

# -----------------------------------------------------------------------------
# 6. STATION ROUTING
# -----------------------------------------------------------------------------
qp = st.query_params
station_raw = str(qp.get("station", qp.get("desk", ""))).strip().lower()
is_doctor_desk = station_raw not in ("pharmacy", "pharm", "counter")

st.markdown(f"""
<style>
@keyframes lgSpin {{ to {{ transform: rotate(360deg); }} }}
#lg_net_spinner {{
    display: none;
    align-items: center;
    gap: 6px;
    background: #fef3c7;
    border: 1.5px solid #d97706;
    padding: 5px 11px;
    border-radius: 16px;
    font-size: 0.78rem;
    font-weight: 800;
    color: #92400e;
    white-space: nowrap;
}}
body.lg-busy #lg_net_spinner,
body:has([data-testid="stStatusWidget"]) #lg_net_spinner,
body:has([data-testid="stAppViewBlockContainer"][data-test-script-state="running"]) #lg_net_spinner {{
    display: inline-flex;
}}
[data-testid="stStatusWidget"] {{ opacity: 0 !important; pointer-events: none !important; }}
</style>
<div class="top-banner">
    {logo_html}
    <div style="flex:1;min-width:0;">
        <div class="banner-title">{html.escape(CLINIC_NAME)}</div>
        <div class="banner-subtitle">{html.escape(CLINIC_ADDRESS)}</div>
    </div>
    <div id="lg_net_spinner">
        <span style="display:inline-block;width:12px;height:12px;border:2px solid #92400e;border-top-color:transparent;border-radius:50%;animation:lgSpin 0.8s linear infinite;"></span>
        <span>Saving / Syncing...</span>
    </div>
    <div class="station-pill">{"DOCTOR DESK" if is_doctor_desk else "PHARMACY DESK"}</div>
</div>
<script>
(function(){{
    try {{
        const doc = window.parent.document;
        const markBusy = () => doc.body.classList.add("lg-busy");
        const clearBusy = () => setTimeout(() => doc.body.classList.remove("lg-busy"), 600);
        doc.addEventListener("click", (e) => {{
            if (e.target && e.target.closest("button")) markBusy();
        }}, true);
        doc.addEventListener("submit", markBusy, true);
        const obs = new MutationObserver(() => {{
            const running = doc.querySelector('[data-testid="stAppViewBlockContainer"][data-test-script-state="running"], [data-testid="stStatusWidget"]');
            if (running) markBusy();
            else clearBusy();
        }});
        obs.observe(doc.body, {{ attributes: true, subtree: true, attributeFilter: ["data-test-script-state"] }});
    }} catch(e) {{}}
}})();
</script>
""", unsafe_allow_html=True)

epoch = int(st.session_state.get("_remote_epoch", 0))
remote_data = fetch_all_data_fast(epoch)
if "catalog_items" not in st.session_state or len(st.session_state["catalog_items"]) < 20:
    st.session_state["catalog_items"] = _sort_meds(DEFAULT_MEDICINES)

if "clinic_rx_list" not in st.session_state or st.session_state.get("_rx_epoch") != epoch:
    if remote_data.get("status") == "success":
        st.session_state["clinic_rx_list"] = list(remote_data.get("prescriptions", []) or [])
        remote_items = remote_data.get("catalog_items")
        if isinstance(remote_items, list) and len(remote_items) >= 20:
            st.session_state["catalog_items"] = _sort_meds(remote_items)
        st.session_state["_rx_epoch"] = epoch
    elif "clinic_rx_list" not in st.session_state:
        st.session_state["clinic_rx_list"] = []

rx_list = st.session_state["clinic_rx_list"]
today_s = today_ist().strftime("%Y-%m-%d")

# =============================================================================
# SECTION 1: DOCTOR DESK
# =============================================================================
if is_doctor_desk:
    if not st.session_state.get("doctor_authed", False):
        _, c_mid, _ = st.columns([1.2, 1.6, 1.2])
        with c_mid:
            with st.form("doc_login_form", clear_on_submit=False):
                st.markdown("### 🩺 Doctor Desk Login")
                st.text_input("Doctor Name", value=DOCTOR_NAME, disabled=True)
                d_pin = st.text_input("Doctor PIN", type="password", placeholder="••••", key="doc_pin_inp")
                if st.form_submit_button("Login to Doctor Desk", type="primary", use_container_width=True):
                    if d_pin.strip() == DOCTOR_PIN or d_pin.strip() == OWNER_PIN:
                        st.session_state["doctor_authed"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Doctor PIN.")
        st.stop()

    next_tok = get_next_token_today(rx_list, today_s)
    today_count = sum(1 for r in rx_list if normalize_iso_date(r.get("date", "")) == today_s)

    m1, m2, m3, m4 = st.columns([1.5, 1.5, 1.0, 1.0], vertical_alignment="center")
    m1.metric("Today's Patients", today_count)
    m2.metric("Next Token", f"#{next_tok}")
    with m3:
        if st.button("🔄 Sync", key="doc_ref_btn", use_container_width=True):
            _get_hub()["data"] = None
            st.session_state["_remote_epoch"] = epoch + 1
            st.rerun()
    with m4:
        if st.button("Logout", key="doc_out_btn", use_container_width=True):
            st.session_state["doctor_authed"] = False
            st.rerun()

    render_medicine_manager()

    if st.session_state.get("_doc_msg"):
        st.success(st.session_state.pop("_doc_msg"))

    fver = int(st.session_state.get("_doc_fver", 0))
    rx_key = f"doc_rx_v{fver}"
    default_lines = [
        {"name": "", "dosage": "", "food": "", "ml": "", "custom_days": ""},
        {"name": "", "dosage": "", "food": "", "ml": "", "custom_days": ""},
        {"name": "", "dosage": "", "food": "", "ml": "", "custom_days": ""},
        {"name": "", "dosage": "", "food": "", "ml": "", "custom_days": ""},
    ]

    col_entry, col_preview = st.columns([1.15, 1.0], gap="medium")

    with col_entry:
        with st.form(f"doc_form_{rx_key}", clear_on_submit=False):
            st.markdown('<div class="vitals-strip">', unsafe_allow_html=True)
            p1, p2, p3, p4 = st.columns([2.2, 0.9, 1.0, 1.5])
            pt_name = p1.text_input("Patient Name*", placeholder="Patient full name", key=f"d_pt_{rx_key}")
            pt_age = p2.text_input("Age", placeholder="42 Y", key=f"d_age_{rx_key}")
            pt_gender = p3.selectbox("Sex", ["Male", "Female", "Other"], key=f"d_sex_{rx_key}")
            doc_name = p4.text_input("Doctor", value=DOCTOR_NAME, key=f"d_doc_{rx_key}")

            v1, v2, v3, v4 = st.columns(4)
            pt_bp = v1.text_input("BP", placeholder="120/80", key=f"d_bp_{rx_key}")
            pt_temp = v2.text_input("Temp", placeholder="98.6", key=f"d_tmp_{rx_key}")
            pt_pulse = v3.text_input("Pulse/SpO2", placeholder="78/99%", key=f"d_pls_{rx_key}")
            pt_rbs = v4.text_input("RBS", placeholder="110", key=f"d_rbs_{rx_key}")
            st.markdown('</div>', unsafe_allow_html=True)

            dc1, dc2 = st.columns(2)
            pt_diag = dc1.text_area("Diagnosis", height=54, placeholder="Diagnosis...", key=f"d_diag_{rx_key}")
            pt_comp = dc2.text_area("Complaints", height=54, placeholder="Symptoms...", key=f"d_comp_{rx_key}")

            init_payload = json.dumps({"days": 5, "lines": default_lines})
            rx_json_raw = st.text_input("RX_DATA_SYNC", value=init_payload, key=f"rx_sync_{rx_key}", label_visibility="collapsed")
            st.markdown("""<style>div[data-testid="stTextInput"]:has(input[aria-label="RX_DATA_SYNC"]){position:absolute!important;left:-9999px!important;opacity:0!important;}</style>""", unsafe_allow_html=True)
            safe_b64 = base64.b64encode(init_payload.encode("utf-8")).decode("utf-8")
            med_catalog_json = json.dumps(get_medicine_list()).replace("</", "<\\/")

            components.html(f"""
            <!DOCTYPE html><html><head><meta charset="utf-8"><style>
                *{{box-sizing:border-box;font-family:Arial,sans-serif;}}
                body{{margin:0;padding:2px;background:transparent;color:#0f172a;}}
                .rx-top-bar{{background:#f0fdfa;border:1px solid #99f6e4;border-radius:10px;padding:7px 9px;margin-bottom:6px;}}
                .rx-bar-row{{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-bottom:5px;}}
                .rx-bar-row:last-child{{margin-bottom:0;}}
                .rx-grp-lbl{{font-size:11px;font-weight:800;color:#0f766e;text-transform:uppercase;}}
                .pill{{background:#fff;border:1px solid #94a3b8;border-radius:6px;padding:3px 7px;font-size:11.5px;font-weight:700;cursor:pointer;}}
                .pill.selected{{background:#0f766e;border-color:#0f766e;color:#fff;}}
                .rx-line-row{{display:flex;align-items:center;gap:5px;padding:4px 6px;margin-bottom:4px;border-bottom:1px solid #cbd5e1;border-radius:6px;background:#fff;}}
                .rx-line-row.active-line{{background:#ccfbf1;outline:1.5px solid #0f766e;}}
                .med-inp{{flex:1;min-width:120px;background:transparent;border:none;border-bottom:1px dashed #94a3b8;font-size:13px;font-weight:700;padding:2px 4px;outline:none;color:#0f172a;}}
                .badge{{background:#f1f5f9;border:1px solid #94a3b8;font-size:11px;font-weight:700;padding:2px 6px;border-radius:5px;}}
                .days-inp{{width:46px;background:#f1f5f9;border:1px solid #94a3b8;font-size:11px;font-weight:700;padding:2px 3px;border-radius:5px;text-align:center;}}
                .add-btn{{margin-top:4px;background:#f0fdfa;border:1px dashed #0f766e;color:#0f766e;font-size:12px;font-weight:800;padding:4px 10px;border-radius:7px;cursor:pointer;}}
                .drop-item:hover{{background:#ccfbf1;color:#0f766e;}}
            </style></head><body>
                <div class="rx-top-bar">
                    <div class="rx-bar-row" style="justify-content:space-between;border-bottom:1px dashed #99f6e4;padding-bottom:4px;">
                        <span class="rx-grp-lbl">Quick Pick ({len(get_medicine_list())}):</span>
                        <div style="position:relative;flex:1;max-width:320px;">
                            <input type="text" id="medSearch" placeholder="Type letter/name (Dolo, Pan...)" autocomplete="off" style="width:100%;border:1.5px solid #0f766e;border-radius:6px;padding:4px 8px;font-size:12.5px;font-weight:700;" />
                            <div id="medDrop" style="display:none;position:absolute;top:30px;left:0;right:0;max-height:175px;overflow-y:auto;background:#fff;border:1.5px solid #0f766e;border-radius:6px;z-index:9999;box-shadow:0 6px 16px rgba(0,0,0,0.15);"></div>
                        </div>
                    </div>
                    <div class="rx-bar-row">
                        <span class="rx-grp-lbl">Dose:</span>
                        <div id="dosageRadios" style="display:inline-flex;flex-wrap:wrap;gap:3px;"></div>
                        <div style="margin-left:auto;display:inline-flex;align-items:center;gap:3px;background:#fff;border:1.5px solid #0f766e;border-radius:6px;padding:1px 6px;">
                            <input type="number" id="commonDays" min="1" max="90" value="5" style="width:34px;border:none;font-weight:800;text-align:center;" />
                            <span style="font-size:11px;font-weight:800;color:#0f766e;">d</span>
                        </div>
                    </div>
                    <div class="rx-bar-row">
                        <span class="rx-grp-lbl">Time:</span>
                        <div id="timingRadios" style="display:inline-flex;flex-wrap:wrap;gap:3px;"></div>
                    </div>
                </div>
                <div id="linesWrap" style="max-height:210px;overflow-y:auto;padding:2px 4px 2px 0;"></div>
                <button type="button" class="add-btn" onclick="addLine()">+ Add Line</button>
                <script>
                const DOSAGE_OPTS = ["1-1-1","1-0-1","1-0-0","0-0-1","0-1-0","STAT"];
                const TIMING_OPTS = ["After Food","Before Food","IM","IV","IM / IV","SOS"];
                const MED_CATALOG = {med_catalog_json};
                let state = {{days:5,lines:[{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}}]}};
                try {{ const d = JSON.parse(atob("{safe_b64}")); if(d && Array.isArray(d.lines)) state = d; }} catch(e){{}}
                let activeIdx = 0;
                function readFields(){{
                    try{{
                        const doc = window.parent.document;
                        const g = (lbl) => {{
                            const el = doc.querySelector('input[aria-label="' + lbl + '"]') || doc.querySelector('textarea[aria-label="' + lbl + '"]');
                            return el ? (el.value || "") : "";
                        }};
                        const sel = doc.querySelector('div[data-testid="stSelectbox"]');
                        const stxt = sel ? (sel.innerText || "") : "";
                        const sex = stxt.includes("Female") ? "Female" : (stxt.includes("Other") ? "Other" : "Male");
                        return {{
                            patient_name: g("Patient Name*"),
                            age: g("Age"),
                            gender: sex,
                            bp: g("BP"),
                            temp: g("Temp"),
                            pulse_spo2: g("Pulse/SpO2"),
                            rbs: g("RBS"),
                            diagnosis: g("Diagnosis"),
                            complaints: g("Complaints"),
                            advice_notes: g("Advice")
                        }};
                    }}catch(e){{ return {{}}; }}
                }}
                function syncParent(){{
                    const payload = Object.assign({{}}, state, readFields());
                    try{{ window.parent.postMessage({{type:"LG_RX_LIVE", payload:payload}}, "*"); }}catch(e){{}}
                    try{{
                        const inp = window.parent.document.querySelector('input[aria-label="RX_DATA_SYNC"]');
                        if(inp){{
                            const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,"value").set;
                            setter.call(inp, JSON.stringify(state));
                            inp.dispatchEvent(new Event("input",{{bubbles:true}}));
                            inp.dispatchEvent(new Event("change",{{bubbles:true}}));
                        }}
                    }}catch(e){{}}
                }}
                function renderRadios(){{
                    const cur = state.lines[activeIdx] || {{}};
                    const dr = document.getElementById("dosageRadios"); dr.innerHTML = "";
                    DOSAGE_OPTS.forEach(v => {{
                        const b = document.createElement("div");
                        b.className = "pill" + (cur.dosage===v?" selected":"");
                        b.textContent = v;
                        b.onclick = () => {{ cur.dosage = cur.dosage===v?"":v; renderAll(); syncParent(); }};
                        dr.appendChild(b);
                    }});
                    const tr = document.getElementById("timingRadios"); tr.innerHTML = "";
                    TIMING_OPTS.forEach(v => {{
                        const b = document.createElement("div");
                        b.className = "pill" + (cur.food===v?" selected":"");
                        b.textContent = v;
                        b.onclick = () => {{ cur.food = cur.food===v?"":v; renderAll(); syncParent(); }};
                        tr.appendChild(b);
                    }});
                    ["5 ml","10 ml","15 ml","20 ml"].forEach(v => {{
                        const b = document.createElement("div");
                        b.className = "pill" + (cur.ml===v?" selected":"");
                        b.textContent = v;
                        b.onclick = () => {{ cur.ml = cur.ml===v?"":v; renderAll(); syncParent(); }};
                        tr.appendChild(b);
                    }});
                    document.getElementById("commonDays").value = state.days || 5;
                }}
                function setActiveRow(idx){{
                    activeIdx = idx;
                    document.querySelectorAll(".rx-line-row").forEach((r, i) => {{
                        if(i === idx) r.classList.add("active-line");
                        else r.classList.remove("active-line");
                    }});
                    renderRadios();
                }}
                function renderLines(){{
                    const wrap = document.getElementById("linesWrap"); wrap.innerHTML = "";
                    if (!state.lines.length) state.lines.push({{name:"",dosage:"",food:"",ml:"",custom_days:""}});
                    state.lines.forEach((line, idx) => {{
                        const row = document.createElement("div");
                        row.className = "rx-line-row" + (idx===activeIdx?" active-line":"");
                        row.style.cssText = "padding:7px 8px;margin-bottom:6px;gap:8px;";
                        row.onclick = () => {{ if(activeIdx !== idx) setActiveRow(idx); }};
                        const num = document.createElement("span"); num.textContent = (idx+1)+"."; num.style.cssText="font-weight:800;color:#1e3a4c;width:22px;";
                        const inp = document.createElement("input"); inp.className="med-inp"; inp.placeholder="Medicine / Inj Name..."; inp.value=line.name||"";
                        inp.style.cssText = "padding:4px 6px;font-size:13px;";
                        inp.onfocus = () => {{ if(activeIdx !== idx) setActiveRow(idx); }};
                        inp.oninput = (e) => {{ state.lines[idx].name = e.target.value; syncParent(); }};
                        inp.onkeydown = (e) => {{
                            if (e.key === "Tab" && !e.shiftKey) {{
                                e.preventDefault();
                                let nextIdx = idx + 1;
                                if (nextIdx >= state.lines.length) {{
                                    state.lines.push({{name:"",dosage:"",food:"",ml:"",custom_days:""}});
                                }}
                                activeIdx = nextIdx;
                                renderAll();
                                syncParent();
                                setTimeout(() => {{
                                    const allInps = document.querySelectorAll(".med-inp");
                                    if (allInps[nextIdx]) {{ allInps[nextIdx].focus(); allInps[nextIdx].scrollIntoView({{block:"nearest"}}); }}
                                }}, 25);
                            }}
                        }};
                        const dBadge = document.createElement("span"); dBadge.className="badge"; dBadge.style.cssText="padding:3px 8px;"; dBadge.textContent=[line.ml,line.dosage].filter(Boolean).join("·")||"Dose";
                        const tBadge = document.createElement("span"); tBadge.className="badge"; tBadge.style.cssText="padding:3px 8px;"; tBadge.textContent=line.food||"Time";
                        const cDays = document.createElement("input"); cDays.className="days-inp"; cDays.style.cssText="width:52px;padding:3px 4px;"; cDays.placeholder=(state.days||5)+"d"; cDays.value=line.custom_days||""; cDays.tabIndex=-1;
                        cDays.oninput = (e) => {{ state.lines[idx].custom_days = e.target.value; syncParent(); }};
                        const delBtn = document.createElement("button");
                        delBtn.type = "button";
                        delBtn.textContent = "✕";
                        delBtn.title = "Remove line";
                        delBtn.style.cssText = "border:none;background:#fee2e2;color:#991b1b;font-weight:800;border-radius:6px;padding:2px 7px;cursor:pointer;";
                        delBtn.onclick = (ev) => {{
                            ev.stopPropagation();
                            state.lines.splice(idx, 1);
                            if (!state.lines.length) state.lines.push({{name:"",dosage:"",food:"",ml:"",custom_days:""}});
                            activeIdx = Math.min(activeIdx, state.lines.length - 1);
                            renderAll();
                            syncParent();
                        }};
                        row.append(num, inp, dBadge, tBadge, cDays, delBtn);
                        wrap.appendChild(row);
                    }});
                }}
                function renderAll(){{ renderRadios(); renderLines(); }}
                function addLine(){{
                    state.lines.push({{name:"",dosage:"",food:"",ml:"",custom_days:""}});
                    activeIdx = state.lines.length - 1;
                    renderAll();
                    syncParent();
                    const wrap = document.getElementById("linesWrap");
                    if (wrap) wrap.scrollTop = wrap.scrollHeight;
                }}
                document.getElementById("commonDays").oninput = (e) => {{ const v = parseInt(e.target.value,10); state.days = (!isNaN(v)&&v>0)?v:5; syncParent(); }};
                const sInp = document.getElementById("medSearch"), drop = document.getElementById("medDrop");
                function showMatches(qStr){{
                    const q = (qStr||"").trim().toLowerCase();
                    const matches = !q ? MED_CATALOG : MED_CATALOG.filter(m => m.toLowerCase().includes(q));
                    drop.innerHTML = "";
                    matches.slice(0, 120).forEach(m => {{
                        const div = document.createElement("div");
                        div.className = "drop-item";
                        div.style.cssText="padding:5px 9px;font-size:12px;font-weight:700;cursor:pointer;border-bottom:1px solid #e2e8f0;";
                        div.textContent = m;
                        div.onmousedown = (ev) => {{
                            ev.preventDefault();
                            let tIdx = state.lines.findIndex(l => !(l.name||"").trim());
                            if(tIdx === -1){{ state.lines.push({{name:m,dosage:"",food:"",ml:"",custom_days:""}}); tIdx = state.lines.length-1; }}
                            else state.lines[tIdx].name = m;
                            activeIdx = tIdx; renderAll(); syncParent(); sInp.value=""; drop.style.display="none";
                        }};
                        drop.appendChild(div);
                    }});
                    drop.style.display = matches.length ? "block" : "none";
                }}
                sInp.onfocus = () => showMatches(sInp.value);
                sInp.oninput = (e) => showMatches(e.target.value);
                sInp.onblur = () => setTimeout(() => drop.style.display="none", 160);
                setInterval(syncParent, 250);
                renderAll();
                </script>
            </body></html>
            """, height=355, scrolling=False)

            advice_notes = st.text_area("Advice", height=54, placeholder="• CBC, RBS • Review after 5 days", key=f"d_adv_{rx_key}")


    def _build_clean_meds(raw_json):
        try:
            parsed = json.loads(str(raw_json or "{}"))
        except Exception:
            parsed = {"days": 5, "lines": []}
        c_days = int(parsed.get("days", 5) or 5)
        c_days_str = f"{c_days} Day" if c_days == 1 else f"{c_days} Days"
        out = []
        for row in (parsed.get("lines") or []):
            nm = str(row.get("name", "") or "").strip()
            if not nm:
                continue
            dos = str(row.get("dosage", "") or "").strip()
            ml = str(row.get("ml", "") or "").strip()
            if ml and ml not in dos:
                dos = f"{ml} · {dos}" if dos else ml
            cd = "".join(ch for ch in str(row.get("custom_days", "") or "") if ch.isdigit())
            days_str = (f"{int(cd)} Day" if int(cd) == 1 else f"{int(cd)} Days") if cd else ("1 Day" if dos.upper() == "STAT" else c_days_str)
            out.append({"name": nm, "dosage": dos, "days": days_str, "food": str(row.get("food", "") or "").strip()})
        return out, c_days_str

    print_sub = False
    fwd_sub = False
    if print_sub or fwd_sub:
        clean_meds, c_days_str = _build_clean_meds(rx_json_raw)
        is_fwd = bool(fwd_sub)
        new_rx = {
            "entry_id": f"RX-{today_s.replace('-', '')}-{next_tok}",
            "token_no": next_tok,
            "date": today_s,
            "patient_name": pt_name.strip() or f"Patient #{next_tok}",
            "age": pt_age.strip(),
            "gender": pt_gender,
            "doctor_name": doc_name.strip() or DOCTOR_NAME,
            "bp": pt_bp.strip(),
            "temp": pt_temp.strip(),
            "pulse_spo2": pt_pulse.strip(),
            "rbs": pt_rbs.strip(),
            "diagnosis": pt_diag.strip(),
            "complaints": pt_comp.strip(),
            "common_days": c_days_str,
            "medicines_json": clean_meds,
            "advice_notes": advice_notes.strip(),
            "status": "FORWARDED_TO_PHARMACY" if is_fwd else "PRINTED",
            "created_at": now_ist_str(),
            "updated_at": now_ist_str(),
        }
        st.session_state["clinic_rx_list"] = rx_list + [new_rx]
        patch_hub_rx(new_rx)
        st.session_state["_doc_fver"] = fver + 1
        if is_fwd:
            st.session_state.pop("doc_print_preview", None)
            st.session_state["_doc_msg"] = f"✅ Token #{next_tok} ({new_rx['patient_name']}) forwarded to Pharmacy Desk!"
        else:
            st.session_state.pop("doc_print_preview", None)
            st.session_state["_auto_trigger_print"] = True
            st.session_state["_doc_msg"] = f"🖨️ Token #{next_tok} ({new_rx['patient_name']}) saved & print triggered!"
        post_backend_async({"action": "doctor_forward_pharmacy" if is_fwd else "save_prescription", **new_rx})
        st.rerun()

    with col_preview:
        st.markdown('<div class="preview-card"><div class="preview-hdr"><span>📄 Live Letterhead Preview</span><span>A4</span></div>', unsafe_allow_html=True)
        pending_print_rx = st.session_state.get("_pending_print_rx")
        if pending_print_rx:
            st.info(f"🖨️ Token #{pending_print_rx.get('token_no')} Print Sheet సిద్ధంగా ఉంది. Print OK చేసిన తర్వాత **Confirm Print & Save** నొక్కండి (అప్పుడే Token సేవ్ అవుతుంది).")
            render_letterhead_prescription_print(pending_print_rx, auto_print=True)
            c_ok, c_cancel = st.columns(2)
            if c_ok.button("✅ Confirm Print & Save", type="primary", key=f"confirm_save_{rx_key}", use_container_width=True):
                saved_rx = dict(pending_print_rx)
                saved_rx["status"] = "PRINTED"
                saved_rx["created_at"] = now_ist_str()
                saved_rx["updated_at"] = now_ist_str()
                st.session_state["clinic_rx_list"] = st.session_state["clinic_rx_list"] + [saved_rx]
                patch_hub_rx(saved_rx)
                st.session_state.pop("_pending_print_rx", None)
                st.session_state["_doc_fver"] = fver + 1
                st.session_state["_doc_msg"] = f"✅ Token #{saved_rx['token_no']} ({saved_rx['patient_name']}) saved!"
                post_backend_async({"action": "save_prescription", **saved_rx})
                st.rerun()
            if c_cancel.button("❌ Cancel Print", key=f"cancel_print_{rx_key}", use_container_width=True):
                st.session_state.pop("_pending_print_rx", None)
                st.rerun()
        else:
            live_seed = {
                "days": 5,
                "lines": [],
                "patient_name": st.session_state.get(f"d_pt_{rx_key}", ""),
                "age": st.session_state.get(f"d_age_{rx_key}", ""),
                "gender": st.session_state.get(f"d_sex_{rx_key}", "Male"),
                "bp": st.session_state.get(f"d_bp_{rx_key}", ""),
                "temp": st.session_state.get(f"d_tmp_{rx_key}", ""),
                "pulse_spo2": st.session_state.get(f"d_pls_{rx_key}", ""),
                "rbs": st.session_state.get(f"d_rbs_{rx_key}", ""),
                "diagnosis": st.session_state.get(f"d_diag_{rx_key}", ""),
                "complaints": st.session_state.get(f"d_comp_{rx_key}", ""),
                "advice_notes": st.session_state.get(f"d_adv_{rx_key}", ""),
                "auto_print": False,
            }
            render_live_doctor_preview(
                token_no=next_tok,
                disp_date=today_ist().strftime("%d-%m-%Y"),
                disp_time=datetime.now(IST).strftime("%I:%M %p"),
                sign_name=DOCTOR_SIGN_NAME,
                initial_rx=live_seed,
            )
        st.markdown('<div style="margin-top:8px;"></div>', unsafe_allow_html=True)
        b_col1, b_col2 = st.columns(2)
        btn_save_print = b_col1.button("🖨️ Print (Confirm to Save)", key=f"save_print_{rx_key}", use_container_width=True)
        btn_fwd_pharm = b_col2.button("💊 Forward to Pharmacy", type="primary", key=f"fwd_pharm_{rx_key}", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if btn_save_print or btn_fwd_pharm:
            clean_meds, c_days_str = _build_clean_meds(st.session_state.get(f"rx_sync_{rx_key}", "{}"))
            is_fwd = bool(btn_fwd_pharm)
            pt_val = str(st.session_state.get(f"d_pt_{rx_key}", "") or "").strip() or f"Patient #{next_tok}"
            draft_rx = {
                "entry_id": f"RX-{today_s.replace('-', '')}-{next_tok}",
                "token_no": next_tok,
                "date": today_s,
                "patient_name": pt_val,
                "age": str(st.session_state.get(f"d_age_{rx_key}", "") or "").strip(),
                "gender": str(st.session_state.get(f"d_sex_{rx_key}", "Male") or "Male"),
                "doctor_name": str(st.session_state.get(f"d_doc_{rx_key}", DOCTOR_NAME) or DOCTOR_NAME),
                "bp": str(st.session_state.get(f"d_bp_{rx_key}", "") or "").strip(),
                "temp": str(st.session_state.get(f"d_tmp_{rx_key}", "") or "").strip(),
                "pulse_spo2": str(st.session_state.get(f"d_pls_{rx_key}", "") or "").strip(),
                "rbs": str(st.session_state.get(f"d_rbs_{rx_key}", "") or "").strip(),
                "diagnosis": str(st.session_state.get(f"d_diag_{rx_key}", "") or "").strip(),
                "complaints": str(st.session_state.get(f"d_comp_{rx_key}", "") or "").strip(),
                "common_days": c_days_str,
                "medicines_json": clean_meds,
                "advice_notes": str(st.session_state.get(f"d_adv_{rx_key}", "") or "").strip(),
                "status": "FORWARDED_TO_PHARMACY" if is_fwd else "DRAFT",
                "created_at": now_ist_str(),
                "updated_at": now_ist_str(),
            }
            if is_fwd:
                st.session_state["clinic_rx_list"] = st.session_state["clinic_rx_list"] + [draft_rx]
                patch_hub_rx(draft_rx)
                st.session_state.pop("_pending_print_rx", None)
                st.session_state["_doc_fver"] = fver + 1
                st.session_state["_doc_msg"] = f"✅ Token #{next_tok} ({pt_val}) forwarded to Pharmacy Desk!"
                post_backend_async({"action": "doctor_forward_pharmacy", **draft_rx})
            else:
                st.session_state["_pending_print_rx"] = draft_rx
                st.session_state["_doc_msg"] = f"🖨️ Token #{next_tok} ({pt_val}) print preview ready — NOT saved yet."
            st.rerun()

    # Today's History (closed by default) + Monthly History button (1-month saving)
    cutoff_30 = (today_ist() - timedelta(days=30)).strftime("%Y-%m-%d")
    month_rx = [r for r in st.session_state["clinic_rx_list"] if normalize_iso_date(r.get("date", "")) >= cutoff_30]
    today_rx = [r for r in month_rx if normalize_iso_date(r.get("date", "")) == today_s]
    today_rx.sort(key=lambda r: int(float(r.get("token_no", 0) or 0)))
    latest_rx = today_rx[-1] if today_rx else None

    h_col1, h_col2 = st.columns([3.2, 1.1])
    with h_col1:
        with st.expander(f"📋 Today's Prescription History ({len(today_rx)})", expanded=False):
            top_bar1, top_bar2, top_bar3 = st.columns([2.2, 1.0, 1.2])
            search_pt = top_bar1.text_input("Search patient", placeholder="Type patient name...", key="doc_hist_search", label_visibility="collapsed").strip().lower()
            sel_all = top_bar2.checkbox("Select All", key="hist_select_all")
            filtered_rx = list(reversed([r for r in today_rx if not search_pt or search_pt in str(r.get("patient_name", "")).lower()]))
            checked_ids = []
            if filtered_rx:
                st.markdown("""<style>
                    .hist-table {width:100%;border-collapse:collapse;font-size:13px;background:#fff;border-radius:10px;overflow:hidden;}
                    .hist-table th {background:#0f766e;color:#fff;padding:8px 10px;text-align:left;white-space:nowrap;}
                    .hist-table td {padding:7px 10px;border-bottom:1px solid #e2e8f0;white-space:nowrap;}
                    .hist-table tr:hover td {background:#f0fdfa;}
                </style>""", unsafe_allow_html=True)
                for idx, r in enumerate(filtered_rx):
                    rid = str(r.get("entry_id", f"row_{idx}"))
                    is_latest = bool(latest_rx and str(latest_rx.get("entry_id", "")) == rid)
                    c_chk, c_act, c_tok, c_pt, c_sex, c_diag, c_med, c_st = st.columns([0.45, 0.75, 0.65, 1.7, 0.9, 1.2, 2.3, 1.25])
                    is_chk = c_chk.checkbox("", value=sel_all, key=f"hist_del_chk_{rid}_{idx}", label_visibility="collapsed")
                    if is_chk:
                        checked_ids.append(rid)
                    if is_latest:
                        if c_act.button("✏️", key=f"edit_latest_{rid}", help="Edit latest prescription"):
                            st.session_state["_editing_latest_rx"] = not st.session_state.get("_editing_latest_rx", False)
                            st.rerun()
                    else:
                        c_act.write("—")
                    c_tok.markdown(f"**#{r.get('token_no', '')}**")
                    c_pt.write(str(r.get("patient_name", "")))
                    c_sex.write(f"{r.get('age', '') or '-'}/{r.get('gender', '')}")
                    c_diag.write(str(r.get("diagnosis", "") or "—"))
                    c_med.write(_format_rx_summary_text(r.get("medicines_json", [])))
                    st_lbl = "Pharmacy" if "PHARMACY" in str(r.get("status", "")) else str(r.get("status", ""))
                    c_st.write(st_lbl)
                if top_bar3.button(f"🗑️ Delete ({len(checked_ids)})", disabled=len(checked_ids) == 0, key="btn_del_checked", use_container_width=True):
                    chk_set = set(checked_ids)
                    st.session_state["clinic_rx_list"] = [r for r in st.session_state["clinic_rx_list"] if str(r.get("entry_id", "")) not in chk_set]
                    for did in checked_ids:
                        patch_hub_rx({}, delete_id=did)
                        post_backend_async({"action": "delete_prescription", "entry_id": did})
                    st.session_state["_editing_latest_rx"] = False
                    st.session_state["_doc_msg"] = f"🗑️ Deleted {len(checked_ids)} prescription(s)."
                    st.rerun()
            else:
                st.info("No prescriptions for today.")
    with h_col2:
        if st.button(f"📅 Monthly History ({len(month_rx)})", key="btn_monthly_hist", use_container_width=True):
            st.session_state["_show_monthly_hist"] = not st.session_state.get("_show_monthly_hist", False)
            st.rerun()

    if st.session_state.get("_show_monthly_hist", False):
        with st.expander(f"📅 1-Month History ({len(month_rx)})", expanded=True):
            m_search = st.text_input("Search in 1-month history", placeholder="Patient name...", key="doc_month_search").strip().lower()
            m_rows = list(reversed([r for r in month_rx if not m_search or m_search in str(r.get("patient_name", "")).lower()]))
            if m_rows:
                st.dataframe(
                    [
                        {
                            "Date": format_ddmmyyyy(r.get("date", "")),
                            "Token": f"#{r.get('token_no', '')}",
                            "Patient": r.get("patient_name", ""),
                            "Age/Sex": f"{r.get('age', '')}/{r.get('gender', '')}",
                            "Diagnosis": r.get("diagnosis", "") or "—",
                            "Medicines": _format_rx_summary_text(r.get("medicines_json", [])),
                            "Status": r.get("status", ""),
                        }
                        for r in m_rows
                    ],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No records in last 1 month.")

    if latest_rx and st.session_state.get("_editing_latest_rx", False):
        target_rx = latest_rx
        selected_rx_id = str(target_rx.get("entry_id", ""))
        st.markdown("---")
        render_letterhead_prescription_print(target_rx, auto_print=bool(st.session_state.pop("_reprint_auto", False)))
        with st.expander("✏️ Edit Latest Prescription", expanded=True):
            ed_pt = st.text_input("Patient Name", value=str(target_rx.get("patient_name", "")), key=f"ed_pt_{selected_rx_id}")
            ed_diag = st.text_area("Diagnosis", value=str(target_rx.get("diagnosis", "")), height=58, key=f"ed_diag_{selected_rx_id}")
            ed_comp = st.text_area("Complaints", value=str(target_rx.get("complaints", "")), height=58, key=f"ed_comp_{selected_rx_id}")
            extra_rows_key = f"_ed_extra_rows_{selected_rx_id}"
            extra_rows = int(st.session_state.get(extra_rows_key, 0))
            cur_meds = list(_parse_medicines_list(target_rx.get("medicines_json", [])))
            for _ in range(extra_rows):
                cur_meds.append({"name": "", "dosage": "1-0-1", "food": "After Food", "days": "5 Days"})
            med_catalog = get_medicine_list()
            updated_meds = []
            for m_i, m in enumerate(cur_meds):
                mc1, mc2, mc3, mc4 = st.columns([2.5, 1.1, 1.1, 0.9])
                existing_nm = str(m.get("name", "")).strip()
                pick_opts = ["(Type / Custom)"] + med_catalog
                pick_val = mc1.selectbox(
                    f"Quick Pick {m_i+1}",
                    pick_opts,
                    index=pick_opts.index(existing_nm) if existing_nm in pick_opts else 0,
                    key=f"ed_pick_{selected_rx_id}_{m_i}",
                )
                default_nm = existing_nm if existing_nm else ("" if pick_val == "(Type / Custom)" else pick_val)
                nm = mc1.text_input(f"Med {m_i+1}", value=default_nm, placeholder="Medicine name...", key=f"ed_nm_{selected_rx_id}_{m_i}")
                ds = mc2.text_input(f"Dosage {m_i+1}", value=str(m.get("dosage", "")), key=f"ed_ds_{selected_rx_id}_{m_i}")
                fd = mc3.text_input(f"Timing {m_i+1}", value=str(m.get("food", "")), key=f"ed_fd_{selected_rx_id}_{m_i}")
                dy = mc4.text_input(f"Days {m_i+1}", value=str(m.get("days", "")), key=f"ed_dy_{selected_rx_id}_{m_i}")
                if nm.strip():
                    updated_meds.append({"name": nm.strip(), "dosage": ds.strip(), "food": fd.strip(), "days": dy.strip()})
            if st.button("➕ Add Medicine Row", key=f"ed_add_row_{selected_rx_id}"):
                st.session_state[extra_rows_key] = extra_rows + 1
                st.rerun()
            ed_adv = st.text_area("Advice", value=str(target_rx.get("advice_notes", "")), height=58, key=f"ed_adv_{selected_rx_id}")
            ac1, ac2, ac3 = st.columns(3)
            save_sel = ac1.button("💾 Save Changes", type="primary", key=f"save_sel_{selected_rx_id}", use_container_width=True)
            reprint_sel = ac2.button("🖨️ Save & Reprint", key=f"reprint_sel_{selected_rx_id}", use_container_width=True)
            del_sel = ac3.button("🗑️ Delete", key=f"del_sel_{selected_rx_id}", use_container_width=True)
            if save_sel or reprint_sel:
                target_rx.update(patient_name=ed_pt.strip() or target_rx.get("patient_name", ""), diagnosis=ed_diag.strip(), complaints=ed_comp.strip(), medicines_json=updated_meds, advice_notes=ed_adv.strip(), updated_at=now_ist_str())
                patch_hub_rx(target_rx)
                post_backend_async({"action": "update_prescription", **target_rx})
                if reprint_sel:
                    st.session_state["_reprint_auto"] = True
                st.rerun()
            if del_sel:
                st.session_state["clinic_rx_list"] = [r for r in st.session_state["clinic_rx_list"] if str(r.get("entry_id", "")) != selected_rx_id]
                patch_hub_rx({}, delete_id=selected_rx_id)
                post_backend_async({"action": "delete_prescription", "entry_id": selected_rx_id})
                st.session_state["_editing_latest_rx"] = False
                st.session_state.pop(f"_ed_extra_rows_{selected_rx_id}", None)
                st.rerun()

# =============================================================================
# SECTION 2: PHARMACY DESK
# =============================================================================
else:
    if not st.session_state.get("pharm_user"):
        _, p_mid, _ = st.columns([1.2, 1.6, 1.2])
        with p_mid:
            with st.form("pharm_login_form", clear_on_submit=False):
                st.markdown("### 💊 Pharmacy Desk Login")
                staff_pick = st.selectbox("Staff Name", PHARMACY_STAFF, key="pharm_staff_sel")
                p_pin = st.text_input("PIN", type="password", placeholder="••••", key="pharm_pin_inp")
                if st.form_submit_button("Login to Pharmacy Desk", type="primary", use_container_width=True):
                    pin_clean = p_pin.strip()
                    valid = (pin_clean == PHARMACY_PINS.get(staff_pick.strip().lower(), "")) or (pin_clean == OWNER_PIN and OWNER_PIN)
                    if valid:
                        st.session_state["pharm_user"] = staff_pick
                        st.rerun()
                    else:
                        st.error("Invalid PIN.")
        st.stop()

    pharm_user = st.session_state["pharm_user"]
    pl, pr1, pr2 = st.columns([4.5, 1.2, 1.2])
    pl.caption(f"Logged in: **{pharm_user}** • Date: **{format_ddmmyyyy(today_s)}** • Auto-refresh every 5s")
    with pr1:
        if st.button("🔄 Sync", key="ph_sync_btn", use_container_width=True):
            _get_hub()["data"] = None
            st.session_state["_remote_epoch"] = epoch + 1
            st.rerun()
    with pr2:
        if st.button("Logout", key="ph_out_btn", use_container_width=True):
            st.session_state["pharm_user"] = None
            st.rerun()

    @st.fragment(run_every=5)
    def pharmacy_board():
        cur_epoch = int(st.session_state.get("_remote_epoch", 0))
        data = fetch_all_data_fast(cur_epoch)
        rows = [r for r in (data.get("prescriptions") or st.session_state.get("clinic_rx_list") or []) if normalize_iso_date(r.get("date", "")) == today_s]
        rows.sort(key=lambda r: int(float(r.get("token_no", 0) or 0)))
        waiting = [r for r in rows if r.get("status") in ("FORWARDED_TO_PHARMACY", "READY_FOR_PHARMACY")]
        done = [r for r in rows if r.get("status") == "PHARMACY_PRINTED"]

        c1, c2, c3 = st.columns(3)
        c1.metric("⏳ Waiting", len(waiting))
        c2.metric("✅ Dispensed", len(done))
        c3.metric("👥 Today's Patients", len(rows))

        left, right = st.columns([1, 2], gap="medium")
        names = {str(r.get("entry_id")): f"Token #{r.get('token_no','')} — {r.get('patient_name','')}" for r in rows}
        with left:
            st.markdown("#### 🔔 Queue")
            ids = [str(r.get("entry_id")) for r in waiting]
            sel = st.radio("Waiting", ids, format_func=names.get, key="ph_queue", label_visibility="collapsed") if ids else None
            if not ids:
                st.success("Queue ఖాళీగా ఉంది.")
            done_ids = [str(r.get("entry_id")) for r in done]
            again = st.selectbox("Dispensed today (reprint)", done_ids, index=None, format_func=names.get, key="ph_done_pick")
        with right:
            show = again or sel
            rx = next((r for r in rows if str(r.get("entry_id")) == show), None)
            if rx:
                st.markdown(f"#### 💊 {names.get(show, '')}")
                render_letterhead_prescription_print(rx)
                if rx.get("status") != "PHARMACY_PRINTED" and st.button("✅ Mark Printed & Dispensed", type="primary", use_container_width=True, key=f"ph_ok_{show}"):
                    updated_rx = {**rx, "status": "PHARMACY_PRINTED"}
                    patch_hub_rx(updated_rx)
                    post_backend_async({"action": "mark_pharmacy_printed", "entry_id": show, "staff_name": pharm_user})
                    st.rerun()

    pharmacy_board()
