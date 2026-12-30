#!/usr/bin/env python3
"""
Headless Gmail IMAP + Excel report sync script for GitHub Actions.
Reads GMAIL_USER and GMAIL_APP_PASSWORD from environment variables (GitHub Secrets),
scans recent project emails and Excel attachments (PTC-BCT SLDT & P.QS Payment),
and updates data/dashboard-data.json in real time.

Uses Python standard library only (imaplib, email, zipfile, xml.etree.ElementTree).
"""
import email
import email.header
import email.message
import email.utils
import imaplib
import io
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "dashboard-data.json"
VN_TZ = timezone(timedelta(hours=7))

PROJECT_RULES = [
    ("sonasea", "Sonasea Nha Trang", ["sonasea", "sns", "da26036", "da26.036", "da26041", "da26.041", "ceont", "ceo nha trang"]),
    ("sailing", "Sailing Hạ Long", ["sailing hl", "sailing ha long", "sailing hạ long", "da25328", "da25.328", "qnsv", "bimgroup", "bim group"]),
    ("tienbo", "Tiến Bộ Plaza (BP15)", ["tiến bộ", "tien bo", "bp15", "da24136", "da24.136", "da26136"]),
    ("hotram", "Hồ Tràm (Hyatt)", ["hồ tràm", "ho tram", "hyatt ho tram", "hyatt hồ tràm", "da26059", "da26.059", "da25261", "da25.261", "da25068", "da25.068", "da24063", "da24.063"]),
    ("odc", "ODC Quận 1", ["odc", "oriental diamond", "đồng khởi", "da25447", "da25.447"]),
    ("westin", "Westin (269 Kim Mã)", ["westin", "wi hn", "269 kim", "26.074", "26074", "qhtk1", "qhtk 1"]),
    ("sofitel", "Sofitel HP (BP21)", ["sofitel", "bp21", "diamond crown", "turner"]),
]

RELEVANT_GENERAL_KWS = [
    "ptc-bct", "ptc-báo cáo", "ptc:", "pct :", "p.qs", "thanh toán",
    "sản lượng", "san luong", "kscp", "qa/qc", "kpi", "alliance", "báo cáo tuần"
]

IGNORE_SUBJECT_KWS = [
    "summary of failures for google apps",
    "share request for",
    "security alert",
    "cảnh báo bảo mật",
    "unsubscribe",
    "newsletter",
    "google cloud",
    "github",
]


def decode_mime_words(value: str) -> str:
    if not value:
        return ""
    parts = email.header.decode_header(value)
    out = []
    for chunk, enc in parts:
        if isinstance(chunk, bytes):
            try:
                out.append(chunk.decode(enc or "utf-8", errors="replace"))
            except LookupError:
                out.append(chunk.decode("utf-8", errors="replace"))
        else:
            out.append(str(chunk))
    return "".join(out).strip()


def clean_sender(raw_from: str) -> str:
    decoded = decode_mime_words(raw_from)
    name, addr = email.utils.parseaddr(decoded)
    name = name.strip().strip('"').strip("'")
    return name if name else addr


def strip_html(html_text: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", html_text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;|&#160;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_snippet(msg: email.message.Message) -> str:
    plain = ""
    html_part = ""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp = str(part.get("Content-Disposition", "")).lower()
            if "attachment" in disp:
                continue
            payload = part.get_payload(decode=True)
            if not payload:
                continue
            charset = part.get_content_charset() or "utf-8"
            try:
                decoded = payload.decode(charset, errors="replace")
            except LookupError:
                decoded = payload.decode("utf-8", errors="replace")
            if ctype == "text/plain" and not plain:
                plain = decoded
            elif ctype == "text/html" and not html_part:
                html_part = decoded
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            decoded = payload.decode(charset, errors="replace")
            if msg.get_content_type() == "text/html":
                html_part = decoded
            else:
                plain = decoded

    raw = plain if plain.strip() else strip_html(html_part)
    # Stop before quoted reply history
    cut_markers = ["\nFrom:", "\n-----Original Message-----", "From: ", "Thanks and Best", "Trân trọng"]
    for marker in cut_markers:
        idx = raw.find(marker)
        if idx > 25:
            raw = raw[:idx]
    cleaned = re.sub(r"\s+", " ", raw).strip()
    return cleaned[:220] + ("…" if len(cleaned) > 220 else "")


def classify_email(subject: str, sender: str, snippet: str) -> tuple[str, str, str, str]:
    blob = f"{subject} {sender} {snippet}".lower()
    proj_id, proj_name = "general", "Toàn khu vực / Chung"
    for pid, pname, kws in PROJECT_RULES:
        if any(kw in blob for kw in kws):
            proj_id, proj_name = pid, pname
            break

    if any(k in blob for k in ["sản lượng", "san luong", "sldt", "báo cáo tuần"]):
        tag = "BCT Sản lượng"
    elif any(k in blob for k in ["p.qs", "thanh toán", "claim", "quyết toán", "tạm ứng"]):
        tag = "Thanh toán / P.QS"
    elif any(k in blob for k in ["kscp", "po26", "đơn hàng"]):
        tag = "Đặt hàng / KSCP"
    elif any(k in blob for k in ["vlht", "mẫu", "shopdrawing", "material", "vinyl", "qa/qc"]):
        tag = "Mẫu / QA-QC"
    elif any(k in blob for k in ["ctht", "biên bản", "meeting minute", "giao ban", "ban qlda", "turner"]):
        tag = "CĐT / BQLDA"
    elif any(k in blob for k in ["lương", "tăng ca", "ot", "tuyển"]):
        tag = "Nhân sự / Lương"
    else:
        tag = "Thông tin dự án"

    priority = "high" if any(k in blob for k in [
        "ctht", "phạt", "quá hạn", "khẩn", "gấp", "báo cáo tuần",
        "sản lượng", "p.qs", "tình trạng thanh toán", "westin_mur", "meeting minute", "biên bản họp"
    ]) else "normal"
    return proj_id, proj_name, tag, priority


def load_xlsx_sheet(xlsx_bytes: bytes, sheet_matcher) -> tuple[str | None, list[tuple[int, dict[str, str]]]]:
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes)) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("s:si", ns):
                shared.append("".join(
                    t.text or "" for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                ))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}

        chosen_name = None
        chosen_target = None
        for sh in wb.findall(".//s:sheet", ns):
            name = sh.attrib.get("name", "")
            if sheet_matcher(name):
                rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
                target = "xl/" + rmap[rid].lstrip("/")
                if target.startswith("xl/xl/"):
                    target = target[3:]
                chosen_name = name
                chosen_target = target
                break

        if not chosen_target or chosen_target not in z.namelist():
            return None, []

        root = ET.fromstring(z.read(chosen_target))

    rows = []
    for row in root.findall(".//s:sheetData/s:row", ns):
        vals = {}
        for c in row.findall("s:c", ns):
            col = "".join(ch for ch in c.attrib.get("r", "") if ch.isalpha())
            t = c.attrib.get("t")
            v = c.find("s:v", ns)
            if v is None:
                is_el = c.find("s:is", ns)
                txt = "".join(
                    x.text or "" for x in is_el.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                ) if is_el is not None else ""
            else:
                txt = shared[int(v.text)] if t == "s" and v.text is not None else (v.text or "")
            if txt != "":
                vals[col] = txt
        if vals:
            rows.append((int(row.attrib.get("r", 0)), vals))
    return chosen_name, rows


def to_float(val: str | None) -> float | None:
    if val is None:
        return None
    try:
        return float(val)
    except ValueError:
        return None


def parse_sldt_workbook(xlsx_bytes: bytes, filename: str) -> dict | None:
    """Parse PTC-BCT SLDT monthly sheet for Mr. Tuan Anh subtotal & project metrics."""
    def match_month_sheet(name: str) -> bool:
        up = name.upper()
        return ("THÁNG" in up or "THANG" in up) and ("2026" in up or "2027" in up)

    sheet_name, rows = load_xlsx_sheet(xlsx_bytes, match_month_sheet)
    if not rows:
        return None

    out = {"sheet": sheet_name, "filename": filename, "subtotal": {}, "projects": {}}
    # Detect week label from filename (e.g. _T4.xlsx) or header row 3
    week_match = re.search(r"_T(\d+)", filename, re.I)
    target_week = week_match.group(1) if week_match else None
    if target_week:
        out["week_label"] = f"BCT Tuần {target_week}"
    for rnum, vals in rows[:6]:
        for v in vals.values():
            m = re.search(r"TUẦN\s*(\d+).*?\(([\d.]+)\s*[-–]\s*([\d.]+)\)", str(v), re.I | re.S)
            if m:
                if target_week and m.group(1) != target_week:
                    continue
                out["week_label"] = f"BCT Tuần {m.group(1)}"
                out["period_label"] = f"đến {m.group(3).replace('.', '/')}"

    for rnum, vals in rows:
        label = str(vals.get("C", "")).upper()
        code = str(vals.get("B", "")).upper().replace(".", "")
        if "KHU VỰC" in label and ("TUẤN ANH" in label or "TUAN ANH" in label):
            y, z, aa, ab = to_float(vals.get("Y")), to_float(vals.get("Z")), to_float(vals.get("AA")), to_float(vals.get("AB"))
            if y and z and aa is not None and ab is not None:
                out["subtotal"] = {
                    "slth_plan_b": round(y / 1e9, 2),
                    "slth_actual_b": round(aa / 1e9, 2),
                    "slth_pct": round((aa / y) * 100, 1) if y > 0 else 0.0,
                    "slnt_plan_b": round(z / 1e9, 2),
                    "slnt_actual_b": round(ab / 1e9, 2),
                    "slnt_pct": round((ab / z) * 100, 1) if z > 0 else 0.0,
                }
        elif code in ("DA26036", "DA26041", "DA25328", "DA25447", "DA24136_DAI TRA", "DA24063", "DA25068", "DA25261", "DA26059"):
            y, z, aa, ab = to_float(vals.get("Y")), to_float(vals.get("Z")), to_float(vals.get("AA")), to_float(vals.get("AB"))
            out["projects"][code] = {
                "slth_plan_b": round((y or 0) / 1e9, 2),
                "slth_actual_b": round((aa or 0) / 1e9, 2),
                "slth_pct": round((aa / y) * 100, 1) if y and aa is not None else 0.0,
                "slnt_plan_b": round((z or 0) / 1e9, 2),
                "slnt_actual_b": round((ab or 0) / 1e9, 2),
                "slnt_pct": round((ab / z) * 100, 1) if z and ab is not None else 0.0,
            }
    return out if out["subtotal"] or out["projects"] else None


def parse_pqs_workbook(xlsx_bytes: bytes, filename: str) -> dict | None:
    """Parse P.QS THANH TOAN CLAIM sheet for payment status across projects."""
    sheet_name, rows = load_xlsx_sheet(xlsx_bytes, lambda n: "THANH TOAN CLAIM" in n.upper())
    if not rows:
        return None

    out = {"filename": filename, "as_of": "", "projects": {}}
    for rnum, vals in rows[:6]:
        if "Z" in vals and re.search(r"\d{1,2}/\d{1,2}/\d{4}", str(vals["Z"])):
            out["as_of"] = str(vals["Z"]).strip()

    target_rows = {
        "SONASEA NHA TRANG": "sonasea",
        "SAILING HẠ LONG": "sailing",
        "TIẾN BỘ PLAZA": "tienbo",
        "HYATT REGENCY HO TRAM": "hotram",
        "SOFITEL DIAMOND CROWN HẢI PHÒNG": "sofitel",
    }
    for rnum, vals in rows[6:]:
        cname = str(vals.get("C", "")).strip().upper()
        for key, pid in target_rows.items():
            if cname == key and pid not in out["projects"]:
                f_val = to_float(vals.get("F"))
                i_val = to_float(vals.get("I"))
                j_val = to_float(vals.get("J"))
                w_val = to_float(vals.get("W"))
                x_val = to_float(vals.get("X"))
                if f_val is not None:
                    out["projects"][pid] = {
                        "contract_vat_b": round(f_val / 1e9, 2),
                        "paid_b": round((i_val or 0) / 1e9, 2),
                        "paid_pct": round((j_val or 0) * 100, 1),
                        "approved_unpaid_b": round((w_val or 0) / 1e9, 2),
                        "claiming_b": round((x_val or 0) / 1e9, 2),
                    }
    return out if out["projects"] else None


def fetch_gmail(user: str, app_password: str, max_messages: int = 45) -> dict:
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    imap.login(user, app_password)
    imap.select("INBOX", readonly=True)

    status, msg_nums = imap.search(None, "ALL")
    if status != "OK" or not msg_nums or not msg_nums[0]:
        imap.logout()
        return {"emails": [], "sldt": None, "pqs": None}

    ids = msg_nums[0].split()[-max_messages:]
    ids.reverse()  # newest first

    recent_emails = []
    latest_sldt = None
    latest_pqs = None

    for mid in ids:
        st, raw_data = imap.fetch(mid, "(RFC822)")
        if st != "OK" or not raw_data or not isinstance(raw_data[0], tuple):
            continue
        msg = email.message_from_bytes(raw_data[0][1])
        subject = decode_mime_words(msg.get("Subject", ""))
        subj_low = subject.lower()
        if any(bad in subj_low for bad in IGNORE_SUBJECT_KWS):
            continue

        sender = clean_sender(msg.get("From", ""))
        date_raw = msg.get("Date", "")
        try:
            dt = email.utils.parsedate_to_datetime(date_raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            dt_vn = dt.astimezone(VN_TZ)
        except Exception:
            dt_vn = datetime.now(VN_TZ)

        snippet = extract_snippet(msg)
        proj_id, proj_name, tag, priority = classify_email(subject, sender, snippet)
        is_relevant = (proj_id != "general") or any(kw in f"{subj_low} {sender.lower()}" for kw in RELEVANT_GENERAL_KWS)

        excel_names = []
        if msg.is_multipart():
            for part in msg.walk():
                fn = decode_mime_words(part.get_filename() or "")
                if not fn or not fn.lower().endswith(".xlsx"):
                    continue
                excel_names.append(fn)
                fn_up = fn.upper()
                if latest_sldt is None and ("SLDT" in fn_up and "PTC-BCT" in fn_up):
                    payload = part.get_payload(decode=True)
                    if payload:
                        try:
                            latest_sldt = parse_sldt_workbook(payload, fn)
                            if latest_sldt:
                                latest_sldt["email_date_iso"] = dt_vn.isoformat(timespec="seconds")
                        except Exception as e:
                            print(f"WARN: Failed parsing SLDT {fn}: {e}", file=sys.stderr)
                elif latest_pqs is None and ("TINH TRANG THANH TOAN" in fn_up or "THANH TOAN CAC DU AN" in fn_up):
                    payload = part.get_payload(decode=True)
                    if payload:
                        try:
                            latest_pqs = parse_pqs_workbook(payload, fn)
                            if latest_pqs:
                                latest_pqs["email_date_iso"] = dt_vn.isoformat(timespec="seconds")
                        except Exception as e:
                            print(f"WARN: Failed parsing PQS {fn}: {e}", file=sys.stderr)

        if is_relevant and len(recent_emails) < 20:
            recent_emails.append({
                "date_iso": dt_vn.isoformat(timespec="seconds"),
                "date_display": dt_vn.strftime("%d/%m %H:%M"),
                "sender": sender,
                "subject": subject,
                "project_id": proj_id,
                "project_name": proj_name,
                "tag": tag,
                "priority": priority,
                "snippet": snippet,
                "attachments": excel_names,
            })

    imap.logout()
    return {"emails": recent_emails, "sldt": latest_sldt, "pqs": latest_pqs}


def apply_gmail_sync(result: dict) -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    now = datetime.now(VN_TZ)
    now_iso = now.isoformat(timespec="seconds")

    timestamps = data["meta"].setdefault("timestamps", {})
    timestamps["gmail_compiled_at"] = now_iso
    data["meta"]["report_date"] = now.strftime("%Y-%m-%d")
    data["meta"]["updated_at"] = now.strftime("%Y-%m-%d %H:%M +07:00 (Auto Remote · ERP+Gmail)")

    if result["emails"]:
        data["recent_emails"] = result["emails"]

    proj_map = {p["id"]: p for p in data["projects"]}
    for p in data["projects"]:
        p["compiled_at"] = now_iso

    # Apply parsed SLDT workbook
    sldt = result.get("sldt")
    if sldt:
        sub = sldt.get("subtotal") or {}
        if sub:
            data["kpi_summary"].update(sub)
        if sldt.get("week_label"):
            timestamps["sl_source_label"] = sldt["week_label"]
        if sldt.get("period_label"):
            timestamps["sl_period_label"] = sldt["period_label"]
        if sldt.get("email_date_iso"):
            timestamps["kpi_as_of"] = sldt["email_date_iso"]
        wk = sldt.get("week_label", "BCT Tuần")
        per = sldt.get("period_label", "")
        timestamps["kpi_short_label"] = f"{wk} ({per})".strip()

        projs = sldt.get("projects") or {}
        if "DA26036" in projs and "DA26041" in projs and "sonasea" in proj_map:
            h, pb = projs["DA26036"], projs["DA26041"]
            slth_act = round(h["slth_actual_b"] + pb["slth_actual_b"], 2)
            slth_pln = round(h["slth_plan_b"] + pb["slth_plan_b"], 2)
            slnt_act = round(h["slnt_actual_b"] + pb["slnt_actual_b"], 2)
            slnt_pln = round(h["slnt_plan_b"] + pb["slnt_plan_b"], 2)
            proj_map["sonasea"]["t12_metrics"].update({
                "slth_plan_b": slth_pln,
                "slth_actual_b": slth_act,
                "slth_pct": round((slth_act / slth_pln) * 100, 1) if slth_pln else 0.0,
                "slnt_plan_b": slnt_pln,
                "slnt_actual_b": slnt_act,
                "slnt_pct": round((slnt_act / slnt_pln) * 100, 1) if slnt_pln else 0.0,
            })
            proj_map["sonasea"]["six_points"]["output"] = (
                f"{wk} ({per}): Hotel SLTH {h['slth_actual_b']}/{h['slth_plan_b']} tỷ ({h['slth_pct']}%), "
                f"SLNT {h['slnt_actual_b']}/{h['slnt_plan_b']} tỷ ({h['slnt_pct']}%). "
                f"Public SLTH {pb['slth_actual_b']}/{pb['slth_plan_b']} tỷ ({pb['slth_pct']}%), "
                f"SLNT {pb['slnt_actual_b']}/{pb['slnt_plan_b']} tỷ ({pb['slnt_pct']}%)."
            )
        if "DA25328" in projs and "sailing" in proj_map:
            sl = projs["DA25328"]
            proj_map["sailing"]["t12_metrics"].update(sl)
            proj_map["sailing"]["six_points"]["output"] = (
                f"{wk} ({per}): SLTH {sl['slth_actual_b']}/{sl['slth_plan_b']} tỷ ({sl['slth_pct']}%), "
                f"SLNT {sl['slnt_actual_b']}/{sl['slnt_plan_b']} tỷ ({sl['slnt_pct']}%)."
            )
        if "DA24136_DAI TRA" in projs and "tienbo" in proj_map:
            tb = projs["DA24136_DAI TRA"]
            proj_map["tienbo"]["t12_metrics"].update({
                "slth_actual_b": tb["slth_actual_b"],
                "slth_pct": tb["slth_pct"],
                "slnt_actual_b": tb["slnt_actual_b"],
            })
        if "DA25447" in projs and "odc" in proj_map:
            odc = projs["DA25447"]
            proj_map["odc"]["six_points"]["output"] = (
                f"{wk} ({per}): SLTH {odc['slth_actual_b']}/{odc['slth_plan_b']} tỷ ({odc['slth_pct']}%), "
                f"SLNT {odc['slnt_actual_b']}/{odc['slnt_plan_b']} tỷ ({odc['slnt_pct']}%)."
            )

    # Apply parsed P.QS payment workbook
    pqs = result.get("pqs")
    if pqs:
        as_of = pqs.get("as_of") or now.strftime("%d/%m/%Y")
        for pid, pm in (pqs.get("projects") or {}).items():
            if pid in proj_map:
                proj_map[pid]["pqs_latest"] = {"as_of": as_of, **pm}
                summary = (
                    f"P.QS {as_of}: Đã TT {pm['paid_b']}/{pm['contract_vat_b']} tỷ ({pm['paid_pct']}%); "
                    f"đã duyệt chưa TT {pm['approved_unpaid_b']} tỷ; đang trình Claim {pm['claiming_b']} tỷ."
                )
                proj_map[pid]["six_points"]["payment_vo"] = summary

    # Refresh alert compilation timestamp so users see Gmail was re-verified
    for a in data.get("alerts", []):
        a["verified_at"] = now_iso

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Synced Gmail OK at {now_iso}: {len(result['emails'])} relevant emails, "
        f"SLDT={'YES' if sldt else 'NO'}, PQS={'YES' if pqs else 'NO'}."
    )


def main():
    user = re.sub(r"[\s\u00a0\u200b-\u200d\ufeff]+", "", os.environ.get("GMAIL_USER") or "") or "andrew3111987@gmail.com"
    raw_pass = os.environ.get("GMAIL_APP_PASSWORD") or ""
    # Strip all ASCII & Unicode whitespace (including iOS NBSP \u00a0, tabs, newlines, zero-width chars)
    app_password = re.sub(r"[\s\u00a0\u200b-\u200d\ufeff]+", "", raw_pass)
    if not app_password:
        print("SKIP: GMAIL_APP_PASSWORD secret is not set yet — keeping existing Gmail data.")
        sys.exit(0)
    is_ascii = app_password.isascii()
    is_16_alpha = bool(re.fullmatch(r"[a-zA-Z]{16}", app_password))
    print(f"Gmail IMAP login: user={user}, pass_len={len(app_password)}, ascii={is_ascii}, app_pass_16_alpha={is_16_alpha}")
    if not is_ascii:
        print("ERROR: Secret contains non-ASCII characters. Please paste only the 16-letter Google App Password.", file=sys.stderr)
        sys.exit(1)
    result = fetch_gmail(user, app_password)
    apply_gmail_sync(result)


if __name__ == "__main__":
    main()
