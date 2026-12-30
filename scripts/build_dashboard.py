#!/usr/bin/env python3
"""
Build the standalone Bright Mobile + Desktop PD Command Dashboard (index.html)
and the phone-optimized Gmail HTML Digest (email_digest.html) from dashboard-data.json.
"""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "dashboard-data.json"
APP_OUT = BASE_DIR / "index.html"
EMAIL_OUT = BASE_DIR / "email_digest.html"
LIVE_URL = "https://andrew3111987.github.io/pd-dashboard/"


def build_web_app(data: dict) -> str:
    data_json = json.dumps(data, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="theme-color" content="#ffffff" />
  <link rel="manifest" href="./manifest.json" />
  <link rel="apple-touch-icon" href="./icon.svg" />
  <title>PD Command Dashboard — 7 Dự Án</title>
  <style>
    :root {{
      --bg: #f3f6fb;
      --surface: #ffffff;
      --surface-2: #f8fafc;
      --border: #e2e8f0;
      --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
      --text: #0f172a;
      --muted: #64748b;
      --primary: #0284c7;
      --primary-bg: #e0f2fe;
      --red: #dc2626;
      --red-bg: #fef2f2;
      --red-border: #fecaca;
      --amber: #d97706;
      --amber-bg: #fffbeb;
      --amber-border: #fde68a;
      --green: #059669;
      --green-bg: #ecfdf5;
      --green-border: #a7f3d0;
      --purple: #7c3aed;
      --purple-bg: #f5f3ff;
      --radius: 14px;
    }}
    body.dark {{
      --bg: #0b1220;
      --surface: #111a2e;
      --surface-2: #17233d;
      --border: #243352;
      --shadow: none;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --primary: #38bdf8;
      --primary-bg: rgba(56, 189, 248, 0.14);
      --red: #fb7185;
      --red-bg: rgba(244, 63, 94, 0.14);
      --red-border: rgba(244, 63, 94, 0.35);
      --amber: #fbbf24;
      --amber-bg: rgba(245, 158, 11, 0.14);
      --amber-border: rgba(245, 158, 11, 0.35);
      --green: #34d399;
      --green-bg: rgba(16, 185, 129, 0.14);
      --green-border: rgba(16, 185, 129, 0.35);
      --purple: #a78bfa;
      --purple-bg: rgba(167, 139, 250, 0.14);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.48;
      padding-bottom: 80px;
    }}
    .container {{ max-width: 1220px; margin: 0 auto; padding: 14px; }}
    header {{
      position: sticky; top: 0; z-index: 40;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 12px 14px;
    }}
    body.dark header {{ background: rgba(11, 18, 32, 0.94); }}
    .header-inner {{
      max-width: 1220px; margin: 0 auto;
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }}
    .brand h1 {{ font-size: 16px; font-weight: 800; letter-spacing: -0.2px; color: var(--text); }}
    .brand p {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
    .header-actions {{ display: flex; gap: 8px; align-items: center; }}
    .btn {{
      border: 1px solid var(--border); background: var(--surface); color: var(--text);
      padding: 7px 11px; border-radius: 10px; font-size: 12px; font-weight: 700;
      cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 5px;
      box-shadow: var(--shadow);
    }}
    .btn-primary {{ background: var(--primary); border-color: var(--primary); color: #ffffff; }}
    .btn-refresh {{ background: var(--green-bg); border-color: var(--green-border); color: var(--green); }}
    .btn-refresh.spinning {{ opacity: 0.7; pointer-events: none; }}
    .toast {{
      position: fixed; top: 68px; left: 50%; transform: translateX(-50%); z-index: 90;
      background: #0f172a; color: #ffffff; padding: 9px 14px; border-radius: 999px;
      font-size: 12px; font-weight: 700; box-shadow: 0 6px 20px rgba(15,23,42,0.22);
      display: none; white-space: nowrap; max-width: 92vw; overflow: hidden; text-overflow: ellipsis;
    }}
    .modal-backdrop {{
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45); z-index: 80;
      display: none; align-items: flex-end; justify-content: center;
    }}
    @media (min-width: 768px) {{ .modal-backdrop {{ align-items: center; }} }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-sheet {{
      background: var(--surface); border: 1px solid var(--border);
      width: 100%; max-width: 440px; border-radius: 18px 18px 0 0; padding: 18px 16px 24px;
      box-shadow: 0 -8px 30px rgba(15,23,42,0.18); display: flex; flex-direction: column; gap: 10px;
    }}
    @media (min-width: 768px) {{ .modal-sheet {{ border-radius: 16px; }} }}
    .modal-title {{ font-size: 15px; font-weight: 800; color: var(--text); }}
    .modal-sub {{ font-size: 12px; color: var(--muted); }}
    .sheet-btn {{
      width: 100%; justify-content: center; padding: 11px 14px; font-size: 13px; border-radius: 12px;
    }}

    .kpi-grid {{
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 12px 0 14px;
    }}
    @media (min-width: 768px) {{ .kpi-grid {{ grid-template-columns: repeat(5, 1fr); }} }}
    .kpi-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 12px 13px; display: flex; flex-direction: column; gap: 4px; box-shadow: var(--shadow);
    }}
    .kpi-label {{ font-size: 10.5px; color: var(--muted); font-weight: 700; text-transform: uppercase; letter-spacing: 0.2px; }}
    .kpi-val {{ font-size: 20px; font-weight: 800; letter-spacing: -0.4px; }}
    .kpi-sub {{ font-size: 11px; color: var(--muted); }}
    .c-red {{ color: var(--red); }}
    .c-amber {{ color: var(--amber); }}
    .c-green {{ color: var(--green); }}
    .c-primary {{ color: var(--primary); }}

    .alert-summary-bar {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px;
    }}
    .alert-stat {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      padding: 10px 12px; cursor: pointer; box-shadow: var(--shadow);
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      transition: transform 0.12s ease;
    }}
    .alert-stat:active {{ transform: scale(0.98); }}
    .alert-stat.schedule {{ border-left: 4px solid var(--red); }}
    .alert-stat.cost {{ border-left: 4px solid var(--amber); }}
    .alert-stat.quality {{ border-left: 4px solid var(--purple); }}
    .alert-stat .as-title {{ font-size: 11px; font-weight: 700; color: var(--muted); }}
    .alert-stat .as-num {{ font-size: 18px; font-weight: 800; color: var(--text); }}

    .tabs-desktop {{
      display: none; gap: 8px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 10px;
    }}
    @media (min-width: 768px) {{ .tabs-desktop {{ display: flex; }} }}
    .tab-btn {{
      border: 1px solid var(--border); background: var(--surface); color: var(--muted);
      padding: 8px 14px; border-radius: 10px; font-size: 13px; font-weight: 700; cursor: pointer;
    }}
    .tab-btn.active {{ background: var(--primary); color: #ffffff; border-color: var(--primary); }}

    .bottom-nav {{
      position: fixed; bottom: 0; left: 0; right: 0; z-index: 50;
      background: var(--surface); border-top: 1px solid var(--border);
      display: grid; grid-template-columns: repeat(5, 1fr); padding: 6px 2px env(safe-area-inset-bottom, 6px);
      box-shadow: 0 -2px 12px rgba(15, 23, 42, 0.06);
    }}
    @media (min-width: 768px) {{ .bottom-nav {{ display: none; }} body {{ padding-bottom: 24px; }} }}
    .nav-item {{
      border: none; background: transparent; color: var(--muted);
      display: flex; flex-direction: column; align-items: center; gap: 2px;
      font-size: 10px; font-weight: 700; padding: 5px 2px; cursor: pointer;
    }}
    .nav-item.active {{ color: var(--primary); }}
    .nav-icon {{ font-size: 17px; }}

    .filters {{ display: flex; gap: 6px; overflow-x: auto; padding-bottom: 10px; }}
    .pill {{
      border: 1px solid var(--border); background: var(--surface); color: var(--muted);
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700;
      white-space: nowrap; cursor: pointer;
    }}
    .pill.active {{ background: var(--primary-bg); color: var(--primary); border-color: var(--primary); }}

    .alerts-grid {{ display: grid; grid-template-columns: 1fr; gap: 10px; }}
    @media (min-width: 900px) {{ .alerts-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .alert-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 13px 14px; box-shadow: var(--shadow); display: flex; flex-direction: column; gap: 6px;
    }}
    .alert-card.critical {{ border-left: 4px solid var(--red); background: linear-gradient(90deg, var(--red-bg) 0%, var(--surface) 22%); }}
    .alert-card.warning {{ border-left: 4px solid var(--amber); background: linear-gradient(90deg, var(--amber-bg) 0%, var(--surface) 22%); }}
    .alert-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .alert-cat {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; }}
    .cat-schedule {{ background: var(--red-bg); color: var(--red); border: 1px solid var(--red-border); }}
    .cat-cost {{ background: var(--amber-bg); color: var(--amber); border: 1px solid var(--amber-border); }}
    .cat-quality {{ background: var(--purple-bg); color: var(--purple); }}
    .alert-proj {{ font-size: 12px; font-weight: 700; color: var(--primary); }}
    .alert-title {{ font-size: 14px; font-weight: 800; color: var(--text); }}
    .alert-detail {{ font-size: 12.5px; color: var(--muted); }}
    .alert-action {{
      font-size: 12px; font-weight: 600; color: var(--text);
      background: var(--surface-2); border: 1px solid var(--border); padding: 7px 10px; border-radius: 8px; margin-top: 2px;
    }}

    .projects-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
    @media (min-width: 900px) {{ .projects-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 14px; display: flex; flex-direction: column; gap: 10px; box-shadow: var(--shadow);
    }}
    .card-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }}
    .card-title {{ font-size: 15px; font-weight: 800; color: var(--text); }}
    .card-meta {{ font-size: 11.5px; color: var(--muted); margin-top: 2px; }}
    .badge {{
      padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap;
    }}
    .badge.high {{ background: var(--red-bg); color: var(--red); border: 1px solid var(--red-border); }}
    .badge.medium {{ background: var(--amber-bg); color: var(--amber); border: 1px solid var(--amber-border); }}
    .badge.low {{ background: var(--green-bg); color: var(--green); border: 1px solid var(--green-border); }}

    .metrics-row {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
      background: var(--surface-2); border: 1px solid var(--border); padding: 10px; border-radius: 10px;
    }}
    .m-item span {{ display: block; font-size: 10.5px; color: var(--muted); font-weight: 600; }}
    .m-item strong {{ font-size: 13.5px; font-weight: 800; color: var(--text); }}

    .bar-wrap {{ margin-top: 2px; }}
    .bar-label {{ display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); margin-bottom: 4px; font-weight: 600; }}
    .bar {{ height: 8px; background: #e2e8f0; border-radius: 999px; overflow: hidden; }}
    body.dark .bar {{ background: var(--surface-2); }}
    .bar > div {{ height: 100%; border-radius: 999px; background: linear-gradient(90deg, #0284c7, #38bdf8); }}

    .info-line {{ font-size: 12.5px; color: var(--text); }}
    .info-line strong {{ color: var(--muted); font-weight: 700; }}
    .const-box {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px 11px; display: flex; flex-direction: column; gap: 5px; font-size: 12.5px;
    }}
    .const-head {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }}
    .const-label {{ font-size: 11px; font-weight: 800; text-transform: uppercase; color: var(--muted); }}
    .st-pill {{ font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; }}
    .st-red {{ background: var(--red-bg); color: var(--red); border: 1px solid var(--red-border); }}
    .st-amber {{ background: var(--amber-bg); color: var(--amber); border: 1px solid var(--amber-border); }}
    .st-green {{ background: var(--green-bg); color: var(--green); border: 1px solid var(--green-border); }}
    .st-blue {{ background: var(--primary-bg); color: var(--primary); }}
    .const-blocker {{ font-size: 12px; color: var(--red); background: var(--red-bg); padding: 6px 8px; border-radius: 7px; }}
    .const-overview {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 12px 14px; margin-bottom: 12px; box-shadow: var(--shadow);
    }}
    .const-overview h2 {{ font-size: 14px; font-weight: 800; margin-bottom: 8px; color: var(--text); }}
    .const-mini-grid {{ display: grid; grid-template-columns: 1fr; gap: 6px; }}
    @media (min-width: 768px) {{ .const-mini-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .const-mini {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      background: var(--surface-2); border: 1px solid var(--border); padding: 8px 10px; border-radius: 10px; font-size: 12px;
    }}
    .const-mini b {{ color: var(--text); }}
    .const-mini small {{ display: block; color: var(--muted); font-size: 11px; }}
    .actions-box {{
      background: var(--primary-bg); border-left: 3px solid var(--primary);
      padding: 9px 11px; border-radius: 8px; font-size: 12.5px;
    }}
    .actions-box ul {{ padding-left: 16px; margin-top: 4px; }}
    .actions-box li {{ margin-bottom: 3px; }}

    details {{ border-top: 1px dashed var(--border); padding-top: 8px; }}
    summary {{ font-size: 12.5px; font-weight: 700; color: var(--primary); cursor: pointer; }}
    .six-grid {{ display: grid; gap: 6px; margin-top: 8px; font-size: 12.5px; }}
    .six-item {{ background: var(--surface-2); border: 1px solid var(--border); padding: 8px 10px; border-radius: 8px; }}
    .six-item b {{ color: var(--primary); display: block; font-size: 11px; margin-bottom: 2px; }}

    .table-wrap {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ background: var(--surface-2); color: var(--muted); font-size: 11px; text-transform: uppercase; white-space: nowrap; font-weight: 700; }}
    .tag {{ display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }}
    .tag-released {{ background: var(--green-bg); color: var(--green); }}
    .tag-pending {{ background: var(--amber-bg); color: var(--amber); }}
    .tag-urgent {{ background: var(--red-bg); color: var(--red); }}

    .note-banner {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 11px 13px; font-size: 12px; color: var(--muted); margin-top: 14px; box-shadow: var(--shadow);
    }}
    .note-banner ul {{ padding-left: 16px; margin-top: 4px; }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}

    .rt-bar {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 10px 12px; margin-bottom: 12px; box-shadow: var(--shadow);
      display: flex; flex-direction: column; gap: 7px;
    }}
    .rt-top {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      font-size: 12px; font-weight: 700; color: var(--text);
    }}
    .rt-clock {{
      display: inline-flex; align-items: center; gap: 6px; font-variant-numeric: tabular-nums;
    }}
    .rt-chips {{
      display: grid; grid-template-columns: 1fr; gap: 6px;
    }}
    @media (min-width: 768px) {{ .rt-chips {{ grid-template-columns: repeat(3, 1fr); }} }}
    .rt-chip {{
      display: flex; align-items: center; justify-content: space-between; gap: 6px;
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 9px;
      padding: 6px 9px; font-size: 11px; color: var(--text);
    }}
    .rt-chip-left {{ display: flex; align-items: center; gap: 6px; min-width: 0; }}
    .rt-chip-title {{ font-weight: 700; white-space: nowrap; }}
    .rt-chip-time {{ color: var(--muted); font-size: 10.5px; white-space: nowrap; font-variant-numeric: tabular-nums; }}
    .rt-age {{ font-size: 10.5px; font-weight: 700; padding: 1px 6px; border-radius: 999px; white-space: nowrap; }}
    .rt-age.fresh {{ background: var(--green-bg); color: var(--green); }}
    .rt-age.aging {{ background: var(--amber-bg); color: var(--amber); }}
    .rt-age.stale {{ background: var(--red-bg); color: var(--red); }}
    .rt-dot {{
      width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; display: inline-block;
    }}
    .rt-dot.live {{ background: var(--green); box-shadow: 0 0 0 3px var(--green-bg); animation: pulseDot 2s infinite; }}
    .rt-dot.fresh {{ background: var(--green); }}
    .rt-dot.aging {{ background: var(--amber); }}
    .rt-dot.stale {{ background: var(--red); }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.55; transform: scale(0.92); }}
    }}

    .kpi-stamp {{
      font-size: 10px; color: var(--muted); margin-top: 2px; padding-top: 4px;
      border-top: 1px dashed var(--border); display: flex; align-items: center; gap: 4px;
    }}
    .section-stamp {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 7px 11px; margin-bottom: 10px; font-size: 11.5px; color: var(--muted);
    }}
    .section-stamp b {{ color: var(--text); }}
    .alert-meta-foot {{
      display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap;
      margin-top: 3px; padding-top: 6px; border-top: 1px dashed var(--border);
      font-size: 11px; color: var(--muted);
    }}
    .proj-stamp-row {{
      display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap;
      font-size: 10.5px; color: var(--muted); margin-bottom: -4px;
    }}
    .dl-pill {{
      font-size: 10.5px; font-weight: 800; padding: 2px 7px; border-radius: 999px; white-space: nowrap;
    }}
    .dl-overdue {{ background: var(--red-bg); color: var(--red); border: 1px solid var(--red-border); }}
    .dl-today {{ background: var(--red-bg); color: var(--red); border: 1px solid var(--red-border); }}
    .dl-soon {{ background: var(--amber-bg); color: var(--amber); border: 1px solid var(--amber-border); }}
    .dl-ok {{ background: var(--primary-bg); color: var(--primary); }}

    .sync-banner {{
      display: none; align-items: center; justify-content: space-between; gap: 10px;
      background: var(--primary-bg); border: 1px solid var(--primary); color: var(--text);
      border-radius: var(--radius); padding: 10px 13px; margin-bottom: 12px; font-size: 12.5px; font-weight: 700;
    }}
    .sync-banner.active {{ display: flex; }}
    .sync-banner.done {{ background: var(--green-bg); border-color: var(--green-border); color: var(--green); }}
    .sync-banner.err {{ background: var(--red-bg); border-color: var(--red-border); color: var(--red); }}
    .token-box {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 12px;
      padding: 11px 12px; display: none; flex-direction: column; gap: 8px; font-size: 12px; color: var(--muted);
    }}
    .token-box.open {{ display: flex; }}
    .token-input {{
      width: 100%; padding: 9px 10px; border-radius: 9px; border: 1px solid var(--border);
      background: var(--surface); color: var(--text); font-size: 12.5px; font-family: monospace;
    }}
    .token-row {{ display: flex; gap: 6px; }}
    .rt-chip.clickable {{ cursor: pointer; }}
    .rt-chip.clickable:active {{ transform: scale(0.99); }}

    .email-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 12px 14px; box-shadow: var(--shadow); display: flex; flex-direction: column; gap: 6px;
    }}
    .email-card.high {{ border-left: 4px solid var(--primary); }}
    .email-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .email-tag {{
      font-size: 10.5px; font-weight: 800; padding: 2px 8px; border-radius: 999px;
      background: var(--primary-bg); color: var(--primary);
    }}
    .email-subj {{ font-size: 13.5px; font-weight: 800; color: var(--text); }}
    .email-snip {{ font-size: 12px; color: var(--muted); }}
    .email-att {{
      display: inline-block; font-size: 10.5px; font-weight: 700; color: var(--green);
      background: var(--green-bg); border: 1px solid var(--green-border);
      padding: 2px 7px; border-radius: 6px; margin-right: 4px; margin-top: 2px;
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div class="brand">
        <h1>📊 PD Command Dashboard</h1>
        <p id="updatedMeta"></p>
      </div>
      <div class="header-actions">
        <button class="btn btn-refresh" id="refreshBtn" onclick="handleUpdateClick()">🔄 Cập nhật</button>
        <a class="btn btn-primary" id="headerApprovalBtn" href="https://alliancevn.company/Account/PendingApprovals" target="_blank">ERP Duyệt</a>
        <button class="btn" onclick="document.body.classList.toggle('dark')" title="Đổi giao diện Sáng/Tối">🌓</button>
      </div>
    </div>
  </header>

  <div class="toast" id="toast"></div>

  <div class="modal-backdrop" id="updateModal" onclick="if(event.target===this) closeUpdateSheet()">
    <div class="modal-sheet">
      <div class="modal-title">🔄 Đồng bộ dữ liệu ERP & Gmail</div>
      <div class="modal-sub" id="modalUpdatedInfo">Chọn đồng bộ chủ động (kéo dữ liệu ERP + Gmail mới nhất về app) hoặc tải lại bản đang có.</div>
      <button class="btn btn-refresh sheet-btn" id="oneTapSyncBtn" onclick="triggerRemoteSyncNow()">🚀 Đồng bộ chủ động ERP + Gmail ngay</button>
      <button class="btn btn-primary sheet-btn" onclick="refreshDataNow(false)">⚡ Tải nhanh dữ liệu mới nhất trên web</button>
      <div class="token-box" id="tokenSetupBox">
        <div><b>🔑 Cài đặt 1 lần để bấm Cập nhật là tự đồng bộ ERP + Gmail:</b></div>
        <div>1. Mở <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" style="color:var(--primary);font-weight:700;">GitHub Token (Fine-grained)</a> → chọn repo <b>pd-dashboard</b> → bật quyền <b>Actions: Read and write</b> → Generate.</div>
        <div>2. Dán mã vào ô dưới (chỉ lưu riêng trên máy này, không gửi ra ngoài):</div>
        <input class="token-input" id="ghTokenInput" type="password" placeholder="github_pat_..." autocomplete="off" />
        <div class="token-row">
          <button class="btn btn-primary" style="flex:1;justify-content:center;" onclick="saveSyncToken()">💾 Lưu & Kích hoạt</button>
          <button class="btn" onclick="clearSyncToken()">Xóa mã</button>
        </div>
      </div>
      <button class="btn sheet-btn" id="toggleTokenBtn" onclick="toggleTokenSetup()">⚙️ Cài đặt kết nối đồng bộ 1 chạm</button>
      <a class="btn sheet-btn" href="https://github.com/Andrew3111987/pd-dashboard/actions/workflows/daily-update.yml" target="_blank" onclick="closeUpdateSheet()">☁️ Mở trang GitHub Actions (thủ công)</a>
      <button class="btn sheet-btn" onclick="closeUpdateSheet()">Đóng</button>
    </div>
  </div>

  <div class="container">
    <div class="sync-banner" id="syncBanner">
      <span id="syncBannerText">⏳ Đang đồng bộ ERP & Gmail...</span>
      <span id="syncBannerElapsed" style="font-variant-numeric:tabular-nums;">0s</span>
    </div>

    <div class="rt-bar" id="realtimeBar"></div>

    <div class="kpi-grid" id="kpiStrip"></div>

    <div class="alert-summary-bar" id="alertSummaryBar"></div>

    <div class="tabs-desktop" id="desktopTabs">
      <button class="tab-btn active" data-tab="alerts" id="tabAlertBtn">🚨 Cảnh Báo</button>
      <button class="tab-btn" data-tab="projects">🏗️ 7 Dự Án</button>
      <button class="tab-btn" data-tab="orders">📦 Đặt Hàng ERP</button>
      <button class="tab-btn" data-tab="approvals" id="tabApprovalBtn">✅ Chờ Duyệt</button>
      <button class="tab-btn" data-tab="report">📝 Báo Cáo 6 Mục</button>
    </div>

    <section id="tab-alerts" class="panel active">
      <div class="section-stamp" id="alertsFreshness"></div>
      <div class="filters" id="alertFilters">
        <button class="pill active" data-cat="all">Tất cả cảnh báo</button>
        <button class="pill" data-cat="schedule">⏱️ Tiến độ</button>
        <button class="pill" data-cat="cost">💰 Chi phí</button>
        <button class="pill" data-cat="quality">🛡️ Chất lượng & ATLĐ</button>
        <button class="pill" data-cat="emails" id="emailFilterPill">📧 Email mới</button>
      </div>
      <div class="alerts-grid" id="alertsGrid"></div>
    </section>

    <section id="tab-projects" class="panel">
      <div class="const-overview" id="constructionOverview"></div>
      <div class="filters" id="riskFilters">
        <button class="pill active" data-risk="all">Tất cả (7)</button>
        <button class="pill" data-risk="high">🔴 Ưu tiên cao (2)</button>
        <button class="pill" data-risk="medium">🟡 Theo dõi chặt (4)</button>
        <button class="pill" data-risk="low">🟢 Ổn định (1)</button>
      </div>
      <div class="projects-grid" id="projectsGrid"></div>
    </section>

    <section id="tab-orders" class="panel">
      <div class="section-stamp" id="ordersFreshness"></div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Loại</th><th>Trạng thái</th><th>Dự án</th><th>Mã đơn hàng</th><th>Nội dung</th><th>Giá trị (Tr)</th><th>Ngày</th>
            </tr>
          </thead>
          <tbody id="ordersBody"></tbody>
        </table>
      </div>
    </section>

    <section id="tab-approvals" class="panel">
      <div class="section-stamp" id="approvalsFreshness"></div>
      <div class="card" style="margin-bottom:12px;">
        <div class="card-head">
          <div>
            <div class="card-title">Danh sách chờ GĐDA phê duyệt trên Alliance ERP</div>
            <div class="card-meta" id="approvalsSummaryMeta"></div>
          </div>
          <a class="btn btn-primary" href="https://alliancevn.company/Account/PendingApprovals" target="_blank">Mở ERP →</a>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Doc No</th><th>Loại</th><th>Tiêu đề</th><th>Người gửi</th><th>Ngày tạo</th></tr>
          </thead>
          <tbody id="approvalsBody"></tbody>
        </table>
      </div>
    </section>

    <section id="tab-report" class="panel">
      <div class="card" style="margin-bottom:12px;">
        <div class="card-head">
          <div>
            <div class="card-title">Báo cáo chuẩn 6 mục (Thứ 3 hằng tuần & rà soát T2/T5)</div>
            <div class="card-meta" id="reportFreshnessMeta">Tổng hợp trực tiếp từ ERP, Gmail & KPI thực tế — không tự dự đoán số liệu.</div>
          </div>
          <button class="btn btn-primary" onclick="copyWeeklyReport()">📋 Copy báo cáo</button>
        </div>
      </div>
      <div id="reportContainer" class="projects-grid"></div>
    </section>

    <div class="note-banner" id="notesBox"></div>
  </div>

  <nav class="bottom-nav" id="mobileTabs">
    <button class="nav-item active" data-tab="alerts"><span class="nav-icon">🚨</span><span>Cảnh báo</span></button>
    <button class="nav-item" data-tab="projects"><span class="nav-icon">🏗️</span><span>7 Dự án</span></button>
    <button class="nav-item" data-tab="orders"><span class="nav-icon">📦</span><span>Đặt hàng</span></button>
    <button class="nav-item" data-tab="approvals"><span class="nav-icon">✅</span><span>Duyệt</span></button>
    <button class="nav-item" data-tab="report"><span class="nav-icon">📝</span><span>Báo cáo</span></button>
  </nav>

  <script>
    let DATA = {data_json};
    let currentAlertCat = "all";
    let currentRisk = "all";
    let lastAutoFetchMs = 0;

    function getTimestamps() {{
      const ts = (DATA.meta && DATA.meta.timestamps) || {{}};
      return {{
        erp: ts.erp_synced_at || parseFallbackUpdatedAt(DATA.meta && DATA.meta.updated_at),
        gmail: ts.gmail_compiled_at || "2026-12-28T15:45:00+07:00",
        kpi: ts.kpi_as_of || "2026-12-27T23:59:00+07:00",
        kpiLabel: ts.kpi_label || "BCT Tuần 4 (SLTH/NT đến 27/12) · P.QS 29/12 · Lương CN 11/11–10/12",
        kpiShortLabel: ts.kpi_short_label || "BCT Tuần 4 (đến 27/12)",
        slPeriodLabel: ts.sl_period_label || "đến 27/12",
        slSourceLabel: ts.sl_source_label || "BCT Tuần 4",
        orders: ts.orders_synced_at || ts.erp_synced_at || parseFallbackUpdatedAt(DATA.meta && DATA.meta.updated_at),
        approvals: ts.approvals_synced_at || ts.erp_synced_at || parseFallbackUpdatedAt(DATA.meta && DATA.meta.updated_at),
        manpower: ts.manpower_synced_at || ts.erp_synced_at || parseFallbackUpdatedAt(DATA.meta && DATA.meta.updated_at)
      }};
    }}

    function parseFallbackUpdatedAt(str) {{
      if (!str) return null;
      const m = String(str).match(/(\\d{{4}}-\\d{{2}}-\\d{{2}})\\s+(\\d{{2}}:\\d{{2}})/);
      return m ? `${{m[1]}}T${{m[2]}}:00+07:00` : null;
    }}

    function fmtVNTime(iso, withYear) {{
      if (!iso) return "—";
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return String(iso);
      const parts = new Intl.DateTimeFormat("vi-VN", {{
        timeZone: "Asia/Ho_Chi_Minh",
        day: "2-digit", month: "2-digit", year: "numeric",
        hour: "2-digit", minute: "2-digit", hour12: false
      }}).formatToParts(d).reduce((acc, p) => {{ acc[p.type] = p.value; return acc; }}, {{}});
      return withYear
        ? `${{parts.hour}}:${{parts.minute}} · ${{parts.day}}/${{parts.month}}/${{parts.year}}`
        : `${{parts.day}}/${{parts.month}} ${{parts.hour}}:${{parts.minute}}`;
    }}

    function fmtNowVN() {{
      const d = new Date();
      const parts = new Intl.DateTimeFormat("vi-VN", {{
        timeZone: "Asia/Ho_Chi_Minh",
        day: "2-digit", month: "2-digit", year: "numeric",
        hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false
      }}).formatToParts(d).reduce((acc, p) => {{ acc[p.type] = p.value; return acc; }}, {{}});
      return `${{parts.hour}}:${{parts.minute}}:${{parts.second}} · ${{parts.day}}/${{parts.month}}/${{parts.year}}`;
    }}

    function getRelativeAge(iso) {{
      if (!iso) return {{ text: "không rõ", level: "aging" }};
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return {{ text: "không rõ", level: "aging" }};
      const diffMin = Math.max(0, Math.floor((Date.now() - d.getTime()) / 60000));
      let text;
      if (diffMin < 2) text = "vừa cập nhật";
      else if (diffMin < 60) text = `${{diffMin}} phút trước`;
      else if (diffMin < 1440) {{
        const h = Math.floor(diffMin / 60);
        const m = diffMin % 60;
        text = m >= 10 && h < 6 ? `${{h}}g ${{m}}p trước` : `${{h}} giờ trước`;
      }} else {{
        const days = Math.floor(diffMin / 1440);
        const remH = Math.floor((diffMin % 1440) / 60);
        text = remH >= 2 && days < 3 ? `${{days}} ngày ${{remH}}g trước` : `${{days}} ngày trước`;
      }}
      const level = diffMin < 360 ? "fresh" : (diffMin < 1440 ? "aging" : "stale");
      return {{ text, level }};
    }}

    function fmtDeadlineBadge(ymd) {{
      if (!ymd) return "";
      const nowParts = new Intl.DateTimeFormat("en-CA", {{
        timeZone: "Asia/Ho_Chi_Minh", year: "numeric", month: "2-digit", day: "2-digit"
      }}).format(new Date());
      const todayUtc = Date.parse(nowParts + "T00:00:00Z");
      const targetUtc = Date.parse(ymd + "T00:00:00Z");
      if (Number.isNaN(todayUtc) || Number.isNaN(targetUtc)) return "";
      const diffDays = Math.round((targetUtc - todayUtc) / 86400000);
      const [y, m, d] = ymd.split("-");
      const shortDate = `${{d}}/${{m}}`;
      if (diffDays < 0) return `<span class="dl-pill dl-overdue">⏰ Quá hạn ${{Math.abs(diffDays)}} ngày (${{shortDate}})</span>`;
      if (diffDays === 0) return `<span class="dl-pill dl-today">🔥 Hạn hôm nay (${{shortDate}})</span>`;
      if (diffDays <= 3) return `<span class="dl-pill dl-soon">⏳ Còn ${{diffDays}} ngày (${{shortDate}})</span>`;
      return `<span class="dl-pill dl-ok">📅 Hạn ${{shortDate}} (còn ${{diffDays}} ngày)</span>`;
    }}

    const GH_OWNER = "Andrew3111987";
    const GH_REPO = "pd-dashboard";
    const GH_WORKFLOW = "daily-update.yml";
    const GH_PAT_KEY = "pd_dashboard_gh_pat";
    let isRemoteSyncing = false;

    function getSavedToken() {{
      try {{ return (localStorage.getItem(GH_PAT_KEY) || "").trim(); }} catch (e) {{ return ""; }}
    }}

    function renderRealtimeBar() {{
      const ts = getTimestamps();
      const erpAge = getRelativeAge(ts.erp);
      const gmailAge = getRelativeAge(ts.gmail);
      const kpiAge = getRelativeAge(ts.kpi);
      const hasToken = Boolean(getSavedToken());
      const bar = document.getElementById("realtimeBar");
      if (!bar) return;
      bar.innerHTML = `
        <div class="rt-top">
          <span class="rt-clock"><span class="rt-dot live"></span> Giờ thực tế (VN): <span id="liveClockVal">${{fmtNowVN()}}</span></span>
          <button type="button" onclick="openUpdateSheet()" style="border:none;background:none;color:var(--primary);font-size:11px;font-weight:700;cursor:pointer;padding:0;">
            ${{hasToken ? "⚙️ Đồng bộ 1 chạm: Đã bật" : "⚙️ Cài đồng bộ 1 chạm"}}
          </button>
        </div>
        <div class="rt-chips">
          <div class="rt-chip clickable" onclick="switchTab('orders')">
            <div class="rt-chip-left">
              <span class="rt-dot ${{erpAge.level}}"></span>
              <div>
                <div class="rt-chip-title">⚡ ERP Live</div>
                <div class="rt-chip-time">${{fmtVNTime(ts.erp)}}</div>
              </div>
            </div>
            <span class="rt-age ${{erpAge.level}}">${{erpAge.text}}</span>
          </div>
          <div class="rt-chip clickable" onclick="jumpAlert('emails')">
            <div class="rt-chip-left">
              <span class="rt-dot ${{gmailAge.level}}"></span>
              <div>
                <div class="rt-chip-title">📧 Gmail · Cảnh báo · 6 mục</div>
                <div class="rt-chip-time">${{fmtVNTime(ts.gmail)}}</div>
              </div>
            </div>
            <span class="rt-age ${{gmailAge.level}}">${{gmailAge.text}}</span>
          </div>
          <div class="rt-chip clickable" onclick="switchTab('projects')">
            <div class="rt-chip-left">
              <span class="rt-dot ${{kpiAge.level}}"></span>
              <div>
                <div class="rt-chip-title">📊 KPI & BCT T12</div>
                <div class="rt-chip-time">${{ts.kpiShortLabel}}</div>
              </div>
            </div>
            <span class="rt-age ${{kpiAge.level}}">${{kpiAge.text}}</span>
          </div>
        </div>
      `;
    }}

    function showToast(msg) {{
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.style.display = "block";
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => {{ el.style.display = "none"; }}, 3600);
    }}

    function setSyncBanner(mode, text, elapsedSec) {{
      const el = document.getElementById("syncBanner");
      const txt = document.getElementById("syncBannerText");
      const sec = document.getElementById("syncBannerElapsed");
      if (!el) return;
      el.className = "sync-banner" + (mode ? " active " + mode : "");
      if (text) txt.textContent = text;
      if (sec) sec.textContent = elapsedSec != null ? `${{elapsedSec}}s` : "";
    }}

    function handleUpdateClick() {{
      if (isRemoteSyncing) {{
        showToast("⏳ Đang đồng bộ ERP & Gmail, vui lòng đợi vài giây...");
        return;
      }}
      if (getSavedToken()) {{
        triggerRemoteSyncNow();
      }} else {{
        openUpdateSheet(true);
      }}
    }}

    function openUpdateSheet(autoExpandToken) {{
      const ts = getTimestamps();
      const erpAge = getRelativeAge(ts.erp);
      const gmailAge = getRelativeAge(ts.gmail);
      const hasToken = Boolean(getSavedToken());
      document.getElementById("modalUpdatedInfo").textContent =
        `ERP: ${{fmtVNTime(ts.erp, true)}} (${{erpAge.text}}) · Gmail/BCT: ${{fmtVNTime(ts.gmail, true)}} (${{gmailAge.text}}).`;
      document.getElementById("oneTapSyncBtn").textContent = hasToken
        ? "🚀 Đồng bộ chủ động ERP + Gmail ngay (1 chạm)"
        : "🔑 Cài đặt & Đồng bộ chủ động ERP + Gmail";
      document.getElementById("toggleTokenBtn").textContent = hasToken
        ? "⚙️ Đổi / Xóa mã kết nối 1 chạm (đang hoạt động)"
        : "⚙️ Cài đặt kết nối đồng bộ 1 chạm";
      document.getElementById("ghTokenInput").value = getSavedToken();
      const box = document.getElementById("tokenSetupBox");
      if (autoExpandToken && !hasToken) box.classList.add("open");
      else box.classList.remove("open");
      document.getElementById("updateModal").classList.add("open");
    }}

    function closeUpdateSheet() {{
      document.getElementById("updateModal").classList.remove("open");
    }}

    function toggleTokenSetup() {{
      document.getElementById("tokenSetupBox").classList.toggle("open");
    }}

    function saveSyncToken() {{
      const val = (document.getElementById("ghTokenInput").value || "").trim();
      if (!val || val.length < 20) {{
        showToast("⚠️ Vui lòng dán mã GitHub Token hợp lệ.");
        return;
      }}
      try {{ localStorage.setItem(GH_PAT_KEY, val); }} catch (e) {{}}
      document.getElementById("tokenSetupBox").classList.remove("open");
      renderRealtimeBar();
      showToast("✅ Đã lưu kết nối! Đang bắt đầu đồng bộ ERP + Gmail...");
      triggerRemoteSyncNow();
    }}

    function clearSyncToken() {{
      try {{ localStorage.removeItem(GH_PAT_KEY); }} catch (e) {{}}
      document.getElementById("ghTokenInput").value = "";
      renderRealtimeBar();
      showToast("🗑️ Đã xóa mã kết nối trên máy này.");
    }}

    async function sleepMs(ms) {{
      return new Promise(r => setTimeout(r, ms));
    }}

    async function triggerRemoteSyncNow() {{
      const token = getSavedToken();
      if (!token) {{
        openUpdateSheet(true);
        showToast("🔑 Cần dán mã GitHub Token 1 lần để bật đồng bộ chủ động.");
        return;
      }}
      if (isRemoteSyncing) return;
      closeUpdateSheet();
      isRemoteSyncing = true;

      const btn = document.getElementById("refreshBtn");
      btn.classList.add("spinning");
      btn.textContent = "⏳ Đang đồng bộ...";

      const startMs = Date.now();
      const prevUpdated = DATA.meta && DATA.meta.updated_at;
      const prevGmail = getTimestamps().gmail;
      const timerId = setInterval(() => {{
        const sec = document.getElementById("syncBannerElapsed");
        if (sec) sec.textContent = Math.floor((Date.now() - startMs) / 1000) + "s";
      }}, 1000);

      const headers = {{
        "Accept": "application/vnd.github+json",
        "Authorization": `Bearer ${{token}}`,
        "Content-Type": "application/json"
      }};

      try {{
        setSyncBanner("running", "🚀 Đang gửi lệnh đồng bộ ERP & Gmail lên máy chủ...", 0);
        const dispatchTime = Date.now() - 5000;
        const resp = await fetch(
          `https://api.github.com/repos/${{GH_OWNER}}/${{GH_REPO}}/actions/workflows/${{GH_WORKFLOW}}/dispatches`,
          {{ method: "POST", headers, body: JSON.stringify({{ ref: "main" }}) }}
        );
        if (resp.status === 401 || resp.status === 403) {{
          throw new Error("AUTH_ERROR");
        }}
        if (!resp.ok) {{
          throw new Error("DISPATCH_HTTP_" + resp.status);
        }}

        setSyncBanner("running", "⏳ Đang khởi động tiến trình kéo Alliance ERP & Gmail...", Math.floor((Date.now() - startMs) / 1000));

        // Poll latest workflow run until completed (up to 150s)
        let runConclusion = null;
        for (let i = 0; i < 30; i++) {{
          await sleepMs(5000);
          const rRes = await fetch(
            `https://api.github.com/repos/${{GH_OWNER}}/${{GH_REPO}}/actions/workflows/${{GH_WORKFLOW}}/runs?per_page=1&t=${{Date.now()}}`,
            {{ headers: {{ "Accept": "application/vnd.github+json", "Authorization": `Bearer ${{token}}` }}, cache: "no-store" }}
          );
          if (!rRes.ok) continue;
          const rJson = await rRes.json();
          const run = (rJson.workflow_runs || [])[0];
          if (!run) continue;
          const createdMs = Date.parse(run.created_at || "");
          if (createdMs && createdMs < dispatchTime) continue;

          if (run.status === "queued") {{
            setSyncBanner("running", "⏳ Đang xếp hàng đồng bộ ERP & Gmail...", Math.floor((Date.now() - startMs) / 1000));
          }} else if (run.status === "in_progress") {{
            setSyncBanner("running", "⚙️ Đang lấy dữ liệu mới từ Alliance ERP & Gmail...", Math.floor((Date.now() - startMs) / 1000));
          }} else if (run.status === "completed") {{
            runConclusion = run.conclusion;
            break;
          }}
        }}

        if (runConclusion && runConclusion !== "success") {{
          throw new Error("RUN_FAILED_" + runConclusion);
        }}

        // Wait for GitHub Pages to serve the freshly committed dashboard-data.json (up to 65s)
        setSyncBanner("running", "📦 Đồng bộ xong! Đang chờ xuất bản bản mới lên app...", Math.floor((Date.now() - startMs) / 1000));
        let updated = false;
        for (let j = 0; j < 16; j++) {{
          await sleepMs(4000);
          try {{
            const dRes = await fetch(`./data/dashboard-data.json?t=${{Date.now()}}`, {{ cache: "no-store" }});
            if (!dRes.ok) continue;
            const fresh = await dRes.json();
            const freshGmail = fresh.meta && fresh.meta.timestamps && fresh.meta.timestamps.gmail_compiled_at;
            if ((fresh.meta && fresh.meta.updated_at !== prevUpdated) || freshGmail !== prevGmail) {{
              DATA = fresh;
              lastAutoFetchMs = Date.now();
              renderAll();
              updated = true;
              break;
            }}
          }} catch (e) {{}}
        }}

        if (!updated) {{
          await refreshDataNow(true);
        }}
        const tsNow = getTimestamps();
        setSyncBanner("done", `✅ Đã đồng bộ xong! ERP: ${{fmtVNTime(tsNow.erp)}} · Gmail: ${{fmtVNTime(tsNow.gmail)}}`, Math.floor((Date.now() - startMs) / 1000));
        showToast("✅ Đồng bộ ERP & Gmail hoàn tất!");
        setTimeout(() => setSyncBanner("", "", null), 9000);
      }} catch (err) {{
        const msg = String(err && err.message || err);
        if (msg === "AUTH_ERROR") {{
          setSyncBanner("err", "❌ Mã GitHub Token không hợp lệ hoặc thiếu quyền Actions (Read & Write). Bấm ⚙️ để cập nhật lại.", null);
          openUpdateSheet(true);
        }} else {{
          setSyncBanner("err", `⚠️ Đồng bộ chưa hoàn tất (${{msg}}). Vui lòng thử lại hoặc kiểm tra GitHub Actions.`, null);
        }}
      }} finally {{
        clearInterval(timerId);
        isRemoteSyncing = false;
        btn.classList.remove("spinning");
        btn.textContent = "🔄 Cập nhật";
      }}
    }}

    async function refreshDataNow(silent) {{
      if (!silent) closeUpdateSheet();
      const btn = document.getElementById("refreshBtn");
      if (!silent) {{
        btn.classList.add("spinning");
        btn.textContent = "⏳ Đang tải...";
      }}
      try {{
        const res = await fetch(`./data/dashboard-data.json?t=${{Date.now()}}`, {{ cache: "no-store" }});
        if (!res.ok) throw new Error("HTTP " + res.status);
        const fresh = await res.json();
        const changed = !DATA.meta || fresh.meta.updated_at !== DATA.meta.updated_at ||
          JSON.stringify(fresh.meta.timestamps) !== JSON.stringify(DATA.meta.timestamps);
        DATA = fresh;
        lastAutoFetchMs = Date.now();
        renderAll();
        if (!silent) {{
          showToast("✅ Đã tải bản mới nhất (ERP: " + fmtVNTime(getTimestamps().erp) + " · Gmail: " + fmtVNTime(getTimestamps().gmail) + ")");
        }} else if (changed) {{
          showToast("⚡ Đã tự động cập nhật dữ liệu mới nhất!");
        }}
      }} catch (err) {{
        if (!silent) showToast("⚠️ Không tải được bản mới — đang dùng dữ liệu sẵn có.");
      }} finally {{
        if (!silent) {{
          btn.classList.remove("spinning");
          btn.textContent = "🔄 Cập nhật";
        }}
      }}
    }}

    function renderAll() {{
      const ts = getTimestamps();
      const erpAge = getRelativeAge(ts.erp);
      const gmailAge = getRelativeAge(ts.gmail);

      document.getElementById("updatedMeta").textContent =
        `${{DATA.meta.director}} · ERP: ${{fmtVNTime(ts.erp)}} (${{erpAge.text}})`;

      renderRealtimeBar();

      const k = DATA.kpi_summary;
      const pendingList = DATA.pending_approvals || [];
      const urgentCount = pendingList.filter(a => a.priority === "urgent").length;
      const otCount = pendingList.length - urgentCount;
      const approvalSub = pendingList.length === 0
        ? "Không còn mục tồn đọng"
        : (urgentCount > 0 ? `${{urgentCount}} ĐH khẩn + ${{otCount}} phiếu khác` : `${{otCount}} phiếu OT chờ duyệt`);

      document.getElementById("headerApprovalBtn").textContent = `ERP Duyệt (${{k.pending_approvals_count}})`;
      document.getElementById("tabApprovalBtn").textContent = `✅ Chờ Duyệt (${{k.pending_approvals_count}})`;
      const alerts = DATA.alerts || [];
      document.getElementById("tabAlertBtn").textContent = `🚨 Cảnh Báo (${{alerts.length}})`;
      const emails = DATA.recent_emails || [];
      const emailPill = document.getElementById("emailFilterPill");
      if (emailPill) emailPill.textContent = `📧 Email mới (${{emails.length}})`;

      const kpis = [
        {{ label: "Tổng HĐ 7 Dự án (ERP)", val: k.erp_total_tender_7_projects_b.toFixed(1) + " tỷ", sub: "Chưa tính Westin", stamp: `⚡ ERP: ${{fmtVNTime(ts.erp)}}`, cls: "c-primary" }},
        {{ label: `SLTH T12 (${{ts.slPeriodLabel}})`, val: k.slth_pct + "%", sub: `${{k.slth_actual_b}} / ${{k.slth_plan_b}} tỷ`, stamp: `📊 ${{ts.slSourceLabel}} · tổng hợp ${{fmtVNTime(ts.gmail)}}`, cls: "c-red" }},
        {{ label: `SLNT T12 (${{ts.slPeriodLabel}})`, val: k.slnt_pct + "%", sub: `${{k.slnt_actual_b}} / ${{k.slnt_plan_b}} tỷ`, stamp: `📊 ${{ts.slSourceLabel}} · tổng hợp ${{fmtVNTime(ts.gmail)}}`, cls: "c-amber" }},
        {{ label: "Lương CN (chuẩn ≤12%)", val: k.labor_cost_pct + "%", sub: "Kỳ 11/11–10/12", stamp: `📊 KPI T12 · tổng hợp ${{fmtVNTime(ts.gmail)}}`, cls: k.labor_cost_pct > 12 ? "c-red" : "c-green" }},
        {{ label: "ERP Chờ Duyệt", val: k.pending_approvals_count + " mục", sub: approvalSub, stamp: `⚡ ERP: ${{fmtVNTime(ts.approvals)}} (${{erpAge.text}})`, cls: k.pending_approvals_count > 0 ? "c-amber" : "c-green" }}
      ];
      document.getElementById("kpiStrip").innerHTML = kpis.map(x => `
        <div class="kpi-card">
          <div class="kpi-label">${{x.label}}</div>
          <div class="kpi-val ${{x.cls}}">${{x.val}}</div>
          <div class="kpi-sub">${{x.sub}}</div>
          <div class="kpi-stamp">${{x.stamp}}</div>
        </div>
      `).join("");

      const cntSchedule = alerts.filter(a => a.category === "schedule").length;
      const cntCost = alerts.filter(a => a.category === "cost").length;
      const cntQuality = alerts.filter(a => a.category === "quality").length;
      document.getElementById("alertSummaryBar").innerHTML = `
        <div class="alert-stat schedule" onclick="jumpAlert('schedule')">
          <div><div class="as-title">⏱️ TIẾN ĐỘ</div><div class="as-num c-red">${{cntSchedule}}</div></div>
        </div>
        <div class="alert-stat cost" onclick="jumpAlert('cost')">
          <div><div class="as-title">💰 CHI PHÍ</div><div class="as-num c-amber">${{cntCost}}</div></div>
        </div>
        <div class="alert-stat quality" onclick="jumpAlert('quality')">
          <div><div class="as-title">🛡️ CHẤT LƯỢNG</div><div class="as-num" style="color:var(--purple)">${{cntQuality}}</div></div>
        </div>
      `;

      document.getElementById("alertsFreshness").innerHTML =
        `<span>🕒 Gmail & Cảnh báo tổng hợp lúc <b>${{fmtVNTime(ts.gmail, true)}}</b></span>` +
        `<span class="rt-age ${{gmailAge.level}}">${{gmailAge.text}}</span>`;

      renderAlerts();
      renderProjects();

      const ordersAge = getRelativeAge(ts.orders);
      document.getElementById("ordersFreshness").innerHTML =
        `<span>⚡ Đặt hàng đồng bộ trực tiếp từ Alliance ERP lúc <b>${{fmtVNTime(ts.orders, true)}}</b></span>` +
        `<span class="rt-age ${{ordersAge.level}}">${{ordersAge.text}}</span>`;

      document.getElementById("ordersBody").innerHTML = DATA.recent_orders.map(o => `
        <tr>
          <td>${{o.kind}}</td>
          <td><span class="tag ${{o.status === 'Pending' ? 'tag-pending' : 'tag-released'}}">${{o.status}}</span></td>
          <td><b>${{o.project_short}}</b><br><span style="color:var(--muted);font-size:11px">${{o.project}}</span></td>
          <td>${{o.order_no}}</td>
          <td>${{o.desc}}</td>
          <td style="font-weight:700;white-space:nowrap">${{o.amount_m.toLocaleString('vi-VN')}} tr</td>
          <td style="white-space:nowrap">${{o.date}}</td>
        </tr>
      `).join("");

      const approvalsAge = getRelativeAge(ts.approvals);
      document.getElementById("approvalsFreshness").innerHTML =
        `<span>⚡ Danh sách chờ duyệt đồng bộ từ Alliance ERP lúc <b>${{fmtVNTime(ts.approvals, true)}}</b></span>` +
        `<span class="rt-age ${{approvalsAge.level}}">${{approvalsAge.text}}</span>`;
      document.getElementById("approvalsSummaryMeta").textContent =
        pendingList.length === 0
          ? "Hiện không còn hồ sơ nào chờ GĐDA phê duyệt trên Alliance ERP."
          : `Hiện có ${{pendingList.length}} mục chờ duyệt (${{approvalSub}}) — cập nhật theo ERP lúc ${{fmtVNTime(ts.approvals, true)}}.`;

      document.getElementById("approvalsBody").innerHTML = pendingList.map(a => `
        <tr>
          <td><b>${{a.doc_no}}</b></td>
          <td><span class="tag ${{a.priority === 'urgent' ? 'tag-urgent' : 'tag-pending'}}">${{a.type}}</span></td>
          <td>${{a.title}}</td>
          <td>${{a.sender}}</td>
          <td style="white-space:nowrap">${{a.created}}</td>
        </tr>
      `).join("");

      document.getElementById("reportFreshnessMeta").textContent =
        `⚡ ERP đồng bộ: ${{fmtVNTime(ts.erp, true)}} (${{erpAge.text}}) · 📧 Gmail/BCT 6 mục: ${{fmtVNTime(ts.gmail, true)}} (${{gmailAge.text}}).`;

      document.getElementById("reportContainer").innerHTML = DATA.projects.map((p, idx) => `
        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">${{idx+1}}. ${{p.name}} (${{p.codes.join(", ")}})</div>
              <div class="card-meta">🕒 Tổng hợp 6 mục: ${{fmtVNTime(p.compiled_at || ts.gmail)}} · ⚡ ERP: ${{p.erp.synced_at ? fmtVNTime(p.erp.synced_at) : "Chưa mở mã"}}</div>
            </div>
            <span class="badge ${{p.risk}}">${{p.risk_label}}</span>
          </div>
          <div class="six-grid">
            <div class="six-item"><b>1/ Tiến độ</b>${{p.six_points.progress}} (Hạn: ${{p.handover_deadline}})</div>
            <div class="six-item"><b>2/ SLTH / SLNT</b>${{p.six_points.output}}</div>
            <div class="six-item"><b>3/ Shop & Mẫu</b>${{p.six_points.shop_sample}}</div>
            <div class="six-item"><b>4/ Site & Factory Order</b>${{p.six_points.orders}}</div>
            <div class="six-item"><b>5/ Thu tiền / Phát sinh</b>${{p.six_points.payment_vo}}</div>
            <div class="six-item"><b>6/ Khó khăn vướng mắc</b>${{p.six_points.issues}}</div>
          </div>
        </div>
      `).join("");

      document.getElementById("notesBox").innerHTML =
        `<strong>Ghi chú nguồn dữ liệu (⚡ ERP: ${{fmtVNTime(ts.erp, true)}} · 📧 Gmail/BCT: ${{fmtVNTime(ts.gmail, true)}} · ${{ts.kpiLabel}}):</strong><ul>` +
        DATA.meta.notes.map(n => `<li>${{n}}</li>`).join("") + `</ul>`;
    }}

    function renderAlerts() {{
      const ts = getTimestamps();
      if (currentAlertCat === "emails") {{
        const emails = DATA.recent_emails || [];
        if (!emails.length) {{
          document.getElementById("alertsGrid").innerHTML =
            `<div class="card"><div class="card-meta">Chưa có email dự án nào được đồng bộ gần đây.</div></div>`;
          return;
        }}
        document.getElementById("alertsGrid").innerHTML = emails.map(em => {{
          const age = getRelativeAge(em.date_iso);
          const atts = (em.attachments || []).map(f => `<span class="email-att">📎 ${{f}}</span>`).join("");
          return `
          <div class="email-card ${{em.priority === 'high' ? 'high' : ''}}">
            <div class="email-head">
              <span class="email-tag">${{em.tag || "Email"}}</span>
              <span class="alert-proj">${{em.project_name || "Dự án"}}</span>
            </div>
            <div class="email-subj">${{em.subject}}</div>
            <div class="email-snip">${{em.snippet || ""}}</div>
            ${{atts ? `<div>${{atts}}</div>` : ""}}
            <div class="alert-meta-foot">
              <span>📧 <b>${{em.sender}}</b></span>
              <span>🕒 <b>${{em.date_display || fmtVNTime(em.date_iso)}}</b> (${{age.text}})</span>
            </div>
          </div>`;
        }}).join("");
        return;
      }}
      const alerts = DATA.alerts || [];
      const list = alerts.filter(a => currentAlertCat === "all" || a.category === currentAlertCat);
      document.getElementById("alertsGrid").innerHTML = list.map(a => {{
        const compiledIso = a.compiled_at || ts.gmail;
        const age = getRelativeAge(compiledIso);
        const dlHtml = fmtDeadlineBadge(a.deadline);
        const srcText = a.source ? ` · Nguồn: ${{a.source}}` : "";
        return `
        <div class="alert-card ${{a.severity}}">
          <div class="alert-head">
            <span class="alert-cat cat-${{a.category}}">${{a.category_label}} · ${{a.severity === 'critical' ? 'KHẨN CẤP' : 'CẢNH BÁO'}}</span>
            <span class="alert-proj">${{a.project}}</span>
          </div>
          <div class="alert-title">${{a.title}}</div>
          <div class="alert-detail">${{a.detail}}</div>
          <div class="alert-action">👉 <b>Hành động:</b> ${{a.action}}</div>
          <div class="alert-meta-foot">
            <span>🕒 Tổng hợp: <b>${{fmtVNTime(compiledIso)}}</b> (${{age.text}})${{srcText}}</span>
            ${{dlHtml}}
          </div>
        </div>`;
      }}).join("");
    }}

    function jumpAlert(cat) {{
      switchTab("alerts");
      currentAlertCat = cat;
      document.querySelectorAll("#alertFilters .pill").forEach(b =>
        b.classList.toggle("active", b.dataset.cat === cat)
      );
      renderAlerts();
    }}

    function renderProjects() {{
      const ts = getTimestamps();
      const erpAge = getRelativeAge(ts.erp);
      const gmailAge = getRelativeAge(ts.gmail);
      document.getElementById("constructionOverview").innerHTML = `
        <h2>🏗️ Bảng nhanh Tình trạng Thi công 7 Dự án</h2>
        <div style="font-size:11px;color:var(--muted);margin:-4px 0 9px;display:flex;gap:8px;flex-wrap:wrap;">
          <span>⚡ ERP: <b>${{fmtVNTime(ts.erp)}}</b> (${{erpAge.text}})</span>
          <span>·</span>
          <span>📧 Hiện trường/BCT: <b>${{fmtVNTime(ts.gmail)}}</b> (${{gmailAge.text}})</span>
        </div>
        <div class="const-mini-grid">
          ${{DATA.projects.map(p => {{
            const cs = p.construction_status || {{ status_badge: p.stage, status_level: "blue" }};
            const pct = p.erp.completion_pct != null ? `ERP ${{p.erp.completion_pct}}%` : "Chưa mở mã ERP";
            return `
            <div class="const-mini">
              <div>
                <b>${{p.name}}</b>
                <small>${{pct}} · Hạn: ${{p.handover_deadline}}</small>
              </div>
              <span class="st-pill st-${{cs.status_level}}">${{cs.status_badge}}</span>
            </div>`;
          }}).join("")}}
        </div>
      `;

      const list = DATA.projects.filter(p => currentRisk === "all" || p.risk === currentRisk);
      document.getElementById("projectsGrid").innerHTML = list.map(p => {{
        const cs = p.construction_status || {{ status_badge: p.stage, status_level: "blue", active_zones: p.six_points.progress, site_blockers: p.six_points.issues }};
        const tender = p.erp.tender_value_b != null ? `${{p.erp.tender_value_b.toFixed(2)}} tỷ` : "Chưa mở mã";
        const pct = p.erp.completion_pct != null ? `${{p.erp.completion_pct}}%` : "—";
        const mp = p.manpower_today.workers != null
          ? `${{(p.manpower_today.bch||0)+(p.manpower_today.workers||0)+(p.manpower_today.sub||0)}} ng`
          : "Xem ghi chú";
        const barPct = Math.min(100, Math.max(0, p.erp.completion_pct || 0));
        const erpStampIso = p.erp.synced_at || (p.erp.tender_value_b != null ? ts.erp : null);
        const erpStampText = erpStampIso ? `⚡ ERP: ${{fmtVNTime(erpStampIso)}} (${{getRelativeAge(erpStampIso).text}})` : "⚡ Chưa mở mã ERP";
        const projCompiledIso = p.compiled_at || ts.gmail;
        const projCompiledAge = getRelativeAge(projCompiledIso);
        return `
        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">${{p.name}}</div>
              <div class="card-meta">${{p.codes.join(", ")}} · ${{p.client}} · ${{p.stage}}</div>
            </div>
            <span class="badge ${{p.risk}}">${{p.risk_label}}</span>
          </div>

          <div class="proj-stamp-row">
            <span>${{erpStampText}}</span>
            <span>🕒 BCT/Gmail: ${{fmtVNTime(projCompiledIso)}} (${{projCompiledAge.text}})</span>
          </div>

          <div class="metrics-row">
            <div class="m-item"><span>Giá trị HĐ / ERP</span><strong>${{tender}}</strong></div>
            <div class="m-item"><span>Hoàn thành ERP</span><strong>${{pct}}</strong></div>
            <div class="m-item"><span>Quân số mới nhất</span><strong>${{mp}}</strong></div>
          </div>

          ${{p.erp.completion_pct != null ? `
          <div class="bar-wrap">
            <div class="bar-label"><span>Tiến độ sản lượng ERP</span><span>${{p.erp.output_value_b.toFixed(2)}} / ${{p.erp.tender_value_b.toFixed(2)}} tỷ (${{pct}})</span></div>
            <div class="bar"><div style="width:${{barPct}}%"></div></div>
          </div>` : ""}}

          <div class="const-box">
            <div class="const-head">
              <span class="const-label">🏗️ Tình trạng thi công</span>
              <span class="st-pill st-${{cs.status_level}}">${{cs.status_badge}}</span>
            </div>
            <div><strong>Đang triển khai:</strong> ${{cs.active_zones}}</div>
            <div class="const-blocker"><strong>⚠️ Điểm nghẽn hiện trường:</strong> ${{cs.site_blockers}}</div>
          </div>

          <div class="info-line"><strong>Hạn bàn giao:</strong> ${{p.handover_deadline}}</div>
          <div class="info-line"><strong>Chi phí CN:</strong> ${{p.t12_metrics.labor_pct_detail}}</div>
          <div class="info-line"><strong>Nhân lực:</strong> ${{p.manpower_today.note}}</div>

          <div class="actions-box">
            <strong>Việc GĐDA cần chốt ngay:</strong>
            <ul>${{p.actions.map(a => `<li>${{a}}</li>`).join("")}}</ul>
          </div>

          <details>
            <summary>Xem chi tiết 6 mục kiểm soát (tổng hợp ${{fmtVNTime(projCompiledIso)}})</summary>
            <div class="six-grid">
              <div class="six-item"><b>1. Tiến độ thi công</b>${{p.six_points.progress}}</div>
              <div class="six-item"><b>2. Sản lượng TH / NT</b>${{p.six_points.output}}</div>
              <div class="six-item"><b>3. Shop & Trình mẫu</b>${{p.six_points.shop_sample}}</div>
              <div class="six-item"><b>4. Đặt hàng Factory / Site</b>${{p.six_points.orders}}</div>
              <div class="six-item"><b>5. Thu tiền / Phát sinh</b>${{p.six_points.payment_vo}}</div>
              <div class="six-item"><b>6. Khó khăn vướng mắc</b>${{p.six_points.issues}}</div>
            </div>
          </details>
        </div>`;
      }}).join("");
    }}

    renderAll();

    // Live 1-second Vietnam clock + 30-second relative age refresh
    setInterval(() => {{
      const el = document.getElementById("liveClockVal");
      if (el) el.textContent = fmtNowVN();
    }}, 1000);
    setInterval(() => {{
      renderAll();
    }}, 30000);

    // Automatically fetch latest dashboard-data.json on load and when returning to app (avoids stale PWA cache)
    refreshDataNow(true);
    document.addEventListener("visibilitychange", () => {{
      if (document.visibilityState === "visible" && Date.now() - lastAutoFetchMs > 120000) {{
        refreshDataNow(true);
      }}
    }});

    function switchTab(tab) {{
      document.querySelectorAll(".panel").forEach(el => el.classList.remove("active"));
      document.getElementById("tab-" + tab).classList.add("active");
      document.querySelectorAll("[data-tab]").forEach(btn =>
        btn.classList.toggle("active", btn.dataset.tab === tab)
      );
      window.scrollTo({{ top: 0, behavior: "smooth" }});
    }}
    document.querySelectorAll("[data-tab]").forEach(btn =>
      btn.addEventListener("click", () => switchTab(btn.dataset.tab))
    );
    document.querySelectorAll("#alertFilters .pill").forEach(btn =>
      btn.addEventListener("click", () => {{
        currentAlertCat = btn.dataset.cat;
        document.querySelectorAll("#alertFilters .pill").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        renderAlerts();
      }})
    );
    document.querySelectorAll("#riskFilters .pill").forEach(btn =>
      btn.addEventListener("click", () => {{
        currentRisk = btn.dataset.risk;
        document.querySelectorAll("#riskFilters .pill").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        renderProjects();
      }})
    );

    function copyWeeklyReport() {{
      const ts = getTimestamps();
      const lines = [
        `BÁO CÁO TỔNG HỢP 7 DỰ ÁN — ${{DATA.meta.report_date}}`,
        `Đồng bộ ERP: ${{fmtVNTime(ts.erp, true)}} | Tổng hợp Gmail/BCT: ${{fmtVNTime(ts.gmail, true)}}`,
        ""
      ];
      DATA.projects.forEach((p, i) => {{
        lines.push(`${{i+1}}. ${{p.name}} (${{p.codes.join(", ")}})`);
        lines.push(`  1/ Tiến độ: ${{p.six_points.progress}} | Hạn: ${{p.handover_deadline}}`);
        lines.push(`  2/ SLTH/SLNT: ${{p.six_points.output}}`);
        lines.push(`  3/ Shop & Mẫu: ${{p.six_points.shop_sample}}`);
        lines.push(`  4/ Đặt hàng: ${{p.six_points.orders}}`);
        lines.push(`  5/ Thu tiền/PS: ${{p.six_points.payment_vo}}`);
        lines.push(`  6/ Vướng mắc: ${{p.six_points.issues}}`);
        lines.push("");
      }});
      navigator.clipboard.writeText(lines.join("\\n")).then(() => showToast("📋 Đã copy báo cáo 6 mục kèm mốc thời gian!"));
    }}
  </script>
</body>
</html>
"""


def _fmt_iso_short(iso_str: str) -> str:
    if not iso_str:
        return "—"
    try:
        # Format YYYY-MM-DDTHH:MM:SS+07:00 -> DD/MM HH:MM
        date_part, time_part = iso_str.split("T")
        y, m, d = date_part.split("-")
        hh_mm = time_part[:5]
        return f"{d}/{m} {hh_mm}"
    except Exception:
        return iso_str


def build_email_digest(data: dict) -> str:
    k = data["kpi_summary"]
    ts = data.get("meta", {}).get("timestamps", {})
    erp_time = _fmt_iso_short(ts.get("erp_synced_at", "")) if ts.get("erp_synced_at") else data["meta"]["updated_at"]
    gmail_time = _fmt_iso_short(ts.get("gmail_compiled_at", ""))
    alerts = data.get("alerts", [])
    alert_items = []
    for a in alerts:
        color = "#dc2626" if a["severity"] == "critical" else "#d97706"
        bg = "#fef2f2" if a["severity"] == "critical" else "#fffbeb"
        a_time = _fmt_iso_short(a.get("compiled_at") or ts.get("gmail_compiled_at", ""))
        a_src = f" · {a['source']}" if a.get("source") else ""
        alert_items.append(
            f'<div style="background:{bg};border-left:4px solid {color};padding:8px 10px;margin-bottom:8px;font-size:12px;">'
            f'<b style="color:{color};">[{a["category_label"]}] {a["project"]}:</b> {a["title"]}<br>'
            f'<span style="color:#334155;">👉 {a["action"]}</span><br>'
            f'<span style="color:#64748b;font-size:10.5px;">🕒 Tổng hợp: {a_time}{a_src}</span></div>'
        )
    return f"""<!DOCTYPE html>
<html lang="vi">
<body style="margin:0;padding:0;background:#f3f6fb;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <div style="max-width:680px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;">
    <div style="background:#0284c7;color:#ffffff;padding:18px 20px;">
      <div style="font-size:18px;font-weight:800;">📊 PD Command Dashboard — {data['meta']['report_date']}</div>
      <div style="font-size:12px;color:#e0f2fe;margin-top:4px;">⚡ ERP: {erp_time} · 📧 Gmail/BCT: {gmail_time} ({data['meta']['updated_at']})</div>
    </div>
    <div style="padding:16px 20px;">
      <div style="text-align:center;margin-bottom:16px;">
        <a href="{LIVE_URL}" style="display:inline-block;background:#0284c7;color:#ffffff;text-decoration:none;font-weight:700;font-size:14px;padding:11px 20px;border-radius:10px;">📱 Mở Dashboard trực tuyến trên điện thoại →</a>
      </div>
      <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin-bottom:16px;">
        <tr>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">SLTH / SLNT T12</div>
            <div style="font-size:16px;font-weight:800;color:#dc2626;margin-top:2px;">{k['slth_pct']}% / {k['slnt_pct']}%</div>
          </td>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">LƯƠNG CN (≤12%)</div>
            <div style="font-size:16px;font-weight:800;color:#d97706;margin-top:2px;">{k['labor_cost_pct']}%</div>
          </td>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">ERP CHỜ DUYỆT</div>
            <div style="font-size:16px;font-weight:800;color:#0284c7;margin-top:2px;">{k['pending_approvals_count']} mục</div>
          </td>
        </tr>
      </table>
      <div style="font-size:13px;font-weight:800;color:#0f172a;margin-bottom:8px;">🚨 CẢNH BÁO TIẾN ĐỘ · CHI PHÍ · CHẤT LƯỢNG</div>
      {''.join(alert_items)}
    </div>
  </div>
</body>
</html>
"""


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    APP_OUT.write_text(build_web_app(data), encoding="utf-8")
    EMAIL_OUT.write_text(build_email_digest(data), encoding="utf-8")
    print(f"Built {APP_OUT} ({APP_OUT.stat().st_size} bytes)")
    print(f"Built {EMAIL_OUT} ({EMAIL_OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
