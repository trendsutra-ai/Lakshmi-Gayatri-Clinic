import streamlit as st
import requests
import base64
import os
import json
import html
import threading
import tempfile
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
    page_title="Lakshmi Gayatri Clinic v5.2",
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
    "Oint, Abonil Lotion",
    "Tab, Aceful-P",
    "Tab, Acerus-P",
    "Tab, Acerut-SP",
    "Tab, Aciron 400",
    "Tab, Aciron 800",
    "Tab, Aldosmin 500 mg",
    "Tab, Allegra 180",
    "Syp, Alvect",
    "Tab, Alzil 5",
    "Tab, Amaryl MV 2",
    "Inj, Amiza-250",
    "Inj, Amiza-500",
    "Tab, Amlokind 5",
    "Tab, Amlokind-AT",
    "Tab, Amlot 2.5",
    "Tab, Amlot 5",
    "Tab, Amlot-AT",
    "Tab, Amoxirut-CV 625 LB",
    "Tab, Apixaban Eliquis 2.5 mg",
    "Syp, Aristozyme Liquid",
    "Syp, Ascoril D Plus",
    "Tab, Atim-800",
    "Tab, Ativan 1",
    "Tab, Atorcam 10",
    "Tab, Atorcam 20",
    "Tab, Atorcam 40",
    "Inj, Avil",
    "Tab, Azilstate 40",
    "Tab, Azulix DM 10/2/500",
    "Syp, Bayer's Tonic",
    "Tab, Benadon 40",
    "Tab, Benzonatate",
    "Cap, Betacap TR 20",
    "Cap, Betacap TR 40",
    "Cap, Betacap TR 80",
    "Syp, Betonin AST",
    "Syp, Bi-Lin",
    "Tab, Bilastic-M",
    "Syp, Biltip Pregabalin Suspension",
    "Syp, Broconex",
    "Syp, Broncuvex",
    "Syp, Broxwer LS",
    "Neb, Budecort 0.5",
    "Neb, Budemide 0.5",
    "Inj, Buscogast",
    "Tab, Calcimax Total",
    "Tab, Calcirut-K27",
    "Tab, Calimac",
    "Tab, Calimax Total",
    "Tab, Cam-D3 60000 IU",
    "Syp, Camvit",
    "Oint, Candid-B Cream",
    "Oint, Candid-V Gel",
    "Tab, Caripill",
    "Syp, Caripill Syrup",
    "Tab, Cefiza 200 LB",
    "Syp, Cefiza Dry Syrup",
    "Tab, Cefob 250",
    "Inj, Cefom-S",
    "Inj, Ceftriaxone 1 g",
    "Inj, Ceftriaxone 500 mg",
    "Tab, Ceftru 200",
    "Syp, Ceftru DS Dry Syrup",
    "Tab, Ceftru-CV",
    "Tab, Cetina-100 DT",
    "Tab, Ciliron-10",
    "Tab, Cilostaz 50",
    "Tab, Cilron 10",
    "Cap, Cintodac",
    "Tab, Cirrosam 400",
    "Tab, Citicoline / Citicam-Plus",
    "Sol, Citulose Lotion P",
    "Syp, Civraft",
    "Tab, Clarbest 250",
    "Tab, Claribest-250",
    "Tab, Clonotril 0.25",
    "Tab, Clonotril 0.5",
    "Tab, Clopitab",
    "Tab, Clopitab A150",
    "Tab, Clopitab A75",
    "Tab, Clopitab-CV 20",
    "Syp, Codistar DC",
    "Syp, Cofar A",
    "Syp, Cofar B",
    "Cap, Coloprime 500",
    "Tab, Combutol 1000",
    "Tab, Combutol 600",
    "Syp, Corex DX",
    "Inj, Cort-S 100 mg",
    "Syp, Cremaffin",
    "Syp, Cremaffin Plus",
    "Tab, CremaLax 10",
    "Tab, Crevast 10",
    "Tab, Ctdone-6.25",
    "Syp, Cyclopam Suspension",
    "Tab, Daflon 500 mg",
    "Tab, Dapacam 10",
    "Tab, Dapacam 5",
    "Tab, Dapacam-V 10/100 SR",
    "Tab, Dapajust GM 2",
    "Tab, Dapawise-V 10/100",
    "Tab, Davical-CT",
    "Oint, Debridace",
    "Tab, Defrut 6",
    "Oint, Dewax Ear Drops",
    "Inj, Dexona",
    "Tab, Digene",
    "Syp, Disodium Hydrogen Citrate (Citralka)",
    "Tab, Dolo 650",
    "Tab, Doxcise-LB",
    "Syp, Dropizin SF",
    "Tab, Dulcoflex",
    "Neb, Duolin 3",
    "Syp, Duphalac",
    "Inj, Dypains-AQ",
    "Tab, Dytor 10",
    "Tab, Dytor 20",
    "Tab, Dytor 5",
    "Tab, Dytor Plus 10",
    "Tab, Dytor Plus 5",
    "Cap, Ecosprin AV 75",
    "Cap, Ecosprin Gold",
    "Tab, Efcon 150",
    "Tab, Empa-ORC-LN",
    "Tab, Empamon-M 12.5/500",
    "Tab, Emparon 10",
    "Tab, Emparon 25",
    "Tab, Emparon-M 12.5/500",
    "Tab, Encorate Chrono 500",
    "Syp, Enzypep Plus",
    "Tab, Eofiz",
    "Tab, Epraz 40",
    "Cap, Epraz RD",
    "Tab, Esorut 40",
    "Tab, Esperal",
    "Syp, Febrex Plus",
    "Tab, Febucam 40",
    "Tab, FEM Plus",
    "Syp, Fepanil 500",
    "Syp, Flexon Suspension",
    "Tab, Flexura D",
    "Tab, Fluvir",
    "Tab, Folvite 5",
    "Cap, Foracort Rotacaps 200",
    "Tab, Forbet",
    "Tab, Forecox",
    "Oint, Fungimac Dusting Powder",
    "Tab, Gabapin NT 200",
    "Syp, Gaviscon Double Action",
    "Tab, Gemer M1",
    "Tab, Gemer M2",
    "Tab, Gemer P2",
    "Tab, Gemer Sita IR",
    "Tab, Ginrut",
    "Tab, Glizest-M",
    "Tab, Glizest-M 40/500",
    "Tab, Glucim-M1",
    "Tab, Glucim-M2",
    "Tab, Glucim-M3 Forte",
    "Tab, Glucim-P1",
    "Tab, Glucim-P2",
    "Tab, Glucim-V 2/0.2",
    "Tab, Glycomet 250",
    "Tab, Glycomet-GP 0.5",
    "Tab, Glycomet-GP 1",
    "Tab, Glycomet-GP 2",
    "Tab, Glycomet-GP Forte",
    "Tab, Glycomet-M2 Forte",
    "Tab, Glycomet-M3 Forte",
    "Tab, Glycomet-V 2/0.2",
    "Tab, Glynase-MF",
    "Tab, Grenil",
    "Tab, Happi 20",
    "Tab, Happi-D",
    "Tab, HCQS 200",
    "Syp, HepaMerz OA",
    "Syp, Himcocid",
    "Tab, Histac 150",
    "Tab, Hyponat-O 15",
    "Tab, I Fem Plus",
    "Tab, Iromac-FM",
    "Tab, Iromac-XT",
    "Tab, Istamet 50/500",
    "Tab, Istamet G-IR 50/1000/2",
    "Tab, Istamet-G-IR 50/1000/1",
    "Tab, Istamet-G-IR 50/500/1",
    "Tab, Istamet-G-IR 50/500/2",
    "Tab, Istavel 100 mg",
    "Tab, Istavel 50 mg",
    "Tab, Ivabrad 7.5",
    "Syp, K-Cit",
    "Oint, Kenacort 0.1%",
    "Tab, Ketorol-DT",
    "Tab, L Montus",
    "Tab, L-Cin 500",
    "Sol, Lactulose Solution",
    "Tab, Lasilactone 50",
    "Inj, Lasix / Furosemide",
    "Tab, Lemcee-C 500",
    "Tab, Levetex 1000",
    "Tab, Levetex-500",
    "Tab, Levex 500",
    "Neb, Levolin 0.63",
    "Tab, Lingalite 5",
    "Tab, Linorid 600",
    "Sol, Liquid Paraffin",
    "Tab, Livot 5",
    "Tab, Livot Plus",
    "Tab, Livot Plus Kid",
    "Syp, Livot Syrup",
    "Tab, LN Catch Trio",
    "Tab, Lomotil / Loperamide",
    "Syp, Looz",
    "Tab, Lorsaid P8",
    "Tab, Lubrijoint OD",
    "Cap, Lycorut",
    "Oint, Macral-Plus Soap",
    "Tab, Macrozide 1500",
    "Tab, Matzix CB",
    "Oint, Maxirut Eye Drops",
    "Tab, Medicort 4",
    "Tab, Medicort 8",
    "Tab, Medrol 8",
    "Tab, Meftal-Spas",
    "Oint, Megaheal",
    "Cap, Meganeuron OD+",
    "Tab, Met XL 25",
    "Tab, Met XL 50",
    "Inj, Methyltar",
    "Tab, Metlor-25",
    "Tab, Metlor-50",
    "Tab, Metoron 25",
    "Tab, Metoron 50",
    "Tab, Metrogyl 400",
    "Inj, Monocef 1 g",
    "Inj, Monocef 500 mg",
    "Tab, Montek LC",
    "Tab, Mucofer 600",
    "Oint, Muprinep 10 g",
    "Tab, Myotan CT 40/12.5",
    "Tab, Naprosyn 500",
    "Tab, Naproxen Sodium / Naprosyn 550 mg",
    "Oint, Nasivion Nasal Spray",
    "Neb, Nebule IL",
    "Tab, Nefrowise",
    "Tab, Neo-Mercazole 10",
    "Tab, Nerwex-Plus",
    "Tab, Nerzox-Plus",
    "Tab, Neuro PNT",
    "Tab, Neurobion Forte",
    "Tab, Nex-Plus",
    "Tab, Nexito LS",
    "Tab, Nexpro 40",
    "Tab, Nexpro Fast 40",
    "Cap, Nexpro RD 40",
    "Tab, Nicardia Retard 10",
    "Tab, Nicardia Retard 20",
    "Tab, Nicip 100",
    "Tab, Nifeget 20",
    "Tab, Nifurant-SR",
    "Tab, Nitrocam 2.6 mg",
    "Tab, Normaxin",
    "Cap, Nurob F 40/10",
    "Tab, Nurobeta 40/10",
    "Syp, Ofzac 100",
    "Tab, Ofzac 400",
    "Tab, Olmac 20",
    "Tab, Olmac 20 H",
    "Tab, Olmac 40",
    "Tab, Olmac 40 H",
    "Tab, Olmac-40 AM",
    "Tab, Ondem MD 4",
    "Syp, Ondem Oral Solution",
    "Inj, Ondet",
    "Tab, Oresheal D",
    "Tab, Orsita-DM",
    "Tab, Oxra 10",
    "Tab, Oxra 5",
    "Tab, Oxra-S 100",
    "Tab, Palmostab",
    "Tab, Pan 40",
    "Cap, Pancreneed 25000",
    "Tab, Pantop 40",
    "Cap, Pantop D",
    "Inj, Paracetamol 150 mg",
    "Oint, Permethrin & Cetrimide Lotion",
    "Tab, Phytorul-100",
    "Cap, Phytorut 100",
    "Tab, Piozest 15",
    "Syp, Poly bion Active",
    "Inj, Polybrion",
    "Syp, Potklor",
    "Cap, Pregacam MNT",
    "Cap, Pregacam NT",
    "Tab, Pruvict 1",
    "Tab, Pruvict 2",
    "Tab, Pulmoclear",
    "Syp, Pulmoclear Syrup",
    "Tab, Py zina 750",
    "Tab, Qpen 25",
    "Tab, Qutan 50",
    "Tab, R-Cin 600",
    "Tab, Rabirut D",
    "Cap, Rabirut DSR",
    "Tab, Razo 20",
    "Cap, Razo D",
    "Cap, Razo L",
    "Oint, Refresh Tears",
    "Tab, RemMag Plus",
    "Cap, Revital Men",
    "Cap, Revital Women",
    "Syp, Rifajust Suspension",
    "Tab, Rifaxon 400",
    "Tab, Rosuron 10",
    "Tab, Rosuron EZ 10",
    "Tab, Rosuron F",
    "Cap, Rosuva Gold 10",
    "Tab, Rosuvas 40",
    "Cap, Rozsee Gold",
    "Tab, SGLTR 100",
    "Tab, Shelcal 500",
    "Tab, Shelcal CT",
    "Tab, Shelcal HD",
    "Syp, Shelcal Syrup",
    "Tab, Shelcal XT",
    "Tab, Sibelium 10 mg",
    "Tab, Sildiz 50",
    "Oint, Silverex Ionic",
    "Tab, Sinareset",
    "Tab, Sitagliptin 50 (Istavel)",
    "Tab, Sitashine GM2",
    "Tab, Sitawise 100",
    "Tab, Sitawise-D 100/10",
    "Tab, Sitawise-MG 50/500/2",
    "Tab, Sitawise-MP 100/500/15 SR",
    "Tab, Sodamix Forte 1000 mg",
    "Tab, Sodomac 500",
    "Oint, Soframycin",
    "Tab, Sorbitrate 10",
    "Inj, Stemetil",
    "Tab, Stugeron 25",
    "Oint, Sucrafil ANO",
    "Syp, Sucrafil O Gel",
    "Tab, Supradyn Daily",
    "Oint, T-Bact 15 g",
    "Cap, Tamfil DS",
    "Tab, Tanfix 200",
    "Syp, Taxim O",
    "Syp, Taxim O Forte",
    "Tab, Telkonol 20",
    "Tab, Telma 20",
    "Tab, Telma H",
    "Tab, Telmicam 40",
    "Tab, Telmicam CL",
    "Tab, Telmicam CM",
    "Tab, Telmicam H",
    "Tab, Telmikind 20",
    "Tab, Telmikind 40",
    "Tab, Telmikind AM",
    "Tab, Telmikind H",
    "Tab, Tenlye-LNB 50",
    "Oint, Tenovate GN",
    "Tab, TH-5G",
    "Oint, Thrombophob",
    "Tab, Thyronorm 100 mcg",
    "Tab, Thyronorm 125 mcg",
    "Tab, Thyronorm 137 mcg",
    "Tab, Thyronorm 150 mcg",
    "Tab, Thyronorm 50 mcg",
    "Tab, Thyronorm 75 mcg",
    "Tab, Tizanidine 2",
    "Tab, Tizanidine 4",
    "Tab, Tonact TG",
    "Syp, Tonic",
    "Cap, Torq SR 4",
    "Tab, Trabet-E",
    "Tab, Trajenta 5 mg",
    "Cap, Truace RB",
    "Tab, Trubet 16",
    "Tab, Trubet 24",
    "Tab, Truceb 200 SR",
    "Tab, Trutam-D",
    "Tab, Trymosin",
    "Tab, Tryptomer 10",
    "Tab, Uniwise-500",
    "Tab, Ursoclan 300",
    "Tab, Valcivir 500",
    "Cap, Vapocam",
    "Tab, Vertin 16",
    "Tab, Vildaron 50",
    "Tab, Vildaron-M 50/500",
    "Sol, Vitamin D3 Oral Solution 60000 IU",
    "Oint, Volini Gel",
    "Oint, Volini Maxx Spray",
    "Cap, Zacobal G",
    "Cap, Zacobal GS",
    "Cap, Zacobal OD",
    "Tab, Zerodol MR",
    "Tab, Zerodol TH4",
    "Tab, Zincovit",
    "Cap, Zincovit (capsule unclear)",
    "Syp, Zincovit Syrup",
    "Syp, Zirom",
    "Syp, Zirom Suspension",
    "Tab, Zolfresh 10",
    "Tab, Zolfresh 5",
    "Tab, Zoryl 1",
    "Tab, Zoryl-M 1",
    "Tab, Zoryl-M 2",
    "Tab, Zytanix 5"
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
        height: 0.7rem !important;
        min-height: 0.7rem !important;
    }
    .block-container {
        padding-top: 0.65rem !important;
        padding-bottom: 1.2rem !important;
        max-width: 1280px !important;
    }
    .top-banner {
        background: linear-gradient(135deg, #115e59 0%, #134e4a 60%, #1e293b 100%);
        padding: 0.7rem 1.1rem;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 0.55rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        box-shadow: 0 4px 12px rgba(15, 118, 110, 0.22);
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
        border: 1px solid rgba(255, 255, 255, 0.35);
        padding: 5px 12px;
        border-radius: 20px;
        font-weight: 800;
        font-size: 0.78rem;
        color: #ffffff;
        white-space: nowrap;
    }
    .vitals-strip {
        background: #e2e8f0;
        border: 1px solid #0f766e;
        border-left: 4px solid #0f766e;
        border-radius: 10px;
        padding: 7px 11px;
        margin-bottom: 7px;
    }
    .rx-vertical-split {
        border-left: 1px solid #475569;
        padding-left: 12px;
        min-height: 210px;
    }
    .slgm-tbl-scroll {
        width: 100%;
        overflow-x: auto;
        border: 1px solid #475569;
        border-radius: 10px;
        background: #f4f6f8;
        margin-bottom: 8px;
    }
    .slgm-clean-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
    }
    .slgm-clean-table thead th {
        text-align: left;
        padding: 7px 10px;
        color: #0f766e;
        font-weight: 800;
        background: #d9e8e6;
        border-bottom: 1.5px solid #475569;
        white-space: nowrap;
    }
    .slgm-clean-table tbody td {
        padding: 6px 10px;
        color: #0f172a;
        border-bottom: 1px solid #94a3b8;
        font-weight: 600;
    }
    @media print {
        .no-print, .top-banner, [data-testid="stRadio"], button, .stButton {
            display: none !important;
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
    """Instant non-blocking load: returns cached/seed data immediately, syncs Google Sheets in background."""
    if not APPS_SCRIPT_URL:
        return {"status": "success", "prescriptions": [], "catalog_items": DEFAULT_MEDICINES}
    hub = _get_hub()
    now_ts = datetime.now().timestamp()
    if hub["data"] is not None:
        if hub["epoch"] != epoch or (now_ts - hub["ts"]) > 90:
            trigger_bg_refresh(epoch)
        return hub["data"]
    # First cold start: fire background fetch immediately so UI renders in <0.1s with 411 medicines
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

# -----------------------------------------------------------------------------
# 4. MEDICINE CATALOG (411+ MEDICINES WITH PERSISTENT ADD / EDIT / DELETE)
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
    # Only trust hub_items if it has >= 20 medicines (guards against old single-item sheet bug)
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
# 5. PRESCRIPTION HELPERS & LIVE AUTO-PREVIEW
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
            item = nm
            if ds:
                item += f" ({ds}" + (f", {dy}" if dy else "") + ")"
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
                hh = int(parts[0])
                mm = int(parts[1][:2])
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

def render_letterhead_prescription_print(rx: dict, auto_print: bool = False):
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
            <td style="padding:6px 4px;">{idx}.</td>
            <td style="padding:6px 4px; font-weight:700;">{m_name}</td>
            <td style="padding:6px 4px;">{html.escape(dose_text)}</td>
            <td style="padding:6px 4px;">{html.escape(timing_cell)}</td>
        </tr>
        """

    p_name = html.escape(str(rx.get("patient_name", "")))
    p_age = html.escape(str(rx.get("age", "")))
    p_gender = html.escape(str(rx.get("gender", "")))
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

    slip_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 8px; color: #000000; background: #f8fafc; }}
        .sheet-wrap {{ max-width: 820px; margin: auto; color: #000000; padding-top: 10mm; padding-bottom: 10mm; }}
        .meta {{
            display: flex; justify-content: space-between; font-size: 13px;
            padding: 7px 10px; border: 1.5px solid #000000; border-radius: 6px;
            margin-bottom: 8px; flex-wrap: wrap; gap: 6px;
        }}
        .vitals {{
            background: #f8fafc; padding: 7px 10px; border-radius: 6px;
            font-size: 12.5px; margin-bottom: 8px; border: 1.5px solid #475569;
        }}
        .clinical-box {{
            border: 1px solid #94a3b8; border-radius: 6px;
            padding: 7px 10px; margin-bottom: 10px; font-size: 13px;
        }}
        .clinical-row {{ margin-bottom: 5px; padding-bottom: 4px; border-bottom: 1px dashed #cbd5e1; }}
        .clinical-row:last-child {{ margin-bottom: 0; padding-bottom: 0; border-bottom: none; }}
        .clinical-lbl {{ font-size: 11.5px; font-weight: 800; text-transform: uppercase; margin-bottom: 2px; }}
        .split {{ display: flex; min-height: 210px; padding-top: 6px; }}
        .left-rx {{ width: 80%; padding-right: 10px; }}
        .right-adv {{ width: 20%; border-left: 1px solid #94a3b8; padding-left: 10px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
        thead tr {{ border-bottom: 1.5px solid #000000; }}
        th {{ text-align: left; padding: 5px 4px; font-size: 12px; font-weight: 800; }}
        .print-btn {{
            background: #0f766e; color: #ffffff; border: none; padding: 8px 16px;
            font-size: 13.5px; font-weight: bold; border-radius: 8px; cursor: pointer;
        }}
        .sign-area {{ margin-top: 42px; display: flex; justify-content: flex-end; page-break-inside: avoid; }}
        .sign-box {{
            border-top: 1.2px solid #000000; padding-top: 5px; min-width: 210px;
            text-align: center; font-size: 13.5px; font-weight: 800;
        }}
        @page {{ size: A4; margin: 0; }}
        @media print {{ .no-print {{ display: none !important; }} body {{ padding: 0; }} }}
    </style>
    </head>
    <body>
        <div class="no-print" style="display:flex; justify-content:flex-end; align-items:center; max-width:820px; margin:0 auto 6px auto;">
            <button class="print-btn" onclick="window.print()">🖨️ Print Prescription</button>
        </div>
        <div class="sheet-wrap">
            <div class="meta">
                <div><strong>Patient:</strong> {p_name} &nbsp;|&nbsp; <strong>Age/Sex:</strong> {p_age} / {p_gender}</div>
                <div><strong>Token:</strong> #{p_token} &nbsp;|&nbsp; <strong>Date:</strong> {disp_date} &nbsp;|&nbsp; <strong>Time:</strong> {disp_time}</div>
            </div>
            <div class="vitals">
                <strong>Vitals:</strong> &nbsp; BP: <strong>{bp_disp}</strong> &bull; Temp: <strong>{temp_disp}</strong> &bull; Pulse/SpO2: <strong>{pulse_disp}</strong> &bull; RBS: <strong>{rbs_disp}</strong>
            </div>
            <div class="clinical-box">
                <div class="clinical-row"><div class="clinical-lbl">Diagnosis</div><div>{diag_html}</div></div>
                <div class="clinical-row"><div class="clinical-lbl">Complaints</div><div>{comp_html}</div></div>
            </div>
            <div class="split">
                <div class="left-rx">
                    <div style="font-size:17px; font-weight:800; margin-bottom:6px;">℞</div>
                    <table>
                        <thead>
                            <tr>
                                <th style="width:7%;">No.</th>
                                <th style="width:46%;">Medicine / Inj Name</th>
                                <th style="width:22%;">Dosage</th>
                                <th style="width:25%;">{html.escape(common_days_hdr + " · " if common_days_hdr else "")}Timing</th>
                            </tr>
                        </thead>
                        <tbody>{med_rows_html}</tbody>
                    </table>
                </div>
                <div class="right-adv">
                    <div style="font-size:13.5px; font-weight:800; margin-bottom:6px; text-decoration:underline;">Advice</div>
                    <div style="font-size:12.5px; line-height:1.45;">{advice_html}</div>
                </div>
            </div>
            <div class="sign-area">
                <div class="sign-box">{sign_disp}<br><span style="font-size:11px;font-weight:600;">Signature</span></div>
            </div>
        </div>
        {"<script>setTimeout(function(){ window.print(); }, 300);</script>" if auto_print else ""}
    </body>
    </html>
    """
    components.html(slip_html, height=520, scrolling=True)

def _build_table(headers: list, rows: list) -> str:
    th = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    trs = []
    for r in rows:
        tds = "".join(f"<td>{html.escape(str(r.get(h, '')))}</td>" for h in headers)
        trs.append(f"<tr>{tds}</tr>")
    return f"<div class='slgm-tbl-scroll'><table class='slgm-clean-table'><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>"

EDITOR_HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}body{margin:0;padding:2px;color:#0f172a;background:transparent}
.wrap{display:grid;grid-template-columns:1.1fr 1fr;gap:14px;align-items:start}@media screen and (max-width:850px){.wrap{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid #cbd5e1;border-radius:14px;padding:12px;margin-bottom:10px;box-shadow:0 3px 12px rgba(15,23,42,.07)}
.h{font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;padding:5px 10px;border-radius:8px;margin-bottom:8px}
.h1{background:#dbeafe;color:#1e40af}.h2{background:#ccfbf1;color:#115e59}.h3{background:#fef3c7;color:#92400e}
.g{display:grid;gap:8px;margin-bottom:8px}label{font-size:11.5px;font-weight:700;color:#475569;display:block}
input,select,textarea{width:100%;border:1.3px solid #cbd5e1;border-radius:8px;padding:6px 8px;font-size:13px;font-weight:600;background:#f8fafc}
input:focus,textarea:focus,select:focus{outline:none;border-color:#0f766e;background:#fff}::placeholder{color:#a8b3c2;font-weight:400}
.pills{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0;align-items:center}.pill{border:1px solid #94a3b8;background:#fff;border-radius:7px;padding:3px 8px;font-size:12px;font-weight:700;cursor:pointer}
.pill.on{background:#0f766e;border-color:#0f766e;color:#fff}
.line{display:flex;gap:5px;align-items:center;padding:4px;border-radius:8px;margin-bottom:3px}.line.on{background:#ecfdf5;outline:1.5px solid #14b8a6}
.line b{width:22px;color:#0f766e}.line .nm{flex:1}.tag{font-size:11px;font-weight:700;background:#f1f5f9;border-radius:6px;padding:3px 6px;white-space:nowrap}
.line .d{width:52px}.x{border:0;background:none;color:#dc2626;font-weight:800;cursor:pointer}
#drop{position:absolute;left:0;right:0;top:34px;max-height:210px;overflow:auto;background:#fff;border:1.5px solid #0f766e;border-radius:8px;z-index:9;display:none}
#drop div{padding:6px 10px;font-size:13px;font-weight:700;cursor:pointer;border-bottom:1px solid #e2e8f0}#drop div:hover{background:#ccfbf1}
.btns{display:flex;gap:8px;flex-wrap:wrap}.btn{flex:1;border:0;border-radius:10px;padding:11px;font-size:14px;font-weight:800;color:#fff;cursor:pointer}
.btn:disabled{opacity:.5}.p{background:#1d4ed8}.f{background:#0f766e}.s{background:#b45309}.c{background:#64748b;flex:0 0 90px}
#err{color:#b91c1c;font-weight:700;font-size:13px;margin:6px 0}
.sheet{background:#fff;color:#000;border:1px solid #cbd5e1;border-radius:10px;padding:14px;font-size:12.5px;position:sticky;top:0}
.meta,.vit,.clin{border:1.3px solid #000;border-radius:6px;padding:6px 9px;margin-bottom:7px}.meta{display:flex;justify-content:space-between;flex-wrap:wrap;gap:5px}
.lbl{font-size:11px;font-weight:800;text-transform:uppercase}.pre{white-space:pre-wrap;min-height:16px;overflow-wrap:anywhere}
.split{display:flex;min-height:230px}.lft{width:79%;padding-right:8px}.rgt{width:21%;border-left:1px solid #94a3b8;padding-left:8px}
table{width:100%;border-collapse:collapse}th{text-align:left;border-bottom:1.5px solid #000;padding:4px 3px;font-size:11.5px}td{padding:5px 3px;vertical-align:top}
.sign{margin-top:42px;margin-left:auto;width:210px;border-top:1.2px solid #000;text-align:center;font-weight:800;padding-top:5px}
@page{size:A4;margin:0}@media print{.ed{display:none}.wrap{display:block}body{padding:0}.sheet{border:0;position:static;padding:10mm 10mm}}
</style></head><body><div class="wrap">
<div class="ed">
 <div class="card"><div class="h h1" id="mode">Patient details</div>
  <div class="g" style="grid-template-columns:2.4fr 1fr 1fr"><label>Patient Name*<input id="patient_name"></label><label>Age<input id="age"></label><label>Sex<select id="gender"><option>Male</option><option>Female</option><option>Other</option></select></label></div>
  <div class="g" style="grid-template-columns:repeat(4,1fr)"><label>BP<input id="bp" placeholder="120/80"></label><label>Temp<input id="temp" placeholder="98.6"></label><label>Pulse/SpO2<input id="pulse_spo2" placeholder="78/99%"></label><label>RBS<input id="rbs" placeholder="110"></label></div>
  <div class="g" style="grid-template-columns:1fr 1fr"><label>Diagnosis<textarea id="diagnosis" rows="2"></textarea></label><label>Complaints<textarea id="complaints" rows="2"></textarea></label></div>
 </div>
 <div class="card"><div class="h h2">Medicines</div>
  <div style="position:relative"><input id="q" placeholder="Search medicine (Dolo, Pan...)" autocomplete="off"><div id="drop"></div></div>
  <div class="pills" id="dose"></div><div class="pills" id="time"></div>
  <div class="pills">Common days <input id="days" type="number" min="1" value="5" style="width:70px"></div>
  <div id="lines"></div><button class="pill" id="add">+ Add line</button>
 </div>
 <div class="card"><div class="h h3">Advice</div><textarea id="advice_notes" rows="2" placeholder="CBC, RBS • Review after 5 days"></textarea></div>
 <div id="err"></div>
 <div class="btns"><button class="btn p" id="bp1">🖨️ Save &amp; Print</button><button class="btn f" id="bf">💊 Forward to Pharmacy</button><button class="btn s" id="bs">💾 Save changes</button><button class="btn c" id="bc">Clear</button></div>
</div>
<div class="sheet" id="sheet"></div>
</div>
<script>
const $=id=>document.getElementById(id), F=["patient_name","age","gender","bp","temp","pulse_spo2","rbs","diagnosis","complaints","advice_notes"];
let A={meds:[]}, formId=null, printed=null, lines=[], act=0, uid="", pending=null;
const send=(type,o)=>window.parent.postMessage(Object.assign({isStreamlitMessage:true,type},o),"*");
const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const blank=()=>({name:"",dosage:"",food:"",ml:"",custom_days:""});
const newId=()=>"RX-"+Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const dayTxt=n=>n+(n==1?" Day":" Days");
const common=()=>dayTxt(parseInt($("days").value)||5);
function meds(){return lines.filter(l=>l.name.trim()).map(l=>{let d=l.dosage;if(l.ml&&!d.includes(l.ml))d=d?l.ml+" · "+d:l.ml;
 const c=parseInt(String(l.custom_days).replace(/\D/g,""));return{name:l.name.trim(),dosage:d,food:l.food,days:c?dayTxt(c):(d.toUpperCase()=="STAT"?"1 Day":common())}})}
function collect(){const r={};F.forEach(k=>r[k]=$(k).value.trim());r.medicines_json=meds();r.common_days=common();r.entry_id=uid;return r}
const vit=(v,u)=>!v?"-":(String(v).toLowerCase().includes(u.toLowerCase())?v:v+" "+u);
function sheet(r,tok,date,time){const ch=r.common_days||common();
 const rows=(r.medicines_json||[]).map((m,i)=>{const t=m.food&&m.days&&m.days!=ch&&String(m.dosage).toUpperCase()!="STAT"?m.food+" ("+m.days+")":(m.food||"");
  return `<tr><td>${i+1}.</td><td><b>${esc(m.name)}</b></td><td>${esc(m.dosage)}</td><td>${esc(t)}</td></tr>`}).join("");
 $("sheet").innerHTML=`<div class="meta"><div><b>Patient:</b> ${esc(r.patient_name||"—")} | <b>Age/Sex:</b> ${esc(r.age||"—")} / ${esc(r.gender||"Male")}</div><div><b>Token:</b> #${esc(tok)} | <b>Date:</b> ${esc(date)} | <b>Time:</b> ${esc(time)}</div></div>
 <div class="vit"><b>Vitals:</b> BP: <b>${esc(vit(r.bp,"mmHg"))}</b> • Temp: <b>${esc(vit(r.temp,"°F"))}</b> • Pulse/SpO2: <b>${esc(r.pulse_spo2||"-")}</b> • RBS: <b>${esc(vit(r.rbs,"mg/dL"))}</b></div>
 <div class="clin"><div class="lbl">Diagnosis</div><div class="pre">${esc(r.diagnosis)}</div><div class="lbl">Complaints</div><div class="pre">${esc(r.complaints)}</div></div>
 <div class="split"><div class="lft"><b style="font-size:18px">℞</b><table><tr><th>No.</th><th>Medicine / Inj Name</th><th>Dosage</th><th>${esc(ch?ch+" · ":"")}Timing</th></tr>${rows}</table></div><div class="rgt"><b><u>Advice</u></b><div class="pre">${esc(r.advice_notes)}</div></div></div>
 <div class="sign">${esc(A.sign||"")}<br><small>Signature</small></div>`}
function preview(){const d=A.draft;sheet(collect(),d?d.token_no:A.token,d?d.disp_date:A.date,d?d.disp_time:A.time);height()}
function height(){send("streamlit:setFrameHeight",{height:document.body.scrollHeight+12})}
function pills(box,vals,key){vals.forEach(v=>{const b=document.createElement("button");b.className="pill"+(lines[act][key]==v?" on":"");b.textContent=v;b.onclick=()=>{lines[act][key]=lines[act][key]==v?"":v;draw()};box.appendChild(b)})}
function tagText(l){return[[l.ml,l.dosage].filter(Boolean).join(" · ")||"Dose",l.food||"Time"]}
function draw(){$("dose").innerHTML="";$("time").innerHTML="";pills($("dose"),["1-1-1","1-0-1","1-0-0","0-0-1","0-1-0","STAT"],"dosage");
 pills($("time"),["After Food","Before Food","IM","IV","IM / IV","SOS"],"food");pills($("time"),["5 ml","10 ml","15 ml","20 ml"],"ml");
 $("lines").innerHTML="";lines.forEach((l,i)=>{const row=document.createElement("div"),t=tagText(l);row.className="line"+(i==act?" on":"");
  row.innerHTML=`<b>${i+1}.</b><input class="nm" placeholder="Medicine / Inj name" value="${esc(l.name)}"><span class="tag">${esc(t[0])}</span><span class="tag">${esc(t[1])}</span><input class="d" placeholder="days" value="${esc(l.custom_days)}"><button class="x">✕</button>`;
  const[n,d]=row.querySelectorAll("input");n.oninput=()=>{l.name=n.value;preview()};d.oninput=()=>{l.custom_days=d.value;preview()};
  n.onfocus=d.onfocus=()=>{if(act!=i){act=i;const at=n===document.activeElement?0:1;draw();$("lines").children[i].querySelectorAll("input")[at].focus()}};
  row.querySelector(".x").onclick=()=>{lines.splice(i,1);if(!lines.length)lines=[blank()];act=Math.min(act,lines.length-1);draw()};
  $("lines").appendChild(row)});preview()}
function find(){const q=$("q").value.trim().toLowerCase(),bare=m=>m.toLowerCase().replace(/^[a-z]+,\s*/,"");
 let l=A.meds.filter(m=>bare(m).startsWith(q));l=l.concat(A.meds.filter(m=>!l.includes(m)&&m.toLowerCase().includes(q))).slice(0,80);
 $("drop").innerHTML="";l.forEach(m=>{const d=document.createElement("div");d.textContent=m;d.onmousedown=e=>{e.preventDefault();pick(m)};$("drop").appendChild(d)});$("drop").style.display=l.length?"block":"none"}
function pick(m){let i=lines.findIndex(l=>!l.name.trim());if(i<0){lines.push(blank());i=lines.length-1}lines[i].name=m;act=i;$("q").value="";$("drop").style.display="none";draw()}
function load(d){F.forEach(k=>$(k).value=d?(d[k]||""):"");if(!$("gender").value)$("gender").value="Male";uid=d?d.entry_id:newId();
 $("days").value=d?(parseInt(d.common_days)||5):5;
 lines=d&&d.medicines_json.length?d.medicines_json.map(m=>({name:m.name||"",dosage:m.dosage||"",food:m.food||"",ml:"",custom_days:m.days&&m.days!=d.common_days?String(parseInt(m.days)||""):""})):[blank(),blank(),blank(),blank()];
 act=0;$("err").textContent="";$("mode").textContent=d?"✏️ Editing Token #"+d.token_no+" — "+d.patient_name:"Patient details";
 $("bs").style.display=d?"":"none";$("bc").textContent=d?"Cancel":"Clear"}
function busy(on){["bp1","bf","bs","bc"].forEach(i=>$(i).disabled=on)}
function submit(action){if(!$("patient_name").value.trim()){$("err").textContent="Patient Name ఇవ్వండి.";height();return}
 pending=newId();busy(true);$("err").textContent="Saving…";send("streamlit:setComponentValue",{value:{nonce:pending,action,rx:collect()},dataType:"json"})}
$("bp1").onclick=()=>submit("print");$("bf").onclick=()=>submit("forward");$("bs").onclick=()=>submit("save");
$("bc").onclick=()=>{if(A.draft){busy(true);send("streamlit:setComponentValue",{value:{nonce:newId(),action:"cancel"},dataType:"json"})}else{load(null);draw()}};
$("add").onclick=()=>{lines.push(blank());act=lines.length-1;draw()};
$("q").oninput=find;$("q").onfocus=find;$("q").onblur=()=>setTimeout(()=>$("drop").style.display="none",150);
$("q").onkeydown=e=>{if(e.key=="Enter"&&$("drop").firstChild){pick($("drop").firstChild.textContent)}};
[...F].forEach(k=>{$(k).addEventListener("input",preview);$(k).addEventListener("change",preview)});
$("days").addEventListener("input",draw);$("days").addEventListener("change",draw);
window.addEventListener("message",e=>{if(!e.data||e.data.type!="streamlit:render")return;A=e.data.args;
 if(A.form_id!==formId){formId=A.form_id;load(A.draft);busy(false);draw()}else{busy(false);preview();}
 if(A.error&&A.error.nonce===pending){pending=null;busy(false);$("err").textContent=A.error.msg;height()}
 const j=A.print_job;if(j&&j.nonce!==printed){printed=j.nonce;sheet(j.rx,j.rx.token_no,j.rx.disp_date,j.rx.disp_time);setTimeout(()=>{window.print();preview()},300)}});
send("streamlit:componentReady",{apiVersion:1});
</script></body></html>
"""

# -----------------------------------------------------------------------------
# 6. STATION ROUTING (?station=pharmacy -> Pharmacy, default -> Doctor)
# -----------------------------------------------------------------------------
qp = st.query_params
station_raw = str(qp.get("station", qp.get("desk", ""))).strip().lower()
is_doctor_desk = station_raw not in ("pharmacy", "pharm", "counter")

st.markdown(f"""
<div class="top-banner">
    {logo_html}
    <div style="flex:1;min-width:0;">
        <div class="banner-title">{html.escape(CLINIC_NAME)}</div>
        <div class="banner-subtitle">{html.escape(CLINIC_ADDRESS)}</div>
    </div>
    <div id="lg_net_spinner" style="display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,0.16);border:1px solid rgba(255,255,255,0.35);padding:4px 10px;border-radius:16px;font-size:0.75rem;font-weight:800;color:#fef08a;">
        <span style="display:inline-block;width:12px;height:12px;border:2px solid #fef08a;border-top-color:transparent;border-radius:50%;animation:lgSpin 0.8s linear infinite;"></span>
        <span>SYNC</span>
    </div>
    <div class="station-pill">{"DOCTOR DESK" if is_doctor_desk else "PHARMACY DESK"}</div>
</div>
<style>
@keyframes lgSpin {{ to {{ transform: rotate(360deg); }} }}
[data-testid="stStatusWidget"] {{ display: none !important; }}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #e6f2f1 0%, #eef2f7 340px) !important; }
    .top-banner { background: linear-gradient(120deg, #0f766e 0%, #155e75 55%, #1e3a8a 100%) !important; border-bottom: 4px solid #f59e0b; }
    [data-testid="stMetric"] { background:#fff; border:1px solid #cbd5e1; border-left:5px solid #0f766e; border-radius:12px; padding:8px 14px; }
    .stButton button { border-radius:10px; font-weight:700; }
</style>
""", unsafe_allow_html=True)

today_s = today_ist().strftime("%Y-%m-%d")


def load_data(max_age: int = 60) -> list:
    """Shared by doctor and pharmacy screens. Fetches again only when older than max_age seconds."""
    hub = _get_hub()
    now = datetime.now().timestamp()
    if APPS_SCRIPT_URL and (hub["data"] is None or now - hub["ts"] > max_age):
        try:
            res = _parse_api_response(_get_http_session().post(APPS_SCRIPT_URL, json={"action": "get_all_data"}, timeout=15))
        except Exception as e:
            res = {"status": "error", "message": str(e)}
        if res.get("status") == "success":
            hub["data"], hub["ts"] = res, now
        else:
            st.warning("Google Sheet నుంచి డేటా రాలేదు. Sync నొక్కండి.")
    data = hub["data"] or {}
    items = data.get("catalog_items")
    if isinstance(items, list) and len(items) >= 20:
        st.session_state["catalog_items"] = _sort_meds(items)
    return data.get("prescriptions", [])


def call_backend(payload: dict) -> dict:
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set."}
    try:
        return _parse_api_response(_get_http_session().post(APPS_SCRIPT_URL, json=payload, timeout=25))
    except Exception as e:
        return {"status": "error", "message": str(e)}


def patch_hub(entry_id: str, row: dict = None):
    data = _get_hub().get("data")
    if data is None:
        return
    rows = data.get("prescriptions", [])
    old = next((i for i, r in enumerate(rows) if str(r.get("entry_id")) == entry_id), None)
    if row is None:
        if old is not None:
            rows.pop(old)
    elif old is None:
        rows.append(row)
    else:
        rows[old] = row


def for_slip(r: dict) -> dict:
    d = str(r.get("date", ""))[:10]
    return {**{k: str(v) for k, v in r.items()}, "medicines_json": _parse_medicines_list(r.get("medicines_json")),
            "disp_date": format_ddmmyyyy(d), "disp_time": _extract_rx_time(r)}


def token_key(r: dict):
    try:
        return int(float(r.get("token_no", 0)))
    except Exception:
        return 0


def todays(rows: list) -> list:
    return sorted([r for r in rows if normalize_iso_date(r.get("date", "")) == today_s], key=token_key)


def label(r: dict) -> str:
    return f"Token #{token_key(r)} — {r.get('patient_name', '')} ({r.get('age', '')}/{r.get('gender', '')})"


def sync_button(key: str):
    if st.button("🔄 Sync", key=key, use_container_width=True):
        _get_hub()["ts"] = 0
        st.rerun()


def _render_rx_editor_inline(meds, token, date_str, time_str, sign, draft, form_id, print_job, error):
    payload = {
        "meds": meds,
        "token": token,
        "date": date_str,
        "time": time_str,
        "sign": sign,
        "draft": draft,
        "form_id": form_id,
        "print_job": print_job,
        "error": error,
    }
    payload_json = json.dumps(payload).replace("</", "<\\/")
    bridge_script = f"""
    <script>
    (function() {{
        const INIT_ARGS = {payload_json};
        window.parent.postMessage({{type: "streamlit:render", args: INIT_ARGS}}, "*");
        window.addEventListener("message", function(ev) {{
            const d = ev && ev.data;
            if (!d || !d.isStreamlitMessage) return;
            if (d.type === "streamlit:setFrameHeight" && d.height) {{
                const frames = window.parent.document.querySelectorAll("iframe");
                frames.forEach(fr => {{
                    try {{
                        if (fr.contentWindow === window) fr.style.height = d.height + "px";
                    }} catch(e) {{}}
                }});
            }}
            if (d.type === "streamlit:setComponentValue" && d.value) {{
                try {{
                    const doc = window.parent.document;
                    const inp = doc.querySelector('input[aria-label="LG_RX_BRIDGE_VAL"]');
                    if (inp) {{
                        const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                        setter.call(inp, JSON.stringify(d.value));
                        inp.dispatchEvent(new Event("input", {{bubbles: true}}));
                        inp.dispatchEvent(new Event("change", {{bubbles: true}}));
                        const btns = Array.from(doc.querySelectorAll("button"));
                        const sub = btns.find(b => (b.innerText || "").includes("Apply Rx Action"));
                        if (sub) sub.click();
                    }}
                }} catch(e) {{}}
            }}
        }});
    }})();
    </script>
    """
    html_doc = EDITOR_HTML.replace("</body>", bridge_script + "</body>")
    components.html(html_doc, height=820, scrolling=True)


if "catalog_items" not in st.session_state:
    st.session_state["catalog_items"] = _sort_meds(DEFAULT_MEDICINES)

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
    ss = st.session_state
    rx_list = load_data(60)
    today_rx = todays(rx_list)
    next_tok = get_next_token_today(rx_list, today_s)

    m1, m2, m3, m4 = st.columns([1.4, 1.4, 1, 1], vertical_alignment="center")
    m1.metric("Today's patients", len(today_rx))
    m2.metric("Next token", f"#{next_tok}")
    with m3:
        sync_button("doc_sync")
    if m4.button("Logout", key="doc_out_btn", use_container_width=True):
        ss["doctor_authed"] = False
        st.rerun()

    if ss.get("_doc_msg"):
        st.toast(ss.pop("_doc_msg"))
    render_medicine_manager()

    draft = next((r for r in today_rx if str(r.get("entry_id")) == ss.get("_edit_id")), None)
    st.markdown("""<style>div[data-testid="stTextInput"]:has(input[aria-label="LG_RX_BRIDGE_VAL"]),div[data-testid="stButton"]:has(button:contains("Apply Rx Action")){position:absolute!important;left:-9999px!important;opacity:0!important;height:0!important;overflow:hidden!important;}</style>""", unsafe_allow_html=True)
    bridge_raw = st.text_input("LG_RX_BRIDGE_VAL", value="", key=f"lg_rx_bridge_{ss.get('_form_no', 0)}", label_visibility="collapsed")
    apply_clicked = st.button("Apply Rx Action", key=f"lg_rx_apply_{ss.get('_form_no', 0)}")
    _render_rx_editor_inline(
        meds=get_medicine_list(), token=next_tok, date_str=format_ddmmyyyy(today_s),
        time_str=datetime.now(IST).strftime("%I:%M %p"), sign=DOCTOR_SIGN_NAME,
        draft=for_slip(draft) if draft else None, form_id=f"{ss.get('_form_no', 0)}-{ss.get('_edit_id')}-{today_s}",
        print_job=ss.get("_print_job"), error=ss.get("_save_error"),
    )
    value = None
    if apply_clicked and bridge_raw:
        try:
            value = json.loads(bridge_raw)
        except Exception:
            value = None

    if value and value.get("nonce") != ss.get("_done_nonce"):
        ss["_done_nonce"] = value["nonce"]
        action = value.get("action")
        ss.pop("_save_error", None)
        ss.pop("_print_job", None)
        saved = None
        if action != "cancel":
            rx = value.get("rx", {})
            old_status = str(draft.get("status", "")) if draft else ""
            rx.update(doctor_name=DOCTOR_NAME, date=today_s,
                      status="FORWARDED_TO_PHARMACY" if action == "forward" else (old_status or "PRINTED"))
            api = "doctor_forward_pharmacy" if action == "forward" else ("update_prescription" if draft else "save_prescription")
            res = call_backend({"action": api, **rx})
            saved = res.get("rx")
            if res.get("status") != "success" or not saved:
                ss["_save_error"] = {"nonce": value["nonce"], "msg": "Save కాలేదు: " + str(res.get("message") or "Apps Script ని v5 కి అప్డేట్ చేయండి.")}
                st.rerun()
            patch_hub(str(saved["entry_id"]), saved)
            ss["_doc_msg"] = f"✅ Token #{token_key(saved)} saved"
            if action == "print":
                ss["_print_job"] = {"nonce": value["nonce"], "rx": for_slip(saved)}
        ss.pop("_edit_id", None)
        ss["_form_no"] = ss.get("_form_no", 0) + 1
        st.rerun()

    st.markdown(f"### 📋 Today's prescriptions ({len(today_rx)})")
    if today_rx:
        pick = st.selectbox("Select", today_rx[::-1], format_func=label, key="today_pick", label_visibility="collapsed")
        pid = str(pick.get("entry_id"))
        b1, b2, b3 = st.columns(3)
        if b1.button("✏️ Edit", use_container_width=True, key="t_edit"):
            ss["_edit_id"] = pid
            ss.pop("_print_job", None)
            st.rerun()
        if b2.toggle("🖨️ Reprint", key="t_print"):
            render_letterhead_prescription_print(pick)
        sure = b3.checkbox("Confirm delete", key=f"sure_{pid}")
        if b3.button("🗑️ Delete", disabled=not sure, use_container_width=True, key="t_del"):
            res = call_backend({"action": "delete_prescription", "entry_id": pid})
            if res.get("status") == "success" and res.get("deleted"):
                patch_hub(pid)
                st.rerun()
            st.error("Delete కాలేదు. " + str(res.get("message", "")))
    else:
        st.info("ఈరోజు ఇంకా prescriptions లేవు.")

    with st.expander("📅 Last 30 days — view & reprint only"):
        cutoff = (today_ist() - timedelta(days=30)).strftime("%Y-%m-%d")
        q = st.text_input("Search patient name", key="doc_hist_search").strip().lower()
        old = [r for r in rx_list if cutoff <= normalize_iso_date(r.get("date", "")) < today_s
               and q in str(r.get("patient_name", "")).lower()][::-1]
        if old:
            sel = st.selectbox("Prescription", old, key="old_pick",
                               format_func=lambda r: f"{format_ddmmyyyy(normalize_iso_date(r.get('date')))} · {label(r)}")
            if st.toggle("Show print preview", key="old_print"):
                render_letterhead_prescription_print(sel)
        else:
            st.caption("No older prescriptions found.")

# =============================================================================
# SECTION 2: PHARMACY DESK (PRINT & DISPENSE ONLY — NO BILLING/PAYMENTS)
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
    pl.caption(f"Logged in: **{pharm_user}** • Date: **{format_ddmmyyyy(today_s)}** • ప్రతి 20 సెకన్లకు ఆటో అప్డేట్")
    with pr1:
        sync_button("ph_sync_btn")
    if pr2.button("Logout", key="ph_out_btn", use_container_width=True):
        st.session_state["pharm_user"] = None
        st.rerun()

    @st.fragment(run_every=5)
    def pharmacy_board():
        rows = todays(load_data(15))
        waiting = [r for r in rows if r.get("status") in ("FORWARDED_TO_PHARMACY", "READY_FOR_PHARMACY")]
        done = [r for r in rows if r.get("status") == "PHARMACY_PRINTED"]
        c1, c2, c3 = st.columns(3)
        c1.metric("⏳ Waiting", len(waiting))
        c2.metric("✅ Dispensed", len(done))
        c3.metric("👥 Today's patients", len(rows))

        left, right = st.columns([1, 2], gap="medium")
        with left:
            st.markdown("#### 🔔 Queue")
            ids = [str(r.get("entry_id")) for r in waiting]
            names = {str(r.get("entry_id")): label(r) for r in rows}
            sel = st.radio("Waiting", ids, format_func=names.get, key="ph_queue", label_visibility="collapsed") if ids else None
            if not ids:
                st.success("Queue ఖాళీగా ఉంది.")
            done_ids = [str(r.get("entry_id")) for r in done]
            again = st.selectbox("Dispensed today (reprint)", done_ids, index=None, format_func=names.get, key="ph_done_pick")
        with right:
            show = again or sel
            rx = next((r for r in rows if str(r.get("entry_id")) == show), None)
            if rx:
                st.markdown(f"#### 💊 {label(rx)}")
                render_letterhead_prescription_print(rx)
                if rx.get("status") != "PHARMACY_PRINTED" and st.button("✅ Mark Printed & Dispensed", type="primary", use_container_width=True, key=f"ph_ok_{show}"):
                    res = call_backend({"action": "mark_pharmacy_printed", "entry_id": show, "staff_name": pharm_user})
                    if res.get("status") == "success":
                        patch_hub(show, {**rx, "status": "PHARMACY_PRINTED"})
                        st.rerun()
                    st.error("Save కాలేదు. మళ్ళీ ప్రయత్నించండి.")

    pharmacy_board()
