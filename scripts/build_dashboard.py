#!/usr/bin/env python3
"""
Build the standalone Mobile + Desktop PD Command Dashboard (index.html)
and the phone-optimized Gmail HTML Digest (email_digest.html) from dashboard-data.json.
"""
import json
from pathlib import Path

BASE_DIR = Path("/Users/maithao/pd-dashboard")
DATA_PATH = BASE_DIR / "data" / "dashboard-data.json"
APP_OUT = BASE_DIR / "index.html"
EMAIL_OUT = BASE_DIR / "email_digest.html"


def build_web_app(data: dict) -> str:
    data_json = json.dumps(data, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="theme-color" content="#0f172a" />
  <link rel="manifest" href="./manifest.json" />
  <link rel="apple-touch-icon" href="./icon.svg" />
  <title>PD Command Dashboard — 7 Dự Án</title>
  <style>
    :root {{
      --bg: #0b1220;
      --surface: #111a2e;
      --surface-2: #17233d;
      --border: #243352;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --primary: #38bdf8;
      --red: #f43f5e;
      --red-bg: rgba(244, 63, 94, 0.14);
      --amber: #f59e0b;
      --amber-bg: rgba(245, 158, 11, 0.14);
      --green: #10b981;
      --green-bg: rgba(16, 185, 129, 0.14);
      --radius: 14px;
    }}
    body.light {{
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-2: #f8fafc;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --primary: #0284c7;
      --red-bg: rgba(244, 63, 94, 0.10);
      --amber-bg: rgba(245, 158, 11, 0.12);
      --green-bg: rgba(16, 185, 129, 0.12);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
      padding-bottom: 76px;
    }}
    .container {{ max-width: 1220px; margin: 0 auto; padding: 14px; }}
    header {{
      position: sticky; top: 0; z-index: 40;
      background: rgba(11, 18, 32, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 12px 14px;
    }}
    body.light header {{ background: rgba(255, 255, 255, 0.94); }}
    .header-inner {{
      max-width: 1220px; margin: 0 auto;
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }}
    .brand h1 {{ font-size: 16px; font-weight: 700; letter-spacing: -0.2px; }}
    .brand p {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
    .header-actions {{ display: flex; gap: 8px; align-items: center; }}
    .btn {{
      border: 1px solid var(--border); background: var(--surface); color: var(--text);
      padding: 7px 11px; border-radius: 10px; font-size: 12px; font-weight: 600;
      cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 5px;
    }}
    .btn-primary {{ background: var(--primary); border-color: var(--primary); color: #0b1220; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 12px 0 16px;
    }}
    @media (min-width: 768px) {{ .kpi-grid {{ grid-template-columns: repeat(5, 1fr); }} }}
    .kpi-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 12px; display: flex; flex-direction: column; gap: 4px;
    }}
    .kpi-label {{ font-size: 11px; color: var(--muted); font-weight: 600; text-transform: uppercase; }}
    .kpi-val {{ font-size: 20px; font-weight: 800; letter-spacing: -0.4px; }}
    .kpi-sub {{ font-size: 11px; color: var(--muted); }}
    .c-red {{ color: var(--red); }}
    .c-amber {{ color: var(--amber); }}
    .c-green {{ color: var(--green); }}
    .c-primary {{ color: var(--primary); }}

    .tabs-desktop {{
      display: none; gap: 8px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 10px;
    }}
    @media (min-width: 768px) {{ .tabs-desktop {{ display: flex; }} }}
    .tab-btn {{
      border: 1px solid var(--border); background: var(--surface); color: var(--muted);
      padding: 8px 14px; border-radius: 10px; font-size: 13px; font-weight: 600; cursor: pointer;
    }}
    .tab-btn.active {{ background: var(--primary); color: #0b1220; border-color: var(--primary); }}

    .bottom-nav {{
      position: fixed; bottom: 0; left: 0; right: 0; z-index: 50;
      background: var(--surface); border-top: 1px solid var(--border);
      display: grid; grid-template-columns: repeat(4, 1fr); padding: 6px 4px env(safe-area-inset-bottom, 6px);
    }}
    @media (min-width: 768px) {{ .bottom-nav {{ display: none; }} body {{ padding-bottom: 24px; }} }}
    .nav-item {{
      border: none; background: transparent; color: var(--muted);
      display: flex; flex-direction: column; align-items: center; gap: 2px;
      font-size: 10px; font-weight: 600; padding: 6px 2px; cursor: pointer;
    }}
    .nav-item.active {{ color: var(--primary); }}
    .nav-icon {{ font-size: 17px; }}

    .filters {{ display: flex; gap: 6px; overflow-x: auto; padding-bottom: 10px; }}
    .pill {{
      border: 1px solid var(--border); background: var(--surface); color: var(--muted);
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 600;
      white-space: nowrap; cursor: pointer;
    }}
    .pill.active {{ background: var(--surface-2); color: var(--text); border-color: var(--primary); }}

    .projects-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
    @media (min-width: 900px) {{ .projects-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 14px; display: flex; flex-direction: column; gap: 10px;
    }}
    .card-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }}
    .card-title {{ font-size: 15px; font-weight: 700; }}
    .card-meta {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
    .badge {{
      padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap;
    }}
    .badge.high {{ background: var(--red-bg); color: var(--red); }}
    .badge.medium {{ background: var(--amber-bg); color: var(--amber); }}
    .badge.low {{ background: var(--green-bg); color: var(--green); }}

    .metrics-row {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
      background: var(--surface-2); padding: 10px; border-radius: 10px;
    }}
    .m-item span {{ display: block; font-size: 10px; color: var(--muted); }}
    .m-item strong {{ font-size: 13px; font-weight: 700; }}

    .bar-wrap {{ margin-top: 2px; }}
    .bar-label {{ display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); margin-bottom: 4px; }}
    .bar {{ height: 7px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }}
    .bar > div {{ height: 100%; border-radius: 999px; background: var(--primary); }}

    .info-line {{ font-size: 12px; color: var(--text); }}
    .info-line strong {{ color: var(--muted); font-weight: 600; }}
    .actions-box {{
      background: var(--surface-2); border-left: 3px solid var(--primary);
      padding: 8px 10px; border-radius: 8px; font-size: 12px;
    }}
    .actions-box ul {{ padding-left: 16px; margin-top: 4px; }}
    .actions-box li {{ margin-bottom: 3px; }}

    details {{ border-top: 1px dashed var(--border); padding-top: 8px; }}
    summary {{ font-size: 12px; font-weight: 600; color: var(--primary); cursor: pointer; }}
    .six-grid {{ display: grid; gap: 6px; margin-top: 8px; font-size: 12px; }}
    .six-item {{ background: var(--surface-2); padding: 8px; border-radius: 8px; }}
    .six-item b {{ color: var(--primary); display: block; font-size: 11px; margin-bottom: 2px; }}

    .table-wrap {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ background: var(--surface-2); color: var(--muted); font-size: 11px; text-transform: uppercase; white-space: nowrap; }}
    .tag {{ display: inline-block; padding: 2px 7px; border-radius: 6px; font-size: 11px; font-weight: 700; }}
    .tag-released {{ background: var(--green-bg); color: var(--green); }}
    .tag-pending {{ background: var(--amber-bg); color: var(--amber); }}
    .tag-urgent {{ background: var(--red-bg); color: var(--red); }}

    .note-banner {{
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: 10px 12px; font-size: 11.5px; color: var(--muted); margin-top: 14px;
    }}
    .note-banner ul {{ padding-left: 16px; margin-top: 4px; }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}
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
        <a class="btn btn-primary" href="https://alliancevn.company/Account/PendingApprovals" target="_blank">ERP Duyệt (14)</a>
        <button class="btn" onclick="document.body.classList.toggle('light')" title="Đổi giao diện Sáng/Tối">🌓</button>
      </div>
    </div>
  </header>

  <div class="container">
    <div class="kpi-grid" id="kpiStrip"></div>

    <div class="tabs-desktop" id="desktopTabs">
      <button class="tab-btn active" data-tab="projects">7 Dự Án</button>
      <button class="tab-btn" data-tab="orders">Đặt Hàng ERP</button>
      <button class="tab-btn" data-tab="approvals">Chờ Duyệt (14)</button>
      <button class="tab-btn" data-tab="report">Báo Cáo 6 Mục</button>
    </div>

    <section id="tab-projects" class="panel active">
      <div class="filters" id="riskFilters">
        <button class="pill active" data-risk="all">Tất cả (7)</button>
        <button class="pill" data-risk="high">🔴 Ưu tiên cao (2)</button>
        <button class="pill" data-risk="medium">🟡 Theo dõi chặt (4)</button>
        <button class="pill" data-risk="low">🟢 Ổn định (1)</button>
      </div>
      <div class="projects-grid" id="projectsGrid"></div>
    </section>

    <section id="tab-orders" class="panel">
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
      <div class="card" style="margin-bottom:12px;">
        <div class="card-head">
          <div>
            <div class="card-title">Danh sách chờ GĐDA phê duyệt trên Alliance ERP</div>
            <div class="card-meta">Ưu tiên xử lý ngay đơn hàng nhà máy DA26041.001.N-DH79 (Sonasea Public) và 13 phiếu OT tồn đọng.</div>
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
            <div class="card-meta">Tổng hợp trực tiếp từ ERP, Gmail & KPI thực tế — không tự dự đoán số liệu.</div>
          </div>
          <button class="btn btn-primary" onclick="copyWeeklyReport()">📋 Copy báo cáo</button>
        </div>
      </div>
      <div id="reportContainer" class="projects-grid"></div>
    </section>

    <div class="note-banner" id="notesBox"></div>
  </div>

  <nav class="bottom-nav" id="mobileTabs">
    <button class="nav-item active" data-tab="projects"><span class="nav-icon">🏗️</span><span>7 Dự án</span></button>
    <button class="nav-item" data-tab="orders"><span class="nav-icon">📦</span><span>Đặt hàng</span></button>
    <button class="nav-item" data-tab="approvals"><span class="nav-icon">✅</span><span>Duyệt (14)</span></button>
    <button class="nav-item" data-tab="report"><span class="nav-icon">📝</span><span>Báo cáo</span></button>
  </nav>

  <script>
    const DATA = {data_json};

    document.getElementById("updatedMeta").textContent =
      `${{DATA.meta.director}} · Cập nhật: ${{DATA.meta.updated_at}}`;

    const k = DATA.kpi_summary;
    const kpis = [
      {{ label: "Tổng HĐ 7 Dự án (ERP)", val: k.erp_total_tender_7_projects_b.toFixed(1) + " tỷ", sub: "Chưa tính Westin", cls: "c-primary" }},
      {{ label: "SLTH T12 (đến 20/12)", val: k.slth_pct + "%", sub: `${{k.slth_actual_b}} / ${{k.slth_plan_b}} tỷ`, cls: "c-red" }},
      {{ label: "SLNT T12 (đến 20/12)", val: k.slnt_pct + "%", sub: `${{k.slnt_actual_b}} / ${{k.slnt_plan_b}} tỷ`, cls: "c-amber" }},
      {{ label: "Lương CN (chuẩn ≤12%)", val: k.labor_cost_pct + "%", sub: "Kỳ 11/11–10/12", cls: k.labor_cost_pct > 12 ? "c-red" : "c-green" }},
      {{ label: "ERP Chờ Duyệt", val: k.pending_approvals_count + " mục", sub: "1 ĐHNM + 13 OT", cls: "c-amber" }}
    ];
    document.getElementById("kpiStrip").innerHTML = kpis.map(x => `
      <div class="kpi-card">
        <div class="kpi-label">${{x.label}}</div>
        <div class="kpi-val ${{x.cls}}">${{x.val}}</div>
        <div class="kpi-sub">${{x.sub}}</div>
      </div>
    `).join("");

    let currentRisk = "all";
    function renderProjects() {{
      const list = DATA.projects.filter(p => currentRisk === "all" || p.risk === currentRisk);
      document.getElementById("projectsGrid").innerHTML = list.map(p => {{
        const tender = p.erp.tender_value_b != null ? `${{p.erp.tender_value_b.toFixed(2)}} tỷ` : "Chưa mở mã";
        const pct = p.erp.completion_pct != null ? `${{p.erp.completion_pct}}%` : "—";
        const mp = p.manpower_today.workers != null
          ? `${{(p.manpower_today.bch||0)+(p.manpower_today.workers||0)+(p.manpower_today.sub||0)}} ng`
          : "Xem ghi chú";
        const barPct = Math.min(100, Math.max(0, p.erp.completion_pct || 0));
        return `
        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">${{p.name}}</div>
              <div class="card-meta">${{p.codes.join(", ")}} · ${{p.client}} · ${{p.stage}}</div>
            </div>
            <span class="badge ${{p.risk}}">${{p.risk_label}}</span>
          </div>

          <div class="metrics-row">
            <div class="m-item"><span>Giá trị HĐ / ERP</span><strong>${{tender}}</strong></div>
            <div class="m-item"><span>Hoàn thành ERP</span><strong>${{pct}}</strong></div>
            <div class="m-item"><span>Quân số 28/12</span><strong>${{mp}}</strong></div>
          </div>

          ${{p.erp.completion_pct != null ? `
          <div class="bar-wrap">
            <div class="bar-label"><span>Tiến độ sản lượng ERP</span><span>${{p.erp.output_value_b.toFixed(2)}} / ${{p.erp.tender_value_b.toFixed(2)}} tỷ (${{pct}})</span></div>
            <div class="bar"><div style="width:${{barPct}}%"></div></div>
          </div>` : ""}}

          <div class="info-line"><strong>Hạn bàn giao:</strong> ${{p.handover_deadline}}</div>
          <div class="info-line"><strong>Chi phí CN:</strong> ${{p.t12_metrics.labor_pct_detail}}</div>
          <div class="info-line"><strong>Nhân lực:</strong> ${{p.manpower_today.note}}</div>

          <div class="actions-box">
            <strong>Việc GĐDA cần chốt ngay:</strong>
            <ul>${{p.actions.map(a => `<li>${{a}}</li>`).join("")}}</ul>
          </div>

          <details>
            <summary>Xem chi tiết 6 mục kiểm soát</summary>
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
    renderProjects();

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

    document.getElementById("approvalsBody").innerHTML = DATA.pending_approvals.map(a => `
      <tr>
        <td><b>${{a.doc_no}}</b></td>
        <td><span class="tag ${{a.priority === 'urgent' ? 'tag-urgent' : 'tag-pending'}}">${{a.type}}</span></td>
        <td>${{a.title}}</td>
        <td>${{a.sender}}</td>
        <td style="white-space:nowrap">${{a.created}}</td>
      </tr>
    `).join("");

    document.getElementById("reportContainer").innerHTML = DATA.projects.map((p, idx) => `
      <div class="card">
        <div class="card-head">
          <div class="card-title">${{idx+1}}. ${{p.name}} (${{p.codes.join(", ")}})</div>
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
      `<strong>Ghi chú nguồn dữ liệu (${{DATA.meta.sources.join(" · ")}}):</strong><ul>` +
      DATA.meta.notes.map(n => `<li>${{n}}</li>`).join("") + `</ul>`;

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
    document.querySelectorAll("#riskFilters .pill").forEach(btn =>
      btn.addEventListener("click", () => {{
        currentRisk = btn.dataset.risk;
        document.querySelectorAll("#riskFilters .pill").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        renderProjects();
      }})
    );

    function copyWeeklyReport() {{
      const lines = [`BÁO CÁO TỔNG HỢP 7 DỰ ÁN — ${{DATA.meta.report_date}}`, ""];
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
      navigator.clipboard.writeText(lines.join("\\n")).then(() => alert("Đã copy báo cáo 6 mục!"));
    }}
  </script>
</body>
</html>
"""


def build_email_digest(data: dict) -> str:
    k = data["kpi_summary"]
    rows = []
    badge_styles = {
        "high": "background:#ffe4e6;color:#be123c;",
        "medium": "background:#fef3c7;color:#b45309;",
        "low": "background:#d1fae5;color:#047857;",
    }
    for p in data["projects"]:
        tender = f"{p['erp']['tender_value_b']:.1f} tỷ" if p["erp"]["tender_value_b"] is not None else "Chưa mở mã"
        pct = f"{p['erp']['completion_pct']}%" if p["erp"]["completion_pct"] is not None else "—"
        bstyle = badge_styles.get(p["risk"], "")
        rows.append(f"""
        <tr>
          <td style="padding:10px;border-bottom:1px solid #e2e8f0;vertical-align:top;">
            <div style="font-weight:700;color:#0f172a;font-size:13px;">{p['name']}</div>
            <div style="font-size:11px;color:#64748b;margin-top:2px;">{', '.join(p['codes'])} · Hạn: {p['handover_deadline']}</div>
            <span style="display:inline-block;margin-top:4px;padding:2px 8px;border-radius:999px;font-size:10px;font-weight:700;{bstyle}">{p['risk_label']}</span>
          </td>
          <td style="padding:10px;border-bottom:1px solid #e2e8f0;vertical-align:top;font-size:12px;white-space:nowrap;">
            <b>{tender}</b><br><span style="color:#0284c7;">ERP: {pct}</span>
          </td>
          <td style="padding:10px;border-bottom:1px solid #e2e8f0;vertical-align:top;font-size:12px;color:#334155;">
            <b>Việc gấp:</b> {p['actions'][0]}<br>
            <span style="color:#64748b;font-size:11px;">CN: {p['t12_metrics']['labor_pct_detail']}</span>
          </td>
        </tr>""")

    return f"""<!DOCTYPE html>
<html lang="vi">
<body style="margin:0;padding:0;background:#f1f5f9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <div style="max-width:680px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;">
    <div style="background:#0f172a;color:#ffffff;padding:18px 20px;">
      <div style="font-size:18px;font-weight:800;">📊 PD Command Dashboard — {data['meta']['report_date']}</div>
      <div style="font-size:12px;color:#94a3b8;margin-top:4px;">Tổng hợp tự động từ ERP Alliance · Gmail · KPI ({data['meta']['updated_at']})</div>
    </div>

    <div style="padding:16px 20px;">
      <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin-bottom:16px;">
        <tr>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">SLTH / SLNT T12</div>
            <div style="font-size:16px;font-weight:800;color:#be123c;margin-top:2px;">{k['slth_pct']}% / {k['slnt_pct']}%</div>
          </td>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">LƯƠNG CN (≤12%)</div>
            <div style="font-size:16px;font-weight:800;color:#b45309;margin-top:2px;">{k['labor_cost_pct']}%</div>
          </td>
          <td width="33%" style="padding:8px;background:#f8fafc;border:1px solid #e2e8f0;text-align:center;">
            <div style="font-size:10px;color:#64748b;font-weight:700;">ERP CHỜ DUYỆT</div>
            <div style="font-size:16px;font-weight:800;color:#0284c7;margin-top:2px;">{k['pending_approvals_count']} mục</div>
          </td>
        </tr>
      </table>

      <div style="background:#fff1f2;border-left:4px solid #e11d48;padding:10px 12px;margin-bottom:16px;font-size:12px;color:#881337;">
        <b>⚡ Cần xử lý ngay trên ERP:</b> 01 Đơn hàng Nhà máy chờ duyệt <b>DA26041.001.N-DH79</b> (Sonasea Public) + <b>13 phiếu OT</b>.
        <a href="https://alliancevn.company/Account/PendingApprovals" style="color:#0284c7;font-weight:700;">Mở ERP duyệt ngay →</a>
      </div>

      <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;border:1px solid #e2e8f0;">
        <thead>
          <tr style="background:#f8fafc;">
            <th style="padding:8px 10px;text-align:left;font-size:11px;color:#475569;border-bottom:1px solid #e2e8f0;">Dự án</th>
            <th style="padding:8px 10px;text-align:left;font-size:11px;color:#475569;border-bottom:1px solid #e2e8f0;">ERP</th>
            <th style="padding:8px 10px;text-align:left;font-size:11px;color:#475569;border-bottom:1px solid #e2e8f0;">Trọng tâm điều hành</th>
          </tr>
        </thead>
        <tbody>
          {''.join(rows)}
        </tbody>
      </table>

      <div style="margin-top:16px;padding:12px;background:#f8fafc;border:1px solid #e2e8f0;font-size:11px;color:#475569;">
        <b>📎 Đính kèm:</b> File <code>index.html</code> (PD Command Dashboard đầy đủ, mở trực tiếp trên điện thoại hoặc máy tính để xem 4 tab: 7 Dự án, Đặt hàng ERP, 14 mục chờ duyệt, Báo cáo 6 mục).<br>
        <b>Ghi chú:</b> Hạn bàn giao Sailing đã cập nhật <b>Giữa tháng 03/2027</b>; các biên bản phạt tạm ghi nhận tính sau.
      </div>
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
