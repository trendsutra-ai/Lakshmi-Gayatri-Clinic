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

def render_live_doctor_preview(token_no: int, disp_date: str, disp_time: str, sign_name: str):
    """Instant postMessage + DOM live prescription preview with zero lag."""
    live_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 6px; color: #000000; background: #ffffff; }}
        .sheet-wrap {{ max-width: 820px; margin: auto; color: #000000; padding: 6px 8px; }}
        .meta {{
            display: flex; justify-content: space-between; font-size: 12.5px;
            padding: 6px 9px; border: 1.5px solid #000000; border-radius: 6px;
            margin-bottom: 6px; flex-wrap: wrap; gap: 6px;
        }}
        .vitals {{
            background: #f8fafc; padding: 6px 9px; border-radius: 6px;
            font-size: 12px; margin-bottom: 6px; border: 1.2px solid #475569;
        }}
        .clinical-box {{
            border: 1px solid #94a3b8; border-radius: 6px;
            padding: 6px 9px; margin-bottom: 8px; font-size: 12.5px;
        }}
        .clinical-row {{ margin-bottom: 4px; padding-bottom: 3px; border-bottom: 1px dashed #cbd5e1; }}
        .clinical-row:last-child {{ margin-bottom: 0; padding-bottom: 0; border-bottom: none; }}
        .clinical-lbl {{ font-size: 11px; font-weight: 800; text-transform: uppercase; margin-bottom: 1px; }}
        .split {{ display: flex; min-height: 190px; padding-top: 4px; }}
        .left-rx {{ width: 78%; padding-right: 8px; }}
        .right-adv {{ width: 22%; border-left: 1px solid #94a3b8; padding-left: 8px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
        thead tr {{ border-bottom: 1.5px solid #000000; }}
        th {{ text-align: left; padding: 4px 3px; font-size: 11.5px; font-weight: 800; }}
        .sign-area {{ margin-top: 28px; display: flex; justify-content: flex-end; page-break-inside: avoid; }}
        .sign-box {{
            border-top: 1.2px solid #000000; padding-top: 4px; min-width: 190px;
            text-align: center; font-size: 13px; font-weight: 800;
        }}
        @page {{ size: A4; margin: 0; }}
        @media print {{ body {{ padding: 0; }} }}
    </style>
    </head>
    <body>
        <div class="sheet-wrap">
            <div class="meta">
                <div><strong>Patient:</strong> <span id="lp_name">—</span> &nbsp;|&nbsp; <strong>Age/Sex:</strong> <span id="lp_age">—</span> / <span id="lp_sex">Male</span></div>
                <div><strong>Token:</strong> #{token_no} &nbsp;|&nbsp; <strong>Date:</strong> {html.escape(disp_date)} &nbsp;|&nbsp; <strong>Time:</strong> {html.escape(disp_time)}</div>
            </div>
            <div class="vitals">
                <strong>Vitals:</strong> &nbsp; BP: <strong id="lp_bp">-</strong> &bull; Temp: <strong id="lp_temp">-</strong> &bull; Pulse/SpO2: <strong id="lp_pulse">-</strong> &bull; RBS: <strong id="lp_rbs">-</strong>
            </div>
            <div class="clinical-box">
                <div class="clinical-row"><div class="clinical-lbl">Diagnosis</div><div id="lp_diag">&nbsp;</div></div>
                <div class="clinical-row"><div class="clinical-lbl">Complaints</div><div id="lp_comp">&nbsp;</div></div>
            </div>
            <div class="split">
                <div class="left-rx">
                    <div style="font-size:16px; font-weight:800; margin-bottom:4px;">℞</div>
                    <table>
                        <thead>
                            <tr>
                                <th style="width:7%;">No.</th>
                                <th style="width:45%;">Medicine / Inj Name</th>
                                <th style="width:22%;">Dosage</th>
                                <th style="width:26%;" id="lp_timing_hdr">5 Days · Timing</th>
                            </tr>
                        </thead>
                        <tbody id="lp_meds_body"></tbody>
                    </table>
                </div>
                <div class="right-adv">
                    <div style="font-size:13px; font-weight:800; margin-bottom:4px; text-decoration:underline;">Advice</div>
                    <div style="font-size:12px; line-height:1.4;" id="lp_adv"></div>
                </div>
            </div>
            <div class="sign-area">
                <div class="sign-box">{html.escape(sign_name)}<br><span style="font-size:10.5px;font-weight:600;">Signature</span></div>
            </div>
        </div>
        <script>
        let latestRxPayload = {{ days: 5, lines: [] }};
        function esc(s) {{
            return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
        }}
        function fmtVital(val, unit) {{
            const v = String(val || "").trim();
            if (!v || v === "-") return "-";
            return v.toLowerCase().includes(unit.toLowerCase()) ? v : (v + " " + unit);
        }}
        function readParentVal(ariaLabel) {{
            try {{
                const doc = window.parent.document;
                const el = doc.querySelector('input[aria-label="' + ariaLabel + '"]') || doc.querySelector('textarea[aria-label="' + ariaLabel + '"]');
                return el ? (el.value || "") : "";
            }} catch(e) {{ return ""; }}
        }}
        function readParentSex() {{
            try {{
                const doc = window.parent.document;
                const sel = doc.querySelector('div[data-testid="stSelectbox"]');
                if (!sel) return "Male";
                const txt = (sel.innerText || "").trim();
                if (txt.includes("Female")) return "Female";
                if (txt.includes("Other")) return "Other";
                return "Male";
            }} catch(e) {{ return "Male"; }}
        }}
        function renderMedsTable(parsed) {{
            const cDays = parseInt(parsed.days || 5, 10) || 5;
            const cDaysHdr = cDays === 1 ? "1 Day" : (cDays + " Days");
            document.getElementById("lp_timing_hdr").textContent = cDaysHdr + " · Timing";
            const tbody = document.getElementById("lp_meds_body");
            let rowsHtml = "";
            let idx = 0;
            (parsed.lines || []).forEach(line => {{
                const nm = String(line.name || "").trim();
                if (!nm) return;
                idx += 1;
                let dos = String(line.dosage || "").trim();
                const ml = String(line.ml || "").trim();
                if (ml && !dos.includes(ml)) dos = dos ? (ml + " · " + dos) : ml;
                const cd = String(line.custom_days || "").replace(/\D/g, "");
                const dStr = cd ? (parseInt(cd, 10) === 1 ? "1 Day" : (parseInt(cd, 10) + " Days")) : (dos.toUpperCase() === "STAT" ? "1 Day" : cDaysHdr);
                const food = String(line.food || "").trim();
                const timingCell = (dStr && dStr !== cDaysHdr && dos.toUpperCase() !== "STAT" && food) ? (food + " (" + dStr + ")") : food;
                rowsHtml += '<tr>' +
                    '<td style="padding:5px 3px;">' + idx + '.</td>' +
                    '<td style="padding:5px 3px; font-weight:700;">' + esc(nm) + '</td>' +
                    '<td style="padding:5px 3px;">' + esc(dos) + '</td>' +
                    '<td style="padding:5px 3px;">' + esc(timingCell) + '</td>' +
                '</tr>';
            }});
            tbody.innerHTML = rowsHtml;
        }}
        function updateLivePreview() {{
            const ptName = readParentVal("Patient Name*").trim();
            const ptAge = readParentVal("Age").trim();
            const ptSex = readParentSex();
            const bp = readParentVal("BP");
            const temp = readParentVal("Temp");
            const pulse = readParentVal("Pulse/SpO2").trim() || "-";
            const rbs = readParentVal("RBS");
            const diag = readParentVal("Diagnosis").trim();
            const comp = readParentVal("Complaints").trim();
            const adv = readParentVal("Advice").trim();

            document.getElementById("lp_name").textContent = ptName || "—";
            document.getElementById("lp_age").textContent = ptAge || "—";
            document.getElementById("lp_sex").textContent = ptSex || "Male";
            document.getElementById("lp_bp").textContent = fmtVital(bp, "mmHg");
            document.getElementById("lp_temp").textContent = fmtVital(temp, "°F");
            document.getElementById("lp_pulse").textContent = pulse;
            document.getElementById("lp_rbs").textContent = fmtVital(rbs, "mg/dL");
            document.getElementById("lp_diag").innerHTML = diag ? esc(diag).replace(/\n/g, "<br>") : "&nbsp;";
            document.getElementById("lp_comp").innerHTML = comp ? esc(comp).replace(/\n/g, "<br>") : "&nbsp;";
            document.getElementById("lp_adv").innerHTML = adv ? esc(adv).replace(/\n/g, "<br>") : "";

            const rxRaw = readParentVal("RX_DATA_SYNC");
            if (rxRaw) {{
                try {{ latestRxPayload = JSON.parse(rxRaw); }} catch(e) {{}}
            }}
            renderMedsTable(latestRxPayload);
        }}
        window.addEventListener("message", function(ev) {{
            const d = ev && ev.data;
            if (d && d.type === "LG_RX_LIVE" && d.payload) {{
                latestRxPayload = d.payload;
                updateLivePreview();
            }}
        }});
        setInterval(updateLivePreview, 120);
        updateLivePreview();
        </script>
    </body>
    </html>
    """
    components.html(live_html, height=560, scrolling=True)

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
    <div class="station-pill">{"DOCTOR DESK" if is_doctor_desk else "PHARMACY DESK"}</div>
</div>
""", unsafe_allow_html=True)

# Non-blocking fast state sync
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
        elif APPS_SCRIPT_URL and not st.session_state.get("_seeded_catalog"):
            st.session_state["_seeded_catalog"] = True
            seeded = _sort_meds(DEFAULT_MEDICINES)
            st.session_state["catalog_items"] = seeded
            post_backend_async({"action": "init_medicine_catalog", "medicines": seeded})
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

    top_l, top_r1, top_r2 = st.columns([4.5, 1.2, 1.2])
    with top_l:
        st.caption(f"Doctor: **{DOCTOR_NAME}** • Date: **{today_ist().strftime('%d-%m-%Y')}** • Today's Patients: **{today_count}** • Next Token: **#{next_tok}**")
    with top_r1:
        if st.button("🔄 Sync", key="doc_ref_btn", use_container_width=True):
            _get_hub()["data"] = None
            st.session_state["_remote_epoch"] = epoch + 1
            st.rerun()
    with top_r2:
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
            with p1:
                pt_name = st.text_input("Patient Name*", placeholder="Patient full name", key=f"d_pt_{rx_key}")
            with p2:
                pt_age = st.text_input("Age", placeholder="42 Y", key=f"d_age_{rx_key}")
            with p3:
                pt_gender = st.selectbox("Sex", ["Male", "Female", "Other"], key=f"d_sex_{rx_key}")
            with p4:
                doc_name = st.text_input("Doctor", value=DOCTOR_NAME, key=f"d_doc_{rx_key}")

            v1, v2, v3, v4 = st.columns(4)
            with v1:
                pt_bp = st.text_input("BP", placeholder="120/80", key=f"d_bp_{rx_key}")
            with v2:
                pt_temp = st.text_input("Temp", placeholder="98.6", key=f"d_tmp_{rx_key}")
            with v3:
                pt_pulse = st.text_input("Pulse/SpO2", placeholder="78/99%", key=f"d_pls_{rx_key}")
            with v4:
                pt_rbs = st.text_input("RBS", placeholder="110", key=f"d_rbs_{rx_key}")
            st.markdown('</div>', unsafe_allow_html=True)

            dc1, dc2 = st.columns(2)
            with dc1:
                pt_diag = st.text_area("Diagnosis", height=54, placeholder="Diagnosis...", key=f"d_diag_{rx_key}")
            with dc2:
                pt_comp = st.text_area("Complaints", height=54, placeholder="Symptoms...", key=f"d_comp_{rx_key}")

            init_payload = json.dumps({"days": 5, "lines": default_lines})
            rx_json_raw = st.text_input("RX_DATA_SYNC", value=init_payload, key=f"rx_sync_{rx_key}", label_visibility="collapsed")
            st.markdown("""<style>div[data-testid="stTextInput"]:has(input[aria-label="RX_DATA_SYNC"]){position:absolute!important;left:-9999px!important;opacity:0!important;}</style>""", unsafe_allow_html=True)
            safe_b64 = base64.b64encode(init_payload.encode("utf-8")).decode("utf-8")
            med_catalog_json = json.dumps(get_medicine_list()).replace("</", "<\\/")

            components.html(f"""
            <!DOCTYPE html><html><head><meta charset="utf-8"><style>
                *{{box-sizing:border-box;font-family:Arial,sans-serif;}}
                body{{margin:0;padding:2px;background:transparent;color:#0f172a;}}
                .rx-top-bar{{background:#e6eceb;border:1px solid #94a3b8;border-radius:8px;padding:6px 8px;margin-bottom:5px;}}
                .rx-bar-row{{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-bottom:4px;}}
                .rx-bar-row:last-child{{margin-bottom:0;}}
                .rx-grp-lbl{{font-size:11px;font-weight:800;color:#0f766e;text-transform:uppercase;}}
                .pill{{background:#fff;border:1px solid #64748b;border-radius:6px;padding:3px 7px;font-size:11.5px;font-weight:700;cursor:pointer;}}
                .pill.selected{{background:#0f766e;border-color:#0f766e;color:#fff;}}
                .rx-line-row{{display:flex;align-items:center;gap:5px;padding:4px 6px;margin-bottom:4px;border-bottom:1px solid #64748b;border-radius:6px;}}
                .rx-line-row.active-line{{background:#e6f4f1;border-bottom:1.5px solid #14b8a6;}}
                .med-inp{{flex:1;min-width:120px;background:transparent;border:none;border-bottom:1px dashed #94a3b8;font-size:13px;font-weight:700;padding:2px 4px;outline:none;color:#0f172a;}}
                .badge{{background:#f1f5f9;border:1px solid #94a3b8;font-size:11px;font-weight:700;padding:2px 6px;border-radius:5px;}}
                .days-inp{{width:44px;background:#f1f5f9;border:1px solid #94a3b8;font-size:11px;font-weight:700;padding:2px 3px;border-radius:5px;text-align:center;}}
                .add-btn{{margin-top:4px;background:#f0fdfa;border:1px dashed #0f766e;color:#0f766e;font-size:12px;font-weight:800;padding:4px 10px;border-radius:7px;cursor:pointer;}}
                .drop-item:hover{{background:#f0fdfa;color:#0f766e;}}
            </style></head><body>
                <div class="rx-top-bar">
                    <div class="rx-bar-row" style="justify-content:space-between;border-bottom:1px dashed #99f6e4;padding-bottom:4px;">
                        <span class="rx-grp-lbl">Quick Pick ({len(get_medicine_list())}):</span>
                        <div style="position:relative;flex:1;max-width:300px;">
                            <input type="text" id="medSearch" placeholder="Type letter/name (Dolo, Pan...)" autocomplete="off" style="width:100%;border:1.5px solid #0f766e;border-radius:6px;padding:4px 8px;font-size:12.5px;font-weight:700;" />
                            <div id="medDrop" style="display:none;position:absolute;top:30px;left:0;right:0;max-height:170px;overflow-y:auto;background:#fff;border:1.5px solid #0f766e;border-radius:6px;z-index:9999;box-shadow:0 6px 16px rgba(0,0,0,0.15);"></div>
                        </div>
                    </div>
                    <div class="rx-bar-row">
                        <span class="rx-grp-lbl">Dose:</span>
                        <div id="dosageRadios" style="display:inline-flex;flex-wrap:wrap;gap:3px;"></div>
                        <div style="margin-left:auto;display:inline-flex;align-items:center;gap:3px;background:#fff;border:1.5px solid #0f766e;border-radius:6px;padding:1px 6px;">
                            <input type="number" id="commonDays" min="1" max="90" value="5" style="width:32px;border:none;font-weight:800;text-align:center;" />
                            <span style="font-size:11px;font-weight:800;color:#0f766e;">d</span>
                        </div>
                    </div>
                    <div class="rx-bar-row">
                        <span class="rx-grp-lbl">Time:</span>
                        <div id="timingRadios" style="display:inline-flex;flex-wrap:wrap;gap:3px;"></div>
                    </div>
                </div>
                <div id="linesWrap"></div>
                <button type="button" class="add-btn" onclick="addLine()">+ Add Line</button>
                <script>
                const DOSAGE_OPTS = ["1-1-1","1-0-1","1-0-0","0-0-1","0-1-0","STAT"];
                const TIMING_OPTS = ["After Food","Before Food","IM","IV","IM / IV","SOS"];
                const MED_CATALOG = {med_catalog_json};
                let state = {{days:5,lines:[{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}},{{name:"",dosage:"",food:"",ml:"",custom_days:""}}]}};
                try {{ const d = JSON.parse(atob("{safe_b64}")); if(d && Array.isArray(d.lines)) state = d; }} catch(e){{}}
                let activeIdx = 0;
                function syncParent(){{
                    try{{ window.parent.postMessage({{type:"LG_RX_LIVE", payload:state}}, "*"); }}catch(e){{}}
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
                    state.lines.forEach((line, idx) => {{
                        const row = document.createElement("div");
                        row.className = "rx-line-row" + (idx===activeIdx?" active-line":"");
                        row.onclick = () => {{ if(activeIdx !== idx) setActiveRow(idx); }};
                        const num = document.createElement("span"); num.textContent = (idx+1)+"."; num.style.cssText="font-weight:800;color:#0f766e;width:18px;";
                        const inp = document.createElement("input"); inp.className="med-inp"; inp.placeholder="Medicine / Inj Name..."; inp.value=line.name||"";
                        inp.onfocus = () => {{ if(activeIdx !== idx) setActiveRow(idx); }};
                        inp.oninput = (e) => {{ state.lines[idx].name = e.target.value; syncParent(); }};
                        const dBadge = document.createElement("span"); dBadge.className="badge"; dBadge.textContent=[line.ml,line.dosage].filter(Boolean).join("·")||"Dose";
                        const tBadge = document.createElement("span"); tBadge.className="badge"; tBadge.textContent=line.food||"Time";
                        const cDays = document.createElement("input"); cDays.className="days-inp"; cDays.placeholder=(state.days||5)+"d"; cDays.value=line.custom_days||"";
                        cDays.oninput = (e) => {{ state.lines[idx].custom_days = e.target.value; syncParent(); }};
                        row.append(num, inp, dBadge, tBadge, cDays);
                        wrap.appendChild(row);
                    }});
                }}
                function renderAll(){{ renderRadios(); renderLines(); }}
                function addLine(){{ state.lines.push({{name:"",dosage:"",food:"",ml:"",custom_days:""}}); activeIdx=state.lines.length-1; renderAll(); syncParent(); }}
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
                renderAll();
                </script>
            </body></html>
            """, height=265, scrolling=False)

            advice_notes = st.text_area("Advice", height=54, placeholder="• CBC, RBS • Review after 5 days", key=f"d_adv_{rx_key}")

            print_sub = False
            fwd_sub = st.form_submit_button("💊 Forward to Pharmacy", type="primary", use_container_width=True)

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
        st.session_state["latest_rx_id"] = new_rx["entry_id"]
        st.session_state["_doc_fver"] = fver + 1
        if is_fwd:
            st.session_state.pop("doc_print_preview", None)
            st.session_state["_doc_msg"] = f"✅ Token #{next_tok} ({new_rx['patient_name']}) forwarded to Pharmacy Desk!"
        else:
            st.session_state["doc_print_preview"] = new_rx
            st.session_state["_auto_trigger_print"] = True
            st.session_state["_doc_msg"] = f"🖨️ Token #{next_tok} ({new_rx['patient_name']}) ready to print! Form reset for next patient."
        post_backend_async({"action": "doctor_forward_pharmacy" if is_fwd else "save_prescription", **new_rx})
        st.rerun()

    with col_preview:
        if st.session_state.get("doc_print_preview"):
            auto_pr = bool(st.session_state.pop("_auto_trigger_print", False))
            render_letterhead_prescription_print(st.session_state["doc_print_preview"], auto_print=auto_pr)
            if st.button("🧹 New Blank Preview", key="clear_pr_prev_btn", use_container_width=True):
                st.session_state.pop("doc_print_preview", None)
                st.rerun()
        else:
            render_live_doctor_preview(
                token_no=next_tok,
                disp_date=today_ist().strftime("%d-%m-%Y"),
                disp_time=datetime.now(IST).strftime("%I:%M %p"),
                sign_name=DOCTOR_SIGN_NAME,
            )
            if st.button("🖨️ Print Rx", key="side_print_rx_btn", type="primary", use_container_width=True):
                raw_sync = st.session_state.get(f"rx_sync_{rx_key}", "") or st.session_state.get("_last_live_rx_json", "")
                clean_meds, c_days_str = _build_clean_meds(raw_sync)
                pt_val = str(st.session_state.get(f"d_pt_{rx_key}", "") or "").strip() or f"Patient #{next_tok}"
                new_rx = {
                    "entry_id": f"RX-{today_s.replace('-', '')}-{next_tok}",
                    "token_no": next_tok,
                    "date": today_s,
                    "patient_name": pt_val,
                    "age": str(st.session_state.get(f"d_age_{rx_key}", "") or "").strip(),
                    "gender": str(st.session_state.get(f"d_sex_{rx_key}", "Male") or "Male"),
                    "doctor_name": str(st.session_state.get(f"d_doc_{rx_key}", DOCTOR_NAME) or DOCTOR_NAME).strip(),
                    "bp": str(st.session_state.get(f"d_bp_{rx_key}", "") or "").strip(),
                    "temp": str(st.session_state.get(f"d_tmp_{rx_key}", "") or "").strip(),
                    "pulse_spo2": str(st.session_state.get(f"d_pls_{rx_key}", "") or "").strip(),
                    "rbs": str(st.session_state.get(f"d_rbs_{rx_key}", "") or "").strip(),
                    "diagnosis": str(st.session_state.get(f"d_diag_{rx_key}", "") or "").strip(),
                    "complaints": str(st.session_state.get(f"d_comp_{rx_key}", "") or "").strip(),
                    "common_days": c_days_str,
                    "medicines_json": clean_meds,
                    "advice_notes": str(st.session_state.get(f"d_adv_{rx_key}", "") or "").strip(),
                    "status": "PRINTED",
                    "created_at": now_ist_str(),
                    "updated_at": now_ist_str(),
                }
                st.session_state["clinic_rx_list"] = rx_list + [new_rx]
                st.session_state["latest_rx_id"] = new_rx["entry_id"]
                st.session_state["_doc_fver"] = fver + 1
                st.session_state["doc_print_preview"] = new_rx
                st.session_state["_auto_trigger_print"] = True
                st.session_state["_doc_msg"] = f"🖨️ Token #{next_tok} ({pt_val}) printed & saved! Form reset."
                post_backend_async({"action": "save_prescription", **new_rx})
                st.rerun()

    # -------------------------------------------------------------------------
    # 1-MONTH PRESCRIPTION HISTORY WITH CHECKBOX SELECT -> EDIT / REPRINT / DELETE
    # -------------------------------------------------------------------------
    cutoff_30 = (today_ist() - timedelta(days=30)).strftime("%Y-%m-%d")
    month_rx = [r for r in st.session_state["clinic_rx_list"] if normalize_iso_date(r.get("date", "")) >= cutoff_30]

    st.markdown(f"#### Prescription History (Last 1 Month — {len(month_rx)})")
    search_pt = st.text_input("Search patient in 1-month history", placeholder="Type patient name...", key="doc_hist_search").strip().lower()
    filtered_rx = list(reversed([r for r in month_rx if not search_pt or search_pt in str(r.get("patient_name", "")).lower()]))

    selected_rx_id = None
    if filtered_rx:
        hdr_cols = st.columns([0.55, 1.05, 0.75, 1.7, 1.0, 1.3, 2.5, 1.15])
        headers = ["Select", "Date", "Token", "Patient", "Age/Sex", "Diagnosis", "Medicines", "Status"]
        for hc, htxt in zip(hdr_cols, headers):
            hc.markdown(f"**{htxt}**")

        checked_ids = []
        for idx, r in enumerate(filtered_rx):
            rid = str(r.get("entry_id", f"row_{idx}"))
            row_cols = st.columns([0.55, 1.05, 0.75, 1.7, 1.0, 1.3, 2.5, 1.15])
            is_chk = row_cols[0].checkbox("", key=f"hist_chk_{rid}_{idx}", label_visibility="collapsed")
            if is_chk:
                checked_ids.append(rid)
            row_cols[1].write(format_ddmmyyyy(r.get("date", "")))
            row_cols[2].write(f"#{r.get('token_no', '')}")
            row_cols[3].write(str(r.get("patient_name", "")))
            row_cols[4].write(f"{r.get('age', '')}/{r.get('gender', '')}")
            row_cols[5].write(str(r.get("diagnosis", "") or "—"))
            row_cols[6].write(_format_rx_summary_text(r.get("medicines_json", [])))
            row_cols[7].write(str(r.get("status", "")))

        if len(checked_ids) > 1:
            st.info("Multiple rows ticked — showing the latest ticked prescription below.")
        if checked_ids:
            selected_rx_id = checked_ids[-1]

    if selected_rx_id:
        target_rx = next((r for r in st.session_state["clinic_rx_list"] if str(r.get("entry_id", "")) == selected_rx_id), None)
        if target_rx:
            st.markdown("---")
            st.markdown(f"### 📋 Selected Prescription Display — Token #{target_rx.get('token_no', '')} ({target_rx.get('patient_name', '')})")
            render_letterhead_prescription_print(target_rx, auto_print=bool(st.session_state.pop("_reprint_auto", False)))

            with st.expander("✏️ Edit Selected Prescription", expanded=True):
                ed_pt = st.text_input("Patient Name", value=str(target_rx.get("patient_name", "")), key=f"ed_pt_{selected_rx_id}")
                ed_diag = st.text_area("Diagnosis", value=str(target_rx.get("diagnosis", "")), height=58, key=f"ed_diag_{selected_rx_id}")
                ed_comp = st.text_area("Complaints", value=str(target_rx.get("complaints", "")), height=58, key=f"ed_comp_{selected_rx_id}")

                cur_meds = list(_parse_medicines_list(target_rx.get("medicines_json", [])))
                extra_key = f"_ed_extra_{selected_rx_id}"
                extra_rows = int(st.session_state.get(extra_key, 0))
                def_days = str(target_rx.get("common_days", "") or "5 Days").strip() or "5 Days"
                for _ in range(extra_rows):
                    cur_meds.append({"name": "", "dosage": "1-0-1", "food": "After Food", "days": def_days})

                med_options = get_medicine_list()
                updated_meds = []
                st.markdown("**Edit Medicines:**")
                for m_i, m in enumerate(cur_meds):
                    mc1, mc2, mc3, mc4 = st.columns([2.5, 1.1, 1.1, 0.9])
                    cur_nm = str(m.get("name", "")).strip()
                    choices = ([""] if not cur_nm else []) + ([cur_nm] if cur_nm and cur_nm not in med_options else []) + med_options
                    with mc1:
                        sel_nm = st.selectbox(f"Med {m_i+1}", choices, index=choices.index(cur_nm) if cur_nm in choices else 0, key=f"ed_nm_{selected_rx_id}_{m_i}_{extra_rows}")
                    with mc2:
                        sel_ds = st.text_input(f"Dosage {m_i+1}", value=str(m.get("dosage", "")), key=f"ed_ds_{selected_rx_id}_{m_i}_{extra_rows}")
                    with mc3:
                        sel_fd = st.text_input(f"Timing {m_i+1}", value=str(m.get("food", "")), key=f"ed_fd_{selected_rx_id}_{m_i}_{extra_rows}")
                    with mc4:
                        sel_dy = st.text_input(f"Days {m_i+1}", value=str(m.get("days", "")), key=f"ed_dy_{selected_rx_id}_{m_i}_{extra_rows}")
                    if sel_nm.strip():
                        updated_meds.append({"name": sel_nm.strip(), "dosage": sel_ds.strip(), "food": sel_fd.strip(), "days": sel_dy.strip()})

                add_c1, add_c2 = st.columns([1.4, 3.6])
                with add_c1:
                    if st.button("➕ Add Medicine Row", key=f"add_ed_row_{selected_rx_id}", use_container_width=True):
                        st.session_state[extra_key] = extra_rows + 1
                        st.rerun()

                ed_adv = st.text_area("Advice", value=str(target_rx.get("advice_notes", "")), height=58, key=f"ed_adv_{selected_rx_id}")
                ac1, ac2, ac3 = st.columns(3)
                with ac1:
                    save_sel = st.button("💾 Save Changes", type="primary", key=f"save_sel_{selected_rx_id}", use_container_width=True)
                with ac2:
                    reprint_sel = st.button("🖨️ Save & Reprint", key=f"reprint_sel_{selected_rx_id}", use_container_width=True)
                with ac3:
                    del_sel = st.button("🗑️ Delete", key=f"del_sel_{selected_rx_id}", use_container_width=True)

                if save_sel or reprint_sel:
                    target_rx["patient_name"] = ed_pt.strip() or target_rx.get("patient_name", "")
                    target_rx["diagnosis"] = ed_diag.strip()
                    target_rx["complaints"] = ed_comp.strip()
                    target_rx["medicines_json"] = updated_meds
                    target_rx["advice_notes"] = ed_adv.strip()
                    target_rx["updated_at"] = now_ist_str()
                    st.session_state.pop(extra_key, None)
                    post_backend_async({"action": "update_prescription", **target_rx})
                    if reprint_sel:
                        st.session_state["_reprint_auto"] = True
                        st.success("Saved & triggered print for selected prescription!")
                    else:
                        st.success("Changes saved!")
                    st.rerun()

                if del_sel:
                    st.session_state["clinic_rx_list"] = [
                        r for r in st.session_state["clinic_rx_list"]
                        if str(r.get("entry_id", "")) != selected_rx_id
                    ]
                    if str((st.session_state.get("doc_print_preview") or {}).get("entry_id", "")) == selected_rx_id:
                        st.session_state.pop("doc_print_preview", None)
                    st.session_state.pop(extra_key, None)
                    post_backend_async({"action": "delete_prescription", "entry_id": selected_rx_id})
                    st.success("Selected prescription deleted.")
                    st.rerun()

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
    with pl:
        st.caption(f"Logged in: **{pharm_user}** (PHARMACY DESK) • Date: **{today_ist().strftime('%d-%m-%Y')}**")
    with pr1:
        if st.button("🔄 Sync", key="ph_sync_btn", use_container_width=True):
            _get_hub()["data"] = None
            st.session_state["_remote_epoch"] = epoch + 1
            st.rerun()
    with pr2:
        if st.button("Logout", key="ph_out_btn", use_container_width=True):
            st.session_state["pharm_user"] = None
            st.rerun()

    forwarded_rx = [
        r for r in rx_list
        if str(r.get("status", "")).strip() in ("FORWARDED_TO_PHARMACY", "READY_FOR_PHARMACY")
    ]

    if forwarded_rx:
        opts = [
            f"Token #{r.get('token_no', '')} — {r.get('patient_name', '')} ({format_ddmmyyyy(r.get('date', ''))})"
            for r in forwarded_rx
        ]
        sel_i = st.selectbox("Doctor Forwarded Prescriptions (Select to Print & Dispense)", range(len(opts)), format_func=lambda i: opts[i], key="ph_fwd_pick")
        target_rx = forwarded_rx[sel_i]
        render_letterhead_prescription_print(target_rx, auto_print=False)
        if st.button("✅ Mark Printed & Dispensed", type="primary", key=f"ph_done_{target_rx.get('entry_id', '')}", use_container_width=True):
            rx_id = str(target_rx.get("entry_id", ""))
            for item in st.session_state["clinic_rx_list"]:
                if str(item.get("entry_id", "")) == rx_id:
                    item["status"] = "PHARMACY_PRINTED"
            post_backend_async({"action": "mark_pharmacy_printed", "entry_id": rx_id, "staff_name": pharm_user})
            st.success(f"Completed Token #{target_rx.get('token_no', '')} — {target_rx.get('patient_name', '')}")
            st.rerun()
    else:
        st.info("No prescriptions forwarded by Doctor right now.")
