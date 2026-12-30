#!/usr/bin/env python3
"""
Headless Alliance ERP sync script for GitHub Actions remote daily automation.
Reads ERP_USER and ERP_PASS from environment variables (GitHub Secrets),
pulls live data from https://alliancevn.company, and updates data/dashboard-data.json.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "dashboard-data.json"
VN_TZ = timezone(timedelta(hours=7))

TARGET_CODES = {
    "DA26036": "sonasea",
    "DA26041": "sonasea",
    "DA25328": "sailing",
    "DA24136": "tienbo",
    "DA26136": "tienbo",
    "DA26059": "hotram",
    "DA25261": "hotram",
    "DA25068": "hotram",
    "DA24063": "hotram",
    "DA25447": "odc",
}

SHORT_NAMES = {
    "DA26036": "Sonasea Hotel",
    "DA26041": "Sonasea Public",
    "DA25328": "Sailing HL",
    "DA24136": "Tiến Bộ BP15",
    "DA26136": "Tiến Bộ BP15",
    "DA26059": "Hồ Tràm Facility",
    "DA25261": "Hồ Tràm 26 Suites",
    "DA25068": "Hồ Tràm BOH",
    "DA24063": "Hồ Tràm Public",
    "DA25447": "ODC Q1",
}


def parse_num(s: str) -> float:
    if not s:
        return 0.0
    cleaned = re.sub(r"[^0-9.\-]", "", s.replace(",", ""))
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def parse_int(s: str) -> int:
    try:
        return int(parse_num(s))
    except Exception:
        return 0


def sync_from_erp(user: str, password: str) -> dict:
    result = {
        "tender": {},
        "manpower": {},
        "orders": [],
        "approvals": [],
    }
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.set_default_timeout(45000)

        # 1. Login
        page.goto("https://alliancevn.company/Account/Login?Returnurl=/default.aspx", wait_until="networkidle")
        page.locator("input[type='text'], input[placeholder*='user' i]").first.fill(user)
        page.locator("input[type='password']").first.fill(password)
        page.locator("button:has-text('Sign In'), input[type='submit']").first.click()
        page.wait_for_load_state("networkidle")
        if "Login" in page.url:
            raise RuntimeError("ERP login failed — still on Login page.")

        # 2. Tender Project Dashboard
        page.goto("https://alliancevn.company/site/TenderProjectDashboard", wait_until="networkidle")
        page.wait_for_timeout(1500)
        cards = page.evaluate("""() => {
            const lines = document.body.innerText.split('\\n').map(s => s.trim()).filter(Boolean);
            const idx = lines.indexOf('Grid View');
            const rest = idx >= 0 ? lines.slice(idx + 1) : lines;
            const out = [];
            for (let i = 0; i < rest.length; i++) {
                if (/^(DA|EX|QS)\\d{5}$/.test(rest[i])) {
                    out.push(rest.slice(i, i + 14));
                }
            }
            return out;
        }""")
        for c in cards:
            code = c[0]
            if code in TARGET_CODES:
                tv_idx = c.index("Total Value") + 1 if "Total Value" in c else -1
                ov_idx = c.index("Output Value") + 1 if "Output Value" in c else -1
                cp_idx = c.index("Completed") + 1 if "Completed" in c else -1
                result["tender"][code] = {
                    "name": c[1] if len(c) > 1 else "",
                    "tender_b": round(parse_num(c[tv_idx]) / 1e9, 2) if tv_idx > 0 and tv_idx < len(c) else 0.0,
                    "output_b": round(parse_num(c[ov_idx]) / 1e9, 2) if ov_idx > 0 and ov_idx < len(c) else 0.0,
                    "pct": round(parse_num(c[cp_idx]), 2) if cp_idx > 0 and cp_idx < len(c) else 0.0,
                }

        # 3. Manpower Daily List
        page.goto("https://alliancevn.company/site/SiteManPowerDailyList", wait_until="networkidle")
        page.wait_for_timeout(2500)
        mp_rows = page.evaluate("""() => {
            const codes = new Set(['DA26036','DA26041','DA25328','DA25447','DA24136','DA26136','DA26059','DA25261','DA25068','DA24063']);
            return Array.from(document.querySelectorAll('tr'))
                .filter(tr => tr.cells.length >= 10 && tr.cells.length <= 28 && codes.has((tr.cells[1]?.innerText || '').trim()))
                .map(tr => ({
                    code: tr.cells[1].innerText.trim(),
                    date: (tr.cells[3]?.innerText || '').trim(),
                    sub: (tr.cells[4]?.innerText || '').trim(),
                    bch: (tr.cells[5]?.innerText || '').trim(),
                    ehs: (tr.cells[7]?.innerText || '').trim(),
                    workers: (tr.cells[21]?.innerText || '').trim()
                }));
        }""")
        for row in mp_rows:
            code = row["code"]
            if code not in result["manpower"]:
                result["manpower"][code] = {
                    "date": row["date"],
                    "bch": parse_int(row["bch"]),
                    "workers": parse_int(row["workers"]),
                    "sub": parse_int(row["sub"]),
                    "ehs": parse_int(row["ehs"]),
                }

        # 4. Factory Orders
        page.goto("https://alliancevn.company/site/factory_order", wait_until="networkidle")
        page.wait_for_timeout(1500)
        fo_rows = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('table tr'))
                .filter(tr => tr.cells.length >= 6 && tr.cells.length <= 20 && /(DA|EX|QS)\\d{5}/.test(tr.innerText))
                .slice(0, 25)
                .map(tr => Array.from(tr.cells).slice(0, 9).map(td => td.innerText.trim()));
        }""")
        for r in fo_rows:
            if len(r) >= 7 and r[1] in TARGET_CODES:
                result["orders"].append({
                    "kind": "Factory",
                    "status": r[0] or "Open",
                    "project": r[1],
                    "project_short": SHORT_NAMES.get(r[1], r[1]),
                    "order_no": r[2],
                    "desc": r[4] or r[3],
                    "amount_m": round(parse_num(r[5]) / 1e6, 2),
                    "date": r[6] or "Gần đây",
                })

        # 5. Site Orders
        page.goto("https://alliancevn.company/site/site_order", wait_until="networkidle")
        page.wait_for_timeout(1500)
        so_rows = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('table tr'))
                .filter(tr => tr.cells.length >= 6 && tr.cells.length <= 20 && /(DA|EX|QS)\\d{5}/.test(tr.innerText))
                .slice(0, 25)
                .map(tr => Array.from(tr.cells).slice(0, 9).map(td => td.innerText.trim()));
        }""")
        for r in so_rows:
            if len(r) >= 7 and r[1] in TARGET_CODES:
                kind_lbl = f"Site ({r[3][:3]})" if r[3] else "Site"
                result["orders"].append({
                    "kind": kind_lbl,
                    "status": r[0] or "Open",
                    "project": r[1],
                    "project_short": SHORT_NAMES.get(r[1], r[1]),
                    "order_no": r[2],
                    "desc": r[5] or r[4],
                    "amount_m": round(parse_num(r[6]) / 1e6, 2),
                    "date": "Chờ duyệt" if r[0] == "Pending" else "Gần đây",
                })

        # 6. Pending Approvals
        page.goto("https://alliancevn.company/Account/PendingApprovals", wait_until="networkidle")
        page.wait_for_timeout(1500)
        ap_rows = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('table tr'))
                .filter(tr => tr.cells.length >= 7 && /^\\d{3,}$/.test((tr.cells[0]?.innerText || '').trim()))
                .map(tr => Array.from(tr.cells).slice(0, 7).map(td => td.innerText.trim()));
        }""")
        for r in ap_rows:
            doc_no, typ, title, _step, _status, sender, created = r[:7]
            priority = "urgent" if "Factory" in typ or "Site" in typ else "normal"
            result["approvals"].append({
                "doc_no": doc_no,
                "type": typ,
                "title": title,
                "sender": sender,
                "created": created,
                "priority": priority,
            })

        browser.close()
    return result


def merge_data(erp: dict) -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    now = datetime.now(VN_TZ)
    now_iso = now.isoformat(timespec="seconds")
    data["meta"]["updated_at"] = now.strftime("%Y-%m-%d %H:%M +07:00 (Auto Remote)")
    data["meta"]["report_date"] = now.strftime("%Y-%m-%d")
    timestamps = data["meta"].setdefault("timestamps", {})
    timestamps["erp_synced_at"] = now_iso
    timestamps["approvals_synced_at"] = now_iso
    if erp["orders"]:
        timestamps["orders_synced_at"] = now_iso
    if erp["manpower"]:
        timestamps["manpower_synced_at"] = now_iso

    # Update ERP tender & completion per project
    total_tender_7 = 0.0
    for proj in data["projects"]:
        pid = proj["id"]
        sub_pkgs = proj["erp"].get("sub_packages", [])
        if sub_pkgs:
            t_sum = 0.0
            o_sum = 0.0
            updated_any = False
            for sp in sub_pkgs:
                code = sp["code"]
                if code in erp["tender"]:
                    sp["tender_b"] = erp["tender"][code]["tender_b"]
                    sp["output_b"] = erp["tender"][code]["output_b"]
                    sp["pct"] = erp["tender"][code]["pct"]
                    updated_any = True
                t_sum += sp.get("tender_b") or 0.0
                o_sum += sp.get("output_b") or 0.0
            if updated_any and t_sum > 0:
                proj["erp"]["tender_value_b"] = round(t_sum, 2)
                proj["erp"]["output_value_b"] = round(o_sum, 2)
                proj["erp"]["completion_pct"] = round((o_sum / t_sum) * 100, 2)
                proj["erp"]["synced_at"] = now_iso
        if proj["erp"].get("tender_value_b"):
            total_tender_7 += proj["erp"]["tender_value_b"]

        # Update manpower if found today
        matched_mp = [erp["manpower"][c] for c in proj["codes"] if c in erp["manpower"]]
        if matched_mp:
            bch = sum(m["bch"] for m in matched_mp)
            workers = sum(m["workers"] for m in matched_mp)
            sub = sum(m["sub"] for m in matched_mp)
            dt = matched_mp[0]["date"]
            proj["manpower_today"]["bch"] = bch
            proj["manpower_today"]["workers"] = workers
            proj["manpower_today"]["sub"] = sub
            proj["manpower_today"]["data_date"] = dt
            proj["manpower_today"]["synced_at"] = now_iso
            proj["manpower_today"]["note"] = (
                f"ERP {dt}: {bch} BCH + {workers} CN Alliance + {sub} NTP = {bch + workers + sub} người"
            )

    if total_tender_7 > 0:
        data["kpi_summary"]["erp_total_tender_7_projects_b"] = round(total_tender_7, 2)

    if erp["orders"]:
        data["recent_orders"] = sorted(
            erp["orders"], key=lambda x: x["amount_m"], reverse=True
        )[:15]

    data["pending_approvals"] = erp["approvals"]
    data["kpi_summary"]["pending_approvals_count"] = len(erp["approvals"])

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Synced ERP OK at {data['meta']['updated_at']}: "
        f"{len(erp['tender'])} projects, {len(erp['manpower'])} manpower rows, "
        f"{len(erp['orders'])} orders, {len(erp['approvals'])} pending approvals."
    )


def main():
    user = os.environ.get("ERP_USER", "").strip()
    password = os.environ.get("ERP_PASS", "").strip()
    if not user or not password:
        print("ERROR: ERP_USER and ERP_PASS environment variables are required.", file=sys.stderr)
        sys.exit(1)
    erp = sync_from_erp(user, password)
    merge_data(erp)


if __name__ == "__main__":
    main()
