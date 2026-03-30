from __future__ import annotations

import json
import mimetypes
import os
import re
import sqlite3
import threading
import time
import traceback
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html import unescape
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
STATIC_DIR = APP_DIR / "static"
DB_PATH = DATA_DIR / "portfolio.db"
MAP_PATH = DATA_DIR / "public_equity_map.json"
PID_PATH = APP_DIR / "run" / "server.pid"

HOST = "127.0.0.1"
PORT = 8765
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0 Safari/537.36"
)
RANKING_INTERVAL_SECONDS = 12 * 60 * 60
HOLDINGS_INTERVAL_SECONDS = 10 * 60
FX_CACHE_TTL_SECONDS = 60 * 60
MAX_WORKERS = 6

EXCHANGE_CURRENCY = {
    "NASDAQ": "USD",
    "NYSE": "USD",
    "NYSEARCA": "USD",
    "NYSEAMERICAN": "USD",
    "OTCMKTS": "USD",
    "HKG": "HKD",
    "NSE": "INR",
    "BSE": "INR",
    "TYO": "JPY",
    "SHA": "CNY",
    "SHE": "CNY",
    "EPA": "EUR",
    "ETR": "EUR",
    "BME": "EUR",
    "SWX": "CHF",
    "LON": "GBP",
    "ASX": "AUD",
    "BMV": "MXN",
    "IDX": "IDR",
}

QUOTE_METADATA = {
    "TSLA:NASDAQ": {
        "sector": "Transportation Technology",
        "subsector": "Electric Vehicles and Autonomy",
        "themes": ["EV platforms", "Autonomous driving", "Energy storage"],
        "projects": ["Tesla vehicle lineup", "Full Self-Driving", "Megapack and battery systems"],
    },
    "GOOGL:NASDAQ": {
        "sector": "Digital Platforms",
        "subsector": "Search, Cloud and AI Infrastructure",
        "themes": ["Search ads", "Google Cloud", "Generative AI"],
        "projects": ["Google Search", "Google Cloud", "Gemini AI products"],
    },
    "ORCL:NYSE": {
        "sector": "Enterprise Software",
        "subsector": "Databases and Cloud Infrastructure",
        "themes": ["Databases", "Enterprise cloud", "AI infrastructure"],
        "projects": ["Oracle Database", "OCI cloud", "Enterprise apps"],
    },
    "AMZN:NASDAQ": {
        "sector": "Internet Commerce",
        "subsector": "E-commerce and Cloud Computing",
        "themes": ["Marketplace", "AWS", "Logistics"],
        "projects": ["Amazon retail platform", "AWS", "Fulfillment network"],
    },
    "META:NASDAQ": {
        "sector": "Consumer Internet",
        "subsector": "Social Platforms and AI Advertising",
        "themes": ["Social platforms", "Digital ads", "AI models"],
        "projects": ["Facebook and Instagram", "WhatsApp", "Meta AI stack"],
    },
    "MC:EPA": {
        "sector": "Luxury",
        "subsector": "Global Luxury Brands",
        "themes": ["Fashion houses", "Leather goods", "Luxury retail"],
        "projects": ["Louis Vuitton", "Dior", "LVMH brand portfolio"],
    },
    "MSFT:NASDAQ": {
        "sector": "Software and Cloud",
        "subsector": "Productivity Software and AI Cloud",
        "themes": ["Enterprise software", "Cloud platforms", "AI copilots"],
        "projects": ["Microsoft 365", "Azure", "Copilot product line"],
    },
    "BRK.B:NYSE": {
        "sector": "Conglomerate",
        "subsector": "Insurance and Capital Allocation",
        "themes": ["Insurance float", "Industrial holdings", "Public equity allocation"],
        "projects": ["Berkshire insurance units", "BNSF", "Berkshire portfolio"],
    },
    "NVDA:NASDAQ": {
        "sector": "Semiconductors",
        "subsector": "AI Accelerators and Computing Platforms",
        "themes": ["GPUs", "AI data centers", "Developer platforms"],
        "projects": ["GeForce and data center GPUs", "CUDA ecosystem", "AI networking"],
    },
    "DELL:NYSE": {
        "sector": "Enterprise Hardware",
        "subsector": "Servers, PCs and Infrastructure Solutions",
        "themes": ["Servers", "PCs", "Enterprise infrastructure"],
        "projects": ["Dell client devices", "PowerEdge servers", "Infrastructure solutions"],
    },
    "WMT:NYSE": {
        "sector": "Retail",
        "subsector": "Discount Retail and Consumer Distribution",
        "themes": ["Big-box retail", "Grocery", "Omnichannel logistics"],
        "projects": ["Walmart stores", "Sam's Club", "Walmart e-commerce"],
    },
    "ITX:BME": {
        "sector": "Retail",
        "subsector": "Fast Fashion and Global Apparel",
        "themes": ["Fast fashion", "Store network", "Apparel logistics"],
        "projects": ["Zara", "Inditex brand portfolio", "Global retail footprint"],
    },
    "AMX:NYSE": {
        "sector": "Telecom",
        "subsector": "Wireless and Broadband Infrastructure",
        "themes": ["Mobile networks", "Fiber", "Latin American telecom"],
        "projects": ["America Movil mobile business", "Fixed broadband", "Regional telecom assets"],
    },
    "RELIANCE:NSE": {
        "sector": "Energy and Consumer Platforms",
        "subsector": "Refining, Retail and Digital Services",
        "themes": ["Energy", "Telecom", "Retail"],
        "projects": ["Reliance retail", "Jio platforms", "Energy and new materials"],
    },
    "OR:EPA": {
        "sector": "Consumer Brands",
        "subsector": "Beauty and Cosmetics",
        "themes": ["Beauty brands", "Premium cosmetics", "Global consumer distribution"],
        "projects": ["L'Oreal brand portfolio", "Skincare and cosmetics", "Global beauty channels"],
    },
    "ADANIENT:NSE": {
        "sector": "Infrastructure",
        "subsector": "Industrial Platforms and Incubation",
        "themes": ["Infrastructure buildout", "Energy transition", "Industrial platforms"],
        "projects": ["Adani Enterprises platforms", "Data centers", "Integrated infrastructure"],
    },
    "ADANIPORTS:NSE": {
        "sector": "Infrastructure",
        "subsector": "Ports and Logistics",
        "themes": ["Ports", "Logistics corridors", "Trade infrastructure"],
        "projects": ["Port terminals", "Logistics parks", "Marine infrastructure"],
    },
    "ADANIGREEN:NSE": {
        "sector": "Energy Transition",
        "subsector": "Renewable Power",
        "themes": ["Solar", "Wind", "Utility-scale clean power"],
        "projects": ["Renewable project pipeline", "Solar generation", "Wind generation"],
    },
    "ADANIPOWER:NSE": {
        "sector": "Power",
        "subsector": "Thermal and Grid-linked Generation",
        "themes": ["Power generation", "Grid capacity", "Utility operations"],
        "projects": ["Thermal fleet", "Power distribution links", "Industrial power supply"],
    },
    "IBKR:NASDAQ": {
        "sector": "Financial Infrastructure",
        "subsector": "Brokerage and Electronic Trading",
        "themes": ["Brokerage", "Trading systems", "Global market access"],
        "projects": ["Interactive Brokers platform", "Execution technology", "Global clearing"],
    },
    "0700:HKG": {
        "sector": "Internet Platforms",
        "subsector": "Gaming, Social and Digital Services",
        "themes": ["Gaming", "Social networks", "Fintech services"],
        "projects": ["WeChat ecosystem", "Tencent Games", "Cloud and fintech services"],
    },
    "9983:TYO": {
        "sector": "Retail",
        "subsector": "Global Apparel and Consumer Brands",
        "themes": ["Apparel", "Retail operations", "Global store expansion"],
        "projects": ["Uniqlo", "Fast Retailing brands", "International store network"],
    },
    "300750:SHE": {
        "sector": "Energy Storage",
        "subsector": "Battery Manufacturing",
        "themes": ["EV batteries", "Grid storage", "Materials scale"],
        "projects": ["CATL battery systems", "EV supply chain", "Energy storage products"],
    },
    "BX:NYSE": {
        "sector": "Alternative Assets",
        "subsector": "Private Equity and Credit",
        "themes": ["Private equity", "Credit", "Real assets"],
        "projects": ["Blackstone funds", "Private credit platforms", "Real estate vehicles"],
    },
    "1810:HKG": {
        "sector": "Consumer Technology",
        "subsector": "Smartphones and IoT Devices",
        "themes": ["Smartphones", "IoT hardware", "Internet services"],
        "projects": ["Xiaomi phones", "Smart home ecosystem", "Device services"],
    },
    "NTES:NASDAQ": {
        "sector": "Internet Entertainment",
        "subsector": "Gaming and Online Services",
        "themes": ["Online games", "Digital services", "Content platforms"],
        "projects": ["NetEase gaming portfolio", "Music and content", "Online education assets"],
    },
    "9988:HKG": {
        "sector": "Digital Commerce",
        "subsector": "E-commerce and Cloud Platforms",
        "themes": ["E-commerce", "Cloud", "Digital marketplaces"],
        "projects": ["Taobao and Tmall", "Alibaba Cloud", "Merchant services"],
    },
    "PDD:NASDAQ": {
        "sector": "Digital Commerce",
        "subsector": "Value Commerce Platforms",
        "themes": ["Marketplace", "Agricultural commerce", "Cross-border retail"],
        "projects": ["Pinduoduo", "Temu", "Merchant growth systems"],
    },
    "LVS:NYSE": {
        "sector": "Hospitality",
        "subsector": "Integrated Resorts and Gaming",
        "themes": ["Casinos", "Integrated resorts", "Convention hospitality"],
        "projects": ["Macau resort portfolio", "Singapore resort assets", "Gaming operations"],
    },
    "KNIN:SWX": {
        "sector": "Logistics",
        "subsector": "Freight Forwarding and Supply Chains",
        "themes": ["Freight forwarding", "Contract logistics", "Global shipping"],
        "projects": ["Kuehne + Nagel network", "Sea freight", "Air freight"],
    },
    "0001:HKG": {
        "sector": "Conglomerate",
        "subsector": "Telecom, Retail and Infrastructure Holdings",
        "themes": ["Infrastructure", "Telecom", "Retail assets"],
        "projects": ["CK Hutchison holdings", "Global infrastructure assets", "Retail portfolios"],
    },
    "1113:HKG": {
        "sector": "Real Estate",
        "subsector": "Property Development and Asset Holdings",
        "themes": ["Property", "Asset management", "Land bank"],
        "projects": ["CK Asset projects", "Property portfolio", "Mixed-use developments"],
    },
    "HCA:NYSE": {
        "sector": "Health Care",
        "subsector": "Hospital Networks",
        "themes": ["Hospitals", "Clinical services", "Health systems"],
        "projects": ["HCA hospital network", "Outpatient systems", "Clinical care operations"],
    },
    "000333:SHE": {
        "sector": "Consumer Appliances",
        "subsector": "Home Appliances and Industrial Automation",
        "themes": ["Appliances", "HVAC", "Automation"],
        "projects": ["Midea appliance portfolio", "HVAC systems", "Industrial automation"],
    },
    "HCLTECH:NSE": {
        "sector": "IT Services",
        "subsector": "Digital Engineering and Enterprise Services",
        "themes": ["IT outsourcing", "Digital engineering", "Enterprise transformation"],
        "projects": ["HCL enterprise services", "Engineering R&D", "Cloud transformation"],
    },
    "NKE:NYSE": {
        "sector": "Consumer Brands",
        "subsector": "Athletic Footwear and Apparel",
        "themes": ["Footwear", "Sportswear", "Global brand distribution"],
        "projects": ["Nike brand", "Jordan", "Direct-to-consumer channels"],
    },
    "9984:TYO": {
        "sector": "Investment Holdings",
        "subsector": "Tech Holdings and Capital Allocation",
        "themes": ["Tech holdings", "Telecom assets", "Venture allocation"],
        "projects": ["SoftBank Group", "Telecom stakes", "Investment vehicles"],
    },
    "BMW:ETR": {
        "sector": "Automotive",
        "subsector": "Premium Vehicles and Mobility",
        "themes": ["Luxury cars", "EV transition", "Mobility platforms"],
        "projects": ["BMW brand", "Mini", "Premium vehicle manufacturing"],
    },
    "UI:NYSE": {
        "sector": "Networking",
        "subsector": "Wireless and Enterprise Connectivity",
        "themes": ["Network hardware", "Wireless access", "Enterprise connectivity"],
        "projects": ["Ubiquiti product family", "UniFi ecosystem", "Network management"],
    },
    "AVGO:NASDAQ": {
        "sector": "Semiconductors",
        "subsector": "Connectivity Chips and Infrastructure Software",
        "themes": ["Connectivity chips", "Enterprise software", "Data center infrastructure"],
        "projects": ["Broadcom semis", "VMware-related software stack", "Infrastructure platforms"],
    },
    "BHARTIARTL:NSE": {
        "sector": "Telecom",
        "subsector": "Wireless Networks and Digital Connectivity",
        "themes": ["Mobile networks", "Fiber", "Digital services"],
        "projects": ["Bharti Airtel network", "Enterprise connectivity", "Consumer broadband"],
    },
    "1211:HKG": {
        "sector": "Transportation Technology",
        "subsector": "Electric Vehicles and Batteries",
        "themes": ["EV manufacturing", "Battery systems", "New energy transport"],
        "projects": ["BYD passenger vehicles", "Battery business", "Commercial EVs"],
    },
    "WIPRO:NSE": {
        "sector": "IT Services",
        "subsector": "Consulting and Enterprise Technology Services",
        "themes": ["IT consulting", "Managed services", "Enterprise modernization"],
        "projects": ["Wipro services", "Consulting practices", "Digital transformation work"],
    },
    "FMG:ASX": {
        "sector": "Resources",
        "subsector": "Iron Ore and Energy Transition Materials",
        "themes": ["Iron ore", "Bulk commodities", "Green industry"],
        "projects": ["Fortescue mining assets", "Iron ore exports", "Green energy initiatives"],
    },
    "6861:TYO": {
        "sector": "Industrial Technology",
        "subsector": "Factory Sensors and Automation",
        "themes": ["Sensors", "Factory automation", "Machine vision"],
        "projects": ["Keyence sensors", "Industrial automation tools", "Factory inspection systems"],
    },
    "SUNPHARMA:NSE": {
        "sector": "Health Care",
        "subsector": "Pharmaceuticals",
        "themes": ["Generics", "Specialty pharma", "Global therapeutics"],
        "projects": ["Sun Pharma portfolio", "Specialty medicines", "Global pharma operations"],
    },
    "PLTR:NASDAQ": {
        "sector": "Software",
        "subsector": "Data Platforms and Defense Analytics",
        "themes": ["Data platforms", "Government analytics", "Enterprise AI"],
        "projects": ["Palantir Gotham", "Palantir Foundry", "AI platform deployments"],
    },
}

REFRESH_LOCK = threading.Lock()
FX_CACHE_LOCK = threading.Lock()
FX_CACHE: dict[str, tuple[float, float]] = {}
MANUAL_REFRESH_LOCK = threading.Lock()
MANUAL_REFRESH_THREADS: dict[str, threading.Thread] = {}
STOP_EVENT = threading.Event()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_name(value: str) -> str:
    text = unicodedata.normalize("NFKD", value)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def parse_net_worth_label(label: str) -> float | None:
    compact = label.replace("$", "").replace(",", "").replace(" ", "")
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*([TBM]?)", compact, re.I)
    if not match:
        return None
    number = float(match.group(1))
    suffix = match.group(2).upper()
    scale = {"T": 1_000_000_000_000, "B": 1_000_000_000, "M": 1_000_000}.get(suffix, 1)
    return number * scale


def parse_decimal(text: str) -> float | None:
    if text is None:
        return None
    cleaned = (
        text.replace(",", "")
        .replace(" ", "")
        .replace("\u202f", "")
        .replace("\xa0", "")
        .replace("HK$", "")
        .replace("CN¥", "")
        .replace("A$", "")
        .replace("C$", "")
        .replace("$", "")
        .replace("€", "")
        .replace("¥", "")
        .replace("₹", "")
        .replace("£", "")
        .replace("CHF", "")
    )
    match = re.search(r"-?[0-9]+(?:\.[0-9]+)?", cleaned)
    return float(match.group(0)) if match else None


def parse_compact_money(text: str) -> float | None:
    if not text:
        return None
    match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*([TBMK])", text.replace(",", ""), re.I)
    if not match:
        return None
    number = float(match.group(1))
    suffix = match.group(2).upper()
    scale = {
        "T": 1_000_000_000_000,
        "B": 1_000_000_000,
        "M": 1_000_000,
        "K": 1_000,
    }[suffix]
    return number * scale


def guess_currency(price_text: str, quote: str, html: str) -> str:
    line_match = re.search(r"&middot;\s*([A-Z]{3})\s*&middot;", html)
    if line_match:
        return line_match.group(1)
    if price_text.startswith("HK$"):
        return "HKD"
    if price_text.startswith("CN¥"):
        return "CNY"
    if price_text.startswith("A$"):
        return "AUD"
    if price_text.startswith("€"):
        return "EUR"
    if price_text.startswith("£"):
        return "GBP"
    if price_text.startswith("₹"):
        return "INR"
    if price_text.startswith("CHF"):
        return "CHF"
    if price_text.startswith("¥"):
        exchange = quote.split(":")[-1]
        return "CNY" if exchange in {"SHA", "SHE"} else "JPY"
    exchange = quote.split(":")[-1]
    return EXCHANGE_CURRENCY.get(exchange, "USD")


def fetch_text(url: str, timeout: int = 30) -> str:
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=timeout) as response:
                return response.read().decode("utf-8", "ignore")
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"fetch failed for {url}: {last_error}")


def ensure_database() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS people (
                rank INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                canonical_name TEXT NOT NULL,
                net_worth_label TEXT NOT NULL,
                net_worth_usd REAL,
                category TEXT,
                country TEXT,
                source_url TEXT,
                coverage_status TEXT NOT NULL,
                mapped_holdings INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_rank INTEGER NOT NULL,
                person_name TEXT NOT NULL,
                company TEXT NOT NULL,
                quote TEXT NOT NULL,
                ticker TEXT NOT NULL,
                exchange_code TEXT NOT NULL,
                weight_pct REAL NOT NULL,
                confidence TEXT,
                notes TEXT,
                shares_estimated REAL,
                baseline_price_usd REAL,
                price_local REAL,
                price_usd REAL,
                currency TEXT,
                value_usd REAL,
                market_cap_local REAL,
                market_cap_usd REAL,
                price_timestamp TEXT,
                quote_url TEXT,
                status TEXT NOT NULL,
                error TEXT,
                last_refreshed_at TEXT NOT NULL,
                UNIQUE(person_rank, quote)
            );

            CREATE TABLE IF NOT EXISTS refresh_state (
                kind TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                last_started_at TEXT,
                last_completed_at TEXT,
                message TEXT,
                rows_processed INTEGER
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def db_connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def set_refresh_state(kind: str, status: str, message: str = "", rows_processed: int | None = None) -> None:
    now = utc_now_iso()
    connection = db_connect()
    try:
        if status == "running":
            connection.execute(
                """
                INSERT INTO refresh_state(kind, status, last_started_at, last_completed_at, message, rows_processed)
                VALUES(?, ?, ?, COALESCE((SELECT last_completed_at FROM refresh_state WHERE kind = ?), NULL), ?, NULL)
                ON CONFLICT(kind) DO UPDATE SET
                    status = excluded.status,
                    last_started_at = excluded.last_started_at,
                    message = excluded.message,
                    rows_processed = NULL
                """,
                (kind, status, now, kind, message),
            )
        else:
            connection.execute(
                """
                INSERT INTO refresh_state(kind, status, last_started_at, last_completed_at, message, rows_processed)
                VALUES(?, ?, COALESCE((SELECT last_started_at FROM refresh_state WHERE kind = ?), ?), ?, ?, ?)
                ON CONFLICT(kind) DO UPDATE SET
                    status = excluded.status,
                    last_completed_at = excluded.last_completed_at,
                    message = excluded.message,
                    rows_processed = excluded.rows_processed
                """,
                (kind, status, kind, now, now, message, rows_processed),
            )
        connection.commit()
    finally:
        connection.close()


def get_refresh_state(kind: str) -> dict[str, Any]:
    connection = db_connect()
    try:
        row = connection.execute("SELECT * FROM refresh_state WHERE kind = ?", (kind,)).fetchone()
        return dict(row) if row else {}
    finally:
        connection.close()


def load_mapping_data() -> dict[str, Any]:
    with MAP_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def unique_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if not item or item in seen:
            continue
        seen.add(item)
        ordered.append(item)
    return ordered


def quote_profile(quote: str, company: str) -> dict[str, Any]:
    metadata = QUOTE_METADATA.get(quote, {})
    sector = metadata.get("sector", company)
    subsector = metadata.get("subsector", sector)
    themes = unique_keep_order(metadata.get("themes", []))
    projects = unique_keep_order(metadata.get("projects", []))
    return {
        "sector": sector,
        "subsector": subsector,
        "themes": themes,
        "projects": projects,
    }


def build_mapping_index(mapping_data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for person in mapping_data.get("people", []):
        for name in [person["name"], *person.get("aliases", [])]:
            index[normalize_name(name)] = person
    return index


def person_focus_profile(mapping: dict[str, Any] | None) -> dict[str, Any]:
    if not mapping:
        return {
            "focus_summary": "",
            "focus_chips": [],
            "projects": [],
            "project_count": 0,
        }
    subsectors: list[str] = []
    themes: list[str] = []
    projects: list[str] = []
    for holding in mapping.get("holdings", []):
        profile = quote_profile(holding["quote"], holding["company"])
        subsectors.append(profile["subsector"])
        themes.extend(profile["themes"])
        projects.extend(profile["projects"])
    subsectors = unique_keep_order(subsectors)
    themes = unique_keep_order(themes)
    projects = unique_keep_order(projects)
    focus_summary = " / ".join(subsectors[:2]) if subsectors else ""
    focus_chips = unique_keep_order(subsectors[:2] + themes[:4])
    return {
        "focus_summary": focus_summary,
        "focus_chips": focus_chips,
        "projects": projects[:8],
        "project_count": len(projects),
    }


def enrich_holding_record(record: dict[str, Any]) -> dict[str, Any]:
    profile = quote_profile(record["quote"], record["company"])
    record["sector"] = profile["sector"]
    record["subsector"] = profile["subsector"]
    record["themes"] = profile["themes"]
    record["projects"] = profile["projects"]
    return record


def parse_beinsure_rankings(html: str) -> list[dict[str, Any]]:
    rows = re.findall(r"<tr[^>]*>\s*(.*?)\s*</tr>", html, re.S)
    rankings: list[dict[str, Any]] = []
    for row_html in rows:
        columns = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S)
        values = [unescape(re.sub(r"<.*?>", "", col)).strip() for col in columns]
        if len(values) >= 4 and values[0].isdigit():
            rankings.append(
                {
                    "rank": int(values[0]),
                    "name": values[1],
                    "net_worth_label": values[2].replace(" ", ""),
                    "net_worth_usd": parse_net_worth_label(values[2]),
                    "category": values[3],
                    "country": "",
                    "source_url": "https://beinsure.com/billionaires-index/",
                }
            )
        if len(rankings) >= 100:
            break
    if len(rankings) < 50:
        raise RuntimeError("beinsure parser returned too few rows")
    return rankings[:100]


def parse_realty_rankings(html: str) -> list[dict[str, Any]]:
    rows = re.findall(r"<tr>\s*(.*?)\s*</tr>", html, re.S)
    rankings: list[dict[str, Any]] = []
    for row_html in rows:
        columns = re.findall(r"<td[^>]*>(.*?)</td>", row_html, re.S)
        values = [unescape(re.sub(r"<.*?>", "", col)).strip() for col in columns]
        if len(values) >= 4 and values[0].isdigit():
            rankings.append(
                {
                    "rank": int(values[0]),
                    "name": values[1],
                    "net_worth_label": values[2].replace(" ", ""),
                    "net_worth_usd": parse_net_worth_label(values[2]),
                    "category": values[3],
                    "country": values[4] if len(values) > 4 else "",
                    "source_url": "https://realtyhunting.com/top-100-richest-person-in-the-world-list/",
                }
            )
        if len(rankings) >= 100:
            break
    if len(rankings) < 50:
        raise RuntimeError("fallback parser returned too few rows")
    return rankings[:100]


def fetch_rankings() -> list[dict[str, Any]]:
    try:
        return parse_beinsure_rankings(fetch_text("https://beinsure.com/billionaires-index/", timeout=45))
    except Exception:
        return parse_realty_rankings(
            fetch_text("https://realtyhunting.com/top-100-richest-person-in-the-world-list/", timeout=45)
        )


def parse_google_stats(html: str) -> dict[str, str]:
    stats: dict[str, str] = {}
    pattern = re.compile(
        r'<div class="gyFHrc"><span data-is-tooltip-wrapper="true"><div class="mfs7Fc"[^>]*>(.*?)</div>.*?<div class="P6K39c">(.*?)</div>',
        re.S,
    )
    for raw_label, raw_value in pattern.findall(html):
        label = unescape(re.sub(r"<.*?>", "", raw_label)).strip()
        value = unescape(re.sub(r"<.*?>", "", raw_value)).strip()
        if label:
            stats[label] = value
    return stats


def fetch_fx_to_usd(currency: str) -> float:
    if currency == "USD":
        return 1.0
    now = time.time()
    with FX_CACHE_LOCK:
        cached = FX_CACHE.get(currency)
        if cached and cached[1] > now:
            return cached[0]
    html = fetch_text(f"https://www.google.com/finance/quote/{currency}-USD")
    price_match = re.search(r'data-last-price="([^"]+)"', html)
    if price_match:
        rate = parse_decimal(price_match.group(1))
    else:
        visible = re.search(r'<div class="YMlKec(?: fxKbKc)?">([^<]+)</div>', html)
        rate = parse_decimal(visible.group(1)) if visible else None
    if not rate:
        raise RuntimeError(f"unable to parse FX rate for {currency}")
    with FX_CACHE_LOCK:
        FX_CACHE[currency] = (rate, now + FX_CACHE_TTL_SECONDS)
    return rate


def fetch_quote_snapshot(quote: str) -> dict[str, Any]:
    url = f"https://www.google.com/finance/quote/{quote}"
    html = fetch_text(url)
    stats = parse_google_stats(html)
    price_match = re.search(r'data-last-price="([^"]+)"', html)
    price_text = price_match.group(1) if price_match else ""
    if not price_text:
        visible_prices = re.findall(r'<div class="YMlKec(?: fxKbKc)?">([^<]+)</div>', html)
        marked_prices = [
            item
            for item in visible_prices
            if any(marker in item for marker in ("$", "€", "¥", "₹", "£", "CHF", "HK$", "CN¥", "A$"))
        ]
        if marked_prices:
            price_text = marked_prices[0]
        elif visible_prices:
            price_text = visible_prices[0]
    if not price_text:
        raise RuntimeError(f"unable to parse live price for {quote}")
    currency = guess_currency(price_text, quote, html)
    price_local = parse_decimal(price_text)
    fx_to_usd = fetch_fx_to_usd(currency)
    market_cap_local = parse_compact_money(stats.get("Market cap", ""))
    price_timestamp_match = re.search(r'data-last-normal-market-timestamp="([^"]+)"', html)
    quote_timestamp = price_timestamp_match.group(1) if price_timestamp_match else ""
    return {
        "quote": quote,
        "quote_url": url,
        "currency": currency,
        "price_local": price_local,
        "price_usd": price_local * fx_to_usd if price_local is not None else None,
        "market_cap_local": market_cap_local,
        "market_cap_usd": market_cap_local * fx_to_usd if market_cap_local is not None else None,
        "price_timestamp": quote_timestamp,
    }


def fetch_quotes_bulk(quotes: list[str]) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_map = {executor.submit(fetch_quote_snapshot, quote): quote for quote in quotes}
        for future in as_completed(future_map):
            quote = future_map[future]
            try:
                results[quote] = {"status": "ok", **future.result()}
            except Exception as exc:
                results[quote] = {"status": "error", "quote": quote, "error": str(exc)}
    return results


def refresh_rankings() -> None:
    with REFRESH_LOCK:
        set_refresh_state("rankings", "running", "Refreshing billionaire ranking source")
        mapping_data = load_mapping_data()
        mapping_index = build_mapping_index(mapping_data)
        rankings = fetch_rankings()
        connection = db_connect()
        try:
            connection.execute("DELETE FROM people")
            for item in rankings:
                mapping = mapping_index.get(normalize_name(item["name"]))
                country = item["country"] or (mapping.get("country", "") if mapping else "")
                mapped_holdings = len(mapping.get("holdings", [])) if mapping else 0
                coverage_status = "mapped" if mapped_holdings else "unmapped"
                connection.execute(
                    """
                    INSERT INTO people(
                        rank, name, canonical_name, net_worth_label, net_worth_usd, category, country,
                        source_url, coverage_status, mapped_holdings, created_at
                    )
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["rank"],
                        item["name"],
                        normalize_name(item["name"]),
                        item["net_worth_label"],
                        item["net_worth_usd"],
                        item["category"],
                        country,
                        item["source_url"],
                        coverage_status,
                        mapped_holdings,
                        utc_now_iso(),
                    ),
                )
            connection.commit()
        finally:
            connection.close()
        set_refresh_state("rankings", "ok", "Ranking data updated", len(rankings))


def refresh_holdings(reseed_positions: bool = False) -> None:
    with REFRESH_LOCK:
        set_refresh_state(
            "holdings",
            "running",
            "Reseeding public-equity positions" if reseed_positions else "Refreshing live prices",
        )
        mapping_data = load_mapping_data()
        mapping_index = build_mapping_index(mapping_data)
        connection = db_connect()
        try:
            people = connection.execute("SELECT * FROM people ORDER BY rank").fetchall()
            existing_rows = {
                (row["person_rank"], row["quote"]): dict(row)
                for row in connection.execute("SELECT * FROM holdings").fetchall()
            }
        finally:
            connection.close()

        mapped_people: list[tuple[sqlite3.Row, dict[str, Any]]] = []
        quotes: list[str] = []
        for person in people:
            mapping = mapping_index.get(person["canonical_name"])
            if not mapping:
                continue
            mapped_people.append((person, mapping))
            for holding in mapping.get("holdings", []):
                if holding["quote"] not in quotes:
                    quotes.append(holding["quote"])

        quote_results = fetch_quotes_bulk(quotes)
        now = utc_now_iso()
        connection = db_connect()
        try:
            connection.execute("DELETE FROM holdings")
            for person, mapping in mapped_people:
                for holding_cfg in mapping.get("holdings", []):
                    quote = holding_cfg["quote"]
                    ticker, exchange_code = quote.split(":")
                    previous = existing_rows.get((person["rank"], quote))
                    quote_result = quote_results.get(quote, {"status": "error", "error": "missing quote result"})
                    if quote_result["status"] == "ok":
                        if reseed_positions or not previous or previous.get("shares_estimated") is None:
                            allocation_value = (person["net_worth_usd"] or 0) * (holding_cfg["weight_pct"] / 100.0)
                            shares_estimated = (
                                allocation_value / quote_result["price_usd"]
                                if quote_result.get("price_usd")
                                else None
                            )
                            baseline_price_usd = quote_result.get("price_usd")
                        else:
                            shares_estimated = previous.get("shares_estimated")
                            baseline_price_usd = previous.get("baseline_price_usd")
                        value_usd = (
                            shares_estimated * quote_result["price_usd"]
                            if shares_estimated is not None and quote_result.get("price_usd") is not None
                            else None
                        )
                        connection.execute(
                            """
                            INSERT INTO holdings(
                                person_rank, person_name, company, quote, ticker, exchange_code, weight_pct,
                                confidence, notes, shares_estimated, baseline_price_usd, price_local, price_usd,
                                currency, value_usd, market_cap_local, market_cap_usd, price_timestamp, quote_url,
                                status, error, last_refreshed_at
                            )
                            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                person["rank"],
                                person["name"],
                                holding_cfg["company"],
                                quote,
                                ticker,
                                exchange_code,
                                holding_cfg["weight_pct"],
                                holding_cfg.get("confidence", "medium"),
                                holding_cfg.get("notes", ""),
                                shares_estimated,
                                baseline_price_usd,
                                quote_result.get("price_local"),
                                quote_result.get("price_usd"),
                                quote_result.get("currency"),
                                value_usd,
                                quote_result.get("market_cap_local"),
                                quote_result.get("market_cap_usd"),
                                quote_result.get("price_timestamp"),
                                quote_result.get("quote_url"),
                                "ok",
                                "",
                                now,
                            ),
                        )
                    else:
                        connection.execute(
                            """
                            INSERT INTO holdings(
                                person_rank, person_name, company, quote, ticker, exchange_code, weight_pct,
                                confidence, notes, shares_estimated, baseline_price_usd, price_local, price_usd,
                                currency, value_usd, market_cap_local, market_cap_usd, price_timestamp, quote_url,
                                status, error, last_refreshed_at
                            )
                            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                person["rank"],
                                person["name"],
                                holding_cfg["company"],
                                quote,
                                ticker,
                                exchange_code,
                                holding_cfg["weight_pct"],
                                holding_cfg.get("confidence", "medium"),
                                holding_cfg.get("notes", ""),
                                previous.get("shares_estimated") if previous else None,
                                previous.get("baseline_price_usd") if previous else None,
                                previous.get("price_local") if previous else None,
                                previous.get("price_usd") if previous else None,
                                previous.get("currency") if previous else "",
                                previous.get("value_usd") if previous else None,
                                previous.get("market_cap_local") if previous else None,
                                previous.get("market_cap_usd") if previous else None,
                                previous.get("price_timestamp") if previous else "",
                                previous.get("quote_url") if previous else f"https://www.google.com/finance/quote/{quote}",
                                "error",
                                quote_result.get("error", "quote refresh failed"),
                                now,
                            ),
                        )
            connection.commit()
            rows_processed = connection.execute("SELECT COUNT(*) FROM holdings").fetchone()[0]
        finally:
            connection.close()
        set_refresh_state("holdings", "ok", "Holdings refreshed", rows_processed)


def run_full_refresh() -> None:
    refresh_rankings()
    refresh_holdings(reseed_positions=True)


def dashboard_payload() -> dict[str, Any]:
    mapping_data = load_mapping_data()
    mapping_index = build_mapping_index(mapping_data)
    connection = db_connect()
    try:
        summary_row = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM people) AS people_count,
                (SELECT COUNT(*) FROM people WHERE coverage_status = 'mapped') AS mapped_people_count,
                (SELECT COUNT(*) FROM holdings) AS holdings_count,
                COALESCE((SELECT SUM(value_usd) FROM holdings WHERE status = 'ok'), 0) AS tracked_value_usd
            """
        ).fetchone()
        people = [
            dict(row)
            for row in connection.execute(
                """
                SELECT
                    p.rank,
                    p.name,
                    p.canonical_name,
                    p.net_worth_label,
                    p.net_worth_usd,
                    p.category,
                    p.country,
                    p.coverage_status,
                    p.mapped_holdings,
                    COALESCE(SUM(h.value_usd), 0) AS tracked_value_usd,
                    COUNT(h.id) AS live_holding_rows,
                    MAX(h.last_refreshed_at) AS last_holding_update
                FROM people p
                LEFT JOIN holdings h ON p.rank = h.person_rank
                GROUP BY p.rank, p.name, p.canonical_name, p.net_worth_label, p.net_worth_usd, p.category,
                    p.country, p.coverage_status, p.mapped_holdings
                ORDER BY p.rank
                """
            ).fetchall()
        ]
        top_holdings = [
            enrich_holding_record(dict(row))
            for row in connection.execute(
                """
                SELECT person_rank, person_name, company, quote, value_usd, currency, price_local, status
                FROM holdings
                WHERE status = 'ok'
                ORDER BY value_usd DESC
                LIMIT 12
                """
            ).fetchall()
        ]
    finally:
        connection.close()
    for person in people:
        mapping = mapping_index.get(person["canonical_name"])
        person.update(person_focus_profile(mapping))
    return {
        "summary": dict(summary_row),
        "refresh": {
            "rankings": get_refresh_state("rankings"),
            "holdings": get_refresh_state("holdings"),
        },
        "people": people,
        "top_holdings": top_holdings,
        "meta": {
            "host": HOST,
            "port": PORT,
            "rankings_interval_seconds": RANKING_INTERVAL_SECONDS,
            "holdings_interval_seconds": HOLDINGS_INTERVAL_SECONDS,
            "ranking_source": "beinsure.com (fallback: realtyhunting.com)",
            "methodology": (
                "The app tracks current top-100 billionaires and estimates public-equity exposure "
                "from a curated mapping of listed companies. Share counts are seeded from each "
                "person's latest net-worth snapshot and then revalued using live market prices."
            ),
        },
    }


def person_payload(rank: int) -> dict[str, Any]:
    mapping_data = load_mapping_data()
    mapping_index = build_mapping_index(mapping_data)
    connection = db_connect()
    try:
        person = connection.execute("SELECT * FROM people WHERE rank = ?", (rank,)).fetchone()
        holdings = [
            enrich_holding_record(dict(row))
            for row in connection.execute(
                "SELECT * FROM holdings WHERE person_rank = ? ORDER BY value_usd DESC",
                (rank,),
            ).fetchall()
        ]
    finally:
        connection.close()
    if not person:
        raise KeyError(rank)
    person_record = dict(person)
    person_record.update(person_focus_profile(mapping_index.get(person_record["canonical_name"])))
    return {"person": person_record, "holdings": holdings}


def should_refresh(kind: str, max_age_seconds: int) -> bool:
    state = get_refresh_state(kind)
    completed = state.get("last_completed_at")
    if not completed:
        return True
    try:
        completed_dt = datetime.fromisoformat(completed)
    except ValueError:
        return True
    age = (datetime.now(timezone.utc) - completed_dt).total_seconds()
    return age >= max_age_seconds


def scheduler_loop() -> None:
    while not STOP_EVENT.is_set():
        try:
            if should_refresh("rankings", RANKING_INTERVAL_SECONDS):
                refresh_rankings()
                refresh_holdings(reseed_positions=True)
            elif should_refresh("holdings", HOLDINGS_INTERVAL_SECONDS):
                refresh_holdings(reseed_positions=False)
        except Exception as exc:
            set_refresh_state("holdings", "error", str(exc))
        STOP_EVENT.wait(20)


def launch_manual_refresh(kind: str) -> None:
    def runner() -> None:
        try:
            if kind == "rankings":
                refresh_rankings()
                refresh_holdings(reseed_positions=True)
            elif kind == "holdings":
                refresh_holdings(reseed_positions=False)
            else:
                run_full_refresh()
        except Exception as exc:
            target = kind if kind in {"rankings", "holdings"} else "holdings"
            set_refresh_state(target, "error", str(exc))
        finally:
            with MANUAL_REFRESH_LOCK:
                MANUAL_REFRESH_THREADS.pop(kind, None)

    with MANUAL_REFRESH_LOCK:
        existing = MANUAL_REFRESH_THREADS.get(kind)
        if existing and existing.is_alive():
            return
        thread = threading.Thread(target=runner, daemon=True, name=f"manual-refresh-{kind}")
        MANUAL_REFRESH_THREADS[kind] = thread
        thread.start()


class AppHandler(BaseHTTPRequestHandler):
    server_version = "GlobalBillionaireTracker/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                self.serve_file(STATIC_DIR / "index.html")
                return
            if parsed.path.startswith("/static/"):
                self.serve_file(STATIC_DIR / parsed.path.removeprefix("/static/"))
                return
            if parsed.path == "/api/dashboard":
                self.write_json(dashboard_payload())
                return
            if parsed.path == "/api/person":
                rank = int(parse_qs(parsed.query).get("rank", ["0"])[0])
                self.write_json(person_payload(rank))
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
        except KeyError:
            self.send_error(HTTPStatus.NOT_FOUND, "Unknown person")
        except Exception as exc:
            self.write_json({"error": str(exc), "traceback": traceback.format_exc()}, status=500)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/refresh":
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        kind = parse_qs(parsed.query).get("kind", ["all"])[0]
        if kind not in {"all", "rankings", "holdings"}:
            self.write_json({"error": "kind must be all, rankings, or holdings"}, status=400)
            return
        launch_manual_refresh(kind)
        self.write_json({"status": "queued", "kind": kind})

    def serve_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        payload = path.read_bytes()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def write_json(self, payload: dict[str, Any], status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args: Any) -> None:
        print("%s - - [%s] %s" % (self.address_string(), self.log_date_time_string(), fmt % args))


def write_pid() -> None:
    PID_PATH.parent.mkdir(parents=True, exist_ok=True)
    PID_PATH.write_text(str(os.getpid()), encoding="utf-8")


def remove_pid() -> None:
    if PID_PATH.exists():
        PID_PATH.unlink(missing_ok=True)


def bootstrap() -> None:
    ensure_database()
    if should_refresh("rankings", 1) or should_refresh("holdings", 1):
        run_full_refresh()


def main() -> None:
    write_pid()
    try:
        bootstrap()
        scheduler = threading.Thread(target=scheduler_loop, daemon=True, name="scheduler")
        scheduler.start()
        server = ThreadingHTTPServer((HOST, PORT), AppHandler)
        print(f"Listening on http://{HOST}:{PORT}")
        try:
            server.serve_forever()
        finally:
            STOP_EVENT.set()
            server.server_close()
    finally:
        remove_pid()


if __name__ == "__main__":
    main()
