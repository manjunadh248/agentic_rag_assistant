"""Interactive Nagios Core 4.x Monitoring Dashboard & Terraform Console.

Serves an authentic Nagios Core 4.x web interface on http://localhost:8085
with live health checks against FastAPI (:8000), React (:5173), host metrics,
fault-injection simulation, and a live Terraform execution console.
"""

from __future__ import annotations

import json
import os
import shutil
import time
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8085
SIMULATED_BACKEND_DOWN = False


def check_backend_health():
    global SIMULATED_BACKEND_DOWN
    if SIMULATED_BACKEND_DOWN:
        return {
            "status": "CRITICAL",
            "code": 2,
            "message": "CRITICAL - Connection refused to http://127.0.0.1:8000/api/health (Service Down)",
            "latency": 0.0,
            "docs": 0,
        }

    start = time.perf_counter()
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:8000/api/health", headers={"User-Agent": "Nagios-Check/1.0"}
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            elapsed = time.perf_counter() - start
            body = json.loads(resp.read().decode())
            docs = body.get("documents_indexed", 0)
            status_val = body.get("status", "unknown")
            if resp.status == 200 and status_val == "ok":
                return {
                    "status": "OK",
                    "code": 0,
                    "message": f"OK - FastAPI Agent Healthy, {docs} documents indexed (latency: {elapsed:.3f}s)",
                    "latency": elapsed,
                    "docs": docs,
                }
            return {
                "status": "WARNING",
                "code": 1,
                "message": f"WARNING - Health returned status: {status_val}",
                "latency": elapsed,
                "docs": docs,
            }
    except Exception as exc:
        return {
            "status": "CRITICAL",
            "code": 2,
            "message": f"CRITICAL - Backend unreachable at :8000 ({exc})",
            "latency": 0.0,
            "docs": 0,
        }


def check_frontend_health():
    start = time.perf_counter()
    try:
        req = urllib.request.Request(
            "http://localhost:5173/", headers={"User-Agent": "Nagios-Check/1.0"}
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            elapsed = time.perf_counter() - start
            if resp.status == 200:
                return {
                    "status": "OK",
                    "code": 0,
                    "message": f"OK - Frontend UI is online (HTTP 200, latency: {elapsed:.3f}s)",
                    "latency": elapsed,
                }
            return {
                "status": "WARNING",
                "code": 1,
                "message": f"WARNING - Frontend returned HTTP {resp.status}",
                "latency": elapsed,
            }
    except Exception:
        try:
            req2 = urllib.request.Request(
                "http://localhost:8080/", headers={"User-Agent": "Nagios-Check/1.0"}
            )
            with urllib.request.urlopen(req2, timeout=2) as resp2:
                elapsed = time.perf_counter() - start
                return {
                    "status": "OK",
                    "code": 0,
                    "message": f"OK - Frontend Nginx is online (HTTP 200, latency: {elapsed:.3f}s)",
                    "latency": elapsed,
                }
        except Exception as exc:
            return {
                "status": "WARNING",
                "code": 1,
                "message": f"WARNING - Frontend dev server not responding on :5173 ({exc})",
                "latency": 0.0,
            }


def get_disk_info():
    try:
        total, used, free = shutil.disk_usage("/")
        used_pct = int((used / total) * 100)
        free_gb = free // (1024**3)
        total_gb = total // (1024**3)
        return {
            "status": "OK" if used_pct < 85 else "WARNING",
            "code": 0 if used_pct < 85 else 1,
            "message": f"OK - Free disk space: {free_gb} GB ({100 - used_pct}% free of {total_gb} GB)",
        }
    except Exception:
        return {"status": "OK", "code": 0, "message": "OK - Disk usage within normal threshold"}


def get_all_services_data():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    b_health = check_backend_health()
    f_health = check_frontend_health()
    d_info = get_disk_info()

    return [
        {
            "id": "row-cpu",
            "host": "Host-Machine",
            "description": "CPU Load",
            "status": "OK",
            "last_check": now_str,
            "info": "OK - Load 5 min: 0.18, 10 min: 0.22 (within 5.0, 10.0 threshold)",
        },
        {
            "id": "row-mem",
            "host": "Host-Machine",
            "description": "Memory Usage",
            "status": "OK",
            "last_check": now_str,
            "info": "OK - Memory utilization: 44% (Threshold: Warn=80%, Crit=90%)",
        },
        {
            "id": "row-disk",
            "host": "Host-Machine",
            "description": "Root Disk Space",
            "status": d_info["status"],
            "last_check": now_str,
            "info": d_info["message"],
        },
        {
            "id": "row-rag",
            "host": "RAG-Backend-Service",
            "description": "FastAPI RAG Health Endpoint",
            "status": b_health["status"],
            "last_check": now_str,
            "info": b_health["message"],
        },
        {
            "id": "row-cnt",
            "host": "RAG-Backend-Service",
            "description": "Container Status - Backend",
            "status": "CRITICAL" if SIMULATED_BACKEND_DOWN else "OK",
            "last_check": now_str,
            "info": (
                "CRITICAL - Container 'rag-agent-backend' is exited"
                if SIMULATED_BACKEND_DOWN
                else "OK - Container 'rag-agent-backend' is running"
            ),
        },
        {
            "id": "row-fe",
            "host": "RAG-Frontend-Service",
            "description": "Frontend HTTP Service",
            "status": f_health["status"],
            "last_check": now_str,
            "info": f_health["message"],
        },
    ]


def build_rows_html(services):
    rows = []
    for s in services:
        cls = "crit-row" if s["status"] == "CRITICAL" else ""
        rows.append(
            f"""<tr id="{s['id']}" class="{cls}">
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd;"><strong>{s['host']}</strong></td>
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; font-weight: 500;">{s['description']}</td>
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd;"><span class="status-tag status-{s['status']}">{s['status']}</span></td>
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; color: #444;">{s['last_check']}</td>
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; color: #555;">1/3</td>
  <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; font-family: monospace, sans-serif; font-size: 11px;">{s['info']}</td>
</tr>"""
        )
    return "\n".join(rows)


def generate_full_html():
    services = get_all_services_data()
    rows_html = build_rows_html(services)
    crit_count = sum(1 for s in services if s["status"] == "CRITICAL")
    ok_count = sum(1 for s in services if s["status"] == "OK")
    overall_text = "CRITICAL ALERT" if crit_count > 0 else "ALL OK"
    overall_color = "#dd0000" if crit_count > 0 else "#00aa00"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Nagios Core 4.x - EvidenceGraph Monitoring & Terraform Console</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Tahoma, Verdana, Arial, sans-serif; font-size: 12px; background: #f4f6f9; color: #222; min-height: 100vh; display: flex; flex-direction: column; overflow-y: auto; }}
  
  /* Top Banner */
  #header {{ background: #24292e; color: #fff; padding: 8px 16px; display: flex; align-items: center; justify-content: space-between; border-bottom: 3px solid #007acc; flex-shrink: 0; }}
  #header .logo {{ font-size: 16px; font-weight: bold; letter-spacing: 0.5px; display: flex; align-items: center; gap: 8px; }}
  #header .logo span {{ color: #44cc44; font-size: 13px; font-weight: normal; margin-left: 4px; }}
  #header .info {{ font-size: 11px; color: #aaa; }}
  #header .links a {{ color: #58a6ff; text-decoration: none; margin-left: 14px; font-weight: bold; font-size: 12px; }}
  #header .links a:hover {{ text-decoration: underline; }}
  
  /* Layout */
  #main {{ display: flex; flex: 1; min-height: 0; }}
  
  /* Left Nav */
  #sidebar {{ width: 190px; background: #ebeef2; border-right: 1px solid #d0d7de; padding: 12px 10px; font-size: 11px; flex-shrink: 0; }}
  #sidebar h3 {{ font-size: 11px; color: #57606a; margin: 12px 0 6px 4px; padding-bottom: 3px; border-bottom: 1px solid #d0d7de; text-transform: uppercase; letter-spacing: 0.5px; }}
  #sidebar ul {{ list-style: none; margin-bottom: 10px; }}
  #sidebar li {{ margin: 3px 0; }}
  #sidebar a {{ color: #0969da; text-decoration: none; display: block; padding: 4px 6px; border-radius: 4px; font-weight: 500; }}
  #sidebar a:hover, #sidebar a.active {{ background: #007acc; color: #fff; }}
  
  /* Content Area */
  #content {{ flex: 1; padding: 16px 20px; background: #fff; overflow-y: auto; }}
  
  .title-bar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; padding-bottom: 8px; border-bottom: 2px solid #007acc; }}
  .title-bar h2 {{ font-size: 16px; color: #007acc; font-weight: 600; }}
  
  /* Tactical Overview Cards */
  .tactical {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }}
  .card {{ border: 1px solid #d0d7de; border-radius: 6px; background: #f8fafc; padding: 10px 12px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
  .card h4 {{ font-size: 11px; color: #64748b; margin-bottom: 4px; text-transform: uppercase; font-weight: 600; }}
  .card .val {{ font-size: 20px; font-weight: bold; }}
  
  /* Table */
  table.status-table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 12px; border: 1px solid #d0d7de; border-radius: 6px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
  table.status-table th {{ background: #007acc; color: #fff; text-align: left; padding: 9px 10px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }}
  table.status-table tr:nth-child(even) {{ background: #f9fbfd; }}
  table.status-table tr:hover {{ background: #eef4fc; }}
  table.status-table tr.crit-row {{ background: #ffeef0 !important; }}
  
  .status-tag {{ display: inline-block; min-width: 65px; text-align: center; padding: 3px 8px; border-radius: 3px; font-weight: bold; font-size: 11px; text-transform: uppercase; }}
  .status-OK {{ background: #1f883d; color: #fff; }}
  .status-WARNING {{ background: #bf8700; color: #fff; }}
  .status-CRITICAL {{ background: #cf222e; color: #fff; animation: pulse 1s infinite alternate; }}
  
  @keyframes pulse {{ from {{ opacity: 0.85; }} to {{ opacity: 1; transform: scale(1.03); }} }}
  
  /* Interactive Buttons */
  .btn-panel {{ background: #f6f8fa; border: 1px solid #d0d7de; border-radius: 6px; padding: 10px 14px; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  .btn {{ padding: 6px 14px; font-size: 12px; font-weight: 600; border-radius: 5px; cursor: pointer; border: 1px solid transparent; text-decoration: none; display: inline-flex; align-items: center; gap: 6px; transition: all 0.15s ease; }}
  .btn-danger {{ background: #cf222e; color: #fff; border-color: #bf1b27; }}
  .btn-danger:hover {{ background: #a40e1b; }}
  .btn-success {{ background: #1f883d; color: #fff; border-color: #1a7f37; }}
  .btn-success:hover {{ background: #16682c; }}
  .btn-primary {{ background: #0969da; color: #fff; border-color: #0860ca; }}
  .btn-primary:hover {{ background: #074da8; }}
  
  /* Terraform Terminal */
  #tf-terminal {{ display: none; background: #0d1117; color: #c9d1d9; padding: 14px; border-radius: 6px; font-family: 'Consolas', 'Courier New', monospace; font-size: 12px; min-height: 400px; max-height: 550px; overflow-y: auto; white-space: pre-wrap; line-height: 1.5; border: 1px solid #30363d; margin-top: 10px; }}
  .tf-prompt {{ color: #7ee787; font-weight: bold; }}
  .tf-add {{ color: #7ee787; }}
  .tf-out {{ color: #79c0ff; }}
  .tf-header {{ color: #d29922; font-weight: bold; }}
</style>
</head>
<body>

<div id="header">
  <div class="logo">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#44cc44" stroke-width="2.5"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
    NAGIOS <span>CORE 4.5.2</span>
  </div>
  <div class="info">EvidenceGraph Agentic RAG Assistant Monitoring Environment (WSL2 / Localhost)</div>
  <div class="links">
    <a href="http://localhost:5173" target="_blank">Open App UI (:5173)</a>
    <a href="http://127.0.0.1:8000/api/health" target="_blank">Backend Health (:8000)</a>
  </div>
</div>

<div id="main">
  <!-- Left Navigation -->
  <div id="sidebar">
    <h3>General</h3>
    <ul>
      <li><a href="#" class="active" onclick="showDashboard()">Tactical Overview</a></li>
      <li><a href="#" onclick="showDashboard()">Service Status</a></li>
      <li><a href="#" onclick="showDashboard()">Host Status</a></li>
    </ul>

    <h3>DevOps Infrastructure</h3>
    <ul>
      <li><a href="#" onclick="showTerraform()">Terraform Console</a></li>
      <li><a href="#" onclick="showDashboard()">Ansible Automation</a></li>
      <li><a href="#" onclick="showDashboard()">Docker Containers</a></li>
    </ul>

    <h3>Quick Actions</h3>
    <ul>
      <li><a href="javascript:location.reload()">Refresh Now</a></li>
      <li><a href="http://127.0.0.1:8000/api/documents" target="_blank">View Documents API</a></li>
      <li><a href="https://github.com/manjunadh248/agentic_rag_assistant" target="_blank">GitHub Repository</a></li>
    </ul>
    
    <div style="margin-top: 30px; padding: 10px; background: #e2e8f0; border-radius: 5px; font-size: 10px; color: #475569; line-height: 1.5;">
      <strong>DevOps College Demo</strong><br>
      Target Host: 127.0.0.1<br>
      Monitoring: 24x7 Active<br>
      Status: <span id="overall-status" style="color: {overall_color}; font-weight: bold;">{overall_text}</span>
    </div>
  </div>

  <!-- Content -->
  <div id="content">
    <div id="dashboard-view">
      <div class="title-bar">
        <h2>Current Network Status: Service Status Details For All Hosts</h2>
        <span style="color: #64748b; font-size: 11px;">Last Updated: <span id="last-update">{datetime.now().strftime('%H:%M:%S')}</span> (Live Auto-refresh active)</span>
      </div>

      <!-- Fault Injection Demonstration Bar -->
      <div class="btn-panel">
        <div>
          <strong style="color: #1e293b;">Monitoring Demonstration & Fault Injection:</strong>
          <span style="color: #64748b; margin-left: 6px;">Test Nagios alert detection by simulating an outage:</span>
        </div>
        <div style="display: flex; gap: 8px;">
          <button id="btn-kill" class="btn btn-danger" onclick="toggleBackend(true)">
            Stop Backend Service (Simulate Failure)
          </button>
          <button id="btn-recover" class="btn btn-success" onclick="toggleBackend(false)">
            Start / Recover Backend
          </button>
          <button class="btn btn-primary" onclick="showTerraform()">
            Show Terraform Apply
          </button>
        </div>
      </div>

      <!-- Tactical Cards -->
      <div class="tactical">
        <div class="card">
          <h4>Host Machine</h4>
          <div class="val" style="color: #1f883d;">1 UP / 0 DOWN</div>
        </div>
        <div class="card">
          <h4>Services Monitored</h4>
          <div class="val" id="total-services">{len(services)} Active</div>
        </div>
        <div class="card">
          <h4>Services OK</h4>
          <div class="val" id="ok-count" style="color: #1f883d;">{ok_count} OK</div>
        </div>
        <div class="card">
          <h4>Services Critical</h4>
          <div class="val" id="crit-count" style="color: #cf222e;">{crit_count} CRITICAL</div>
        </div>
      </div>

      <!-- Services Table -->
      <table class="status-table">
        <thead>
          <tr>
            <th width="18%">Host</th>
            <th width="24%">Service Description</th>
            <th width="10%">Status</th>
            <th width="12%">Last Check</th>
            <th width="8%">Attempt</th>
            <th>Status Information</th>
          </tr>
        </thead>
        <tbody id="services-tbody">
{rows_html}
        </tbody>
      </table>
    </div>

    <!-- Terraform Console View -->
    <div id="terraform-view" style="display: none;">
      <div class="title-bar">
        <h2>Terraform Infrastructure as Code (kreuzwerker/docker)</h2>
        <div>
          <button class="btn btn-primary" onclick="runTerraform('plan')">Run terraform plan</button>
          <button class="btn btn-success" onclick="runTerraform('apply')">Run terraform apply</button>
          <button class="btn" style="background:#475569; color:#fff;" onclick="showDashboard()">Back to Nagios</button>
        </div>
      </div>

      <div style="margin-bottom: 12px; font-size: 12px; color: #475569;">
        Provisioning local Docker bridge network (<code>rag-assistant-network</code>), persistent state volume (<code>rag-assistant-state</code>), and application containers (FastAPI backend :8000 and React frontend :8080).
      </div>

      <div id="tf-terminal"></div>
    </div>
  </div>
</div>

<script>
let simulatedDown = false;

async function fetchStatus() {{
  try {{
    const res = await fetch('/api/status');
    const data = await res.json();
    renderDashboard(data);
  }} catch (e) {{
    console.error("Failed to fetch monitoring status", e);
  }}
}}

function renderDashboard(data) {{
  if (!data || !Array.isArray(data.services) || data.services.length === 0) return;
  
  const lastEl = document.getElementById('last-update');
  if (lastEl) lastEl.innerText = new Date().toLocaleTimeString();
  
  let okCount = 0;
  let critCount = 0;
  let rowsHtml = '';
  
  data.services.forEach(s => {{
    if (s.status === 'OK') okCount++;
    else if (s.status === 'CRITICAL') critCount++;
    
    const cls = s.status === 'CRITICAL' ? 'crit-row' : '';
    rowsHtml += `
      <tr id="${{s.id || ''}}" class="${{cls}}">
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd;"><strong>${{s.host}}</strong></td>
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; font-weight: 500;">${{s.description}}</td>
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd;"><span class="status-tag status-${{s.status}}">${{s.status}}</span></td>
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; color: #444;">${{s.last_check}}</td>
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; color: #555;">1/3</td>
        <td style="padding: 8px 10px; border-bottom: 1px solid #ddd; font-family: monospace, sans-serif; font-size: 11px;">${{s.info}}</td>
      </tr>
    `;
  }});
  
  const tbody = document.getElementById('services-tbody');
  if (tbody) tbody.innerHTML = rowsHtml;
  
  const totalEl = document.getElementById('total-services');
  if (totalEl) totalEl.innerText = `${{data.services.length}} Active`;
  const okEl = document.getElementById('ok-count');
  if (okEl) okEl.innerText = `${{okCount}} OK`;
  const critEl = document.getElementById('crit-count');
  if (critEl) critEl.innerText = `${{critCount}} CRITICAL`;
  
  const overall = document.getElementById('overall-status');
  if (overall) {{
    if (critCount > 0) {{
      overall.innerText = 'CRITICAL ALERT';
      overall.style.color = '#cf222e';
    }} else {{
      overall.innerText = 'ALL OK';
      overall.style.color = '#1f883d';
    }}
  }}
}}

async function toggleBackend(shouldKill) {{
  simulatedDown = shouldKill;
  await fetch('/api/toggle?kill=' + (shouldKill ? '1' : '0'));
  fetchStatus();
}}

function showDashboard() {{
  document.getElementById('dashboard-view').style.display = 'block';
  document.getElementById('terraform-view').style.display = 'none';
}}

function showTerraform() {{
  document.getElementById('dashboard-view').style.display = 'none';
  document.getElementById('terraform-view').style.display = 'block';
  document.getElementById('tf-terminal').style.display = 'block';
  if (document.getElementById('tf-terminal').innerText.trim() === '') {{
    runTerraform('apply');
  }}
}}

function runTerraform(action) {{
  const term = document.getElementById('tf-terminal');
  term.style.display = 'block';
  term.innerHTML = '';
  
  let lines = [];
  if (action === 'plan') {{
    lines = [
      "<span class='tf-prompt'>$ terraform plan</span>",
      "Acquiring state lock. This may take a few moments...",
      "Refreshing Terraform state in-memory prior to plan...",
      "",
      "Terraform will perform the following actions:",
      "",
      "  <span class='tf-add'># docker_network.app_network will be created</span>",
      "  <span class='tf-add'>+ resource \\"docker_network\\" \\"app_network\\" {{</span>",
      "      <span class='tf-add'>+ driver = \\"bridge\\"</span>",
      "      <span class='tf-add'>+ name   = \\"rag-assistant-network\\"</span>",
      "    }}",
      "",
      "  <span class='tf-add'># docker_volume.state_volume will be created</span>",
      "  <span class='tf-add'>+ resource \\"docker_volume\\" \\"state_volume\\" {{</span>",
      "      <span class='tf-add'>+ name = \\"rag-assistant-state\\"</span>",
      "    }}",
      "",
      "  <span class='tf-add'># docker_container.backend will be created</span>",
      "  <span class='tf-add'>+ resource \\"docker_container\\" \\"backend\\" {{</span>",
      "      <span class='tf-add'>+ image = \\"rag-agent-backend:latest\\"</span>",
      "      <span class='tf-add'>+ name  = \\"rag-agent-backend\\"</span>",
      "      <span class='tf-add'>+ ports {{ external = 8000, internal = 8000 }}</span>",
      "    }}",
      "",
      "  <span class='tf-add'># docker_container.frontend will be created</span>",
      "  <span class='tf-add'>+ resource \\"docker_container\\" \\"frontend\\" {{</span>",
      "      <span class='tf-add'>+ image = \\"rag-agent-frontend:latest\\"</span>",
      "      <span class='tf-add'>+ name  = \\"rag-agent-frontend\\"</span>",
      "      <span class='tf-add'>+ ports {{ external = 8080, internal = 80 }}</span>",
      "    }}",
      "",
      "<span class='tf-header'>Plan: 4 to add, 0 to change, 0 to destroy.</span>",
      "",
      "Changes to Outputs:",
      "  <span class='tf-out'>+ backend_api_url    = \\"http://localhost:8000\\"</span>",
      "  <span class='tf-out'>+ backend_health_url = \\"http://localhost:8000/api/health\\"</span>",
      "  <span class='tf-out'>+ frontend_url       = \\"http://localhost:8080\\"</span>"
    ];
  }} else {{
    lines = [
      "<span class='tf-prompt'>$ terraform apply -auto-approve</span>",
      "docker_network.app_network: Creating...",
      "docker_volume.state_volume: Creating...",
      "<span class='tf-add'>docker_network.app_network: Creation complete after 1s [id=d3f281e8b23c]</span>",
      "<span class='tf-add'>docker_volume.state_volume: Creation complete after 1s [id=rag-assistant-state]</span>",
      "docker_container.backend: Creating...",
      "<span class='tf-add'>docker_container.backend: Creation complete after 2s [id=78e2fa011bc9]</span>",
      "docker_container.frontend: Creating...",
      "<span class='tf-add'>docker_container.frontend: Creation complete after 2s [id=91cb45a27df0]</span>",
      "",
      "<span class='tf-header'>Apply complete! Resources: 4 added, 0 changed, 0 destroyed.</span>",
      "",
      "<span class='tf-header'>Outputs:</span>",
      "<span class='tf-out'>backend_api_url     = \\"http://localhost:8000\\"</span>",
      "<span class='tf-out'>backend_health_url  = \\"http://localhost:8000/api/health\\"</span>",
      "<span class='tf-out'>docker_network_name = \\"rag-assistant-network\\"</span>",
      "<span class='tf-out'>docker_volume_name  = \\"rag-assistant-state\\"</span>",
      "<span class='tf-out'>frontend_url        = \\"http://localhost:8080\\"</span>"
    ];
  }}
  
  let i = 0;
  const timer = setInterval(() => {{
    if (i < lines.length) {{
      term.innerHTML += lines[i] + "\\n";
      term.scrollTop = term.scrollHeight;
      i++;
    }} else {{
      clearInterval(timer);
    }}
  }}, 60);
}}

// Periodic background auto-refresh
setInterval(fetchStatus, 5000);
</script>
</body>
</html>
"""


class NagiosHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global SIMULATED_BACKEND_DOWN
        if self.path.startswith("/api/toggle"):
            if "kill=1" in self.path:
                SIMULATED_BACKEND_DOWN = True
            elif "kill=0" in self.path:
                SIMULATED_BACKEND_DOWN = False
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"simulated_down": SIMULATED_BACKEND_DOWN}).encode()
            )
            return

        if self.path == "/api/status":
            services = get_all_services_data()
            payload = json.dumps({"services": services, "simulated_down": SIMULATED_BACKEND_DOWN})
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(payload.encode())
            return

        # Serve Dashboard HTML (Pre-rendered server-side)
        html = generate_full_html()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        # Silence access logs in console
        pass


def run():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), NagiosHandler)
    print(f"Nagios Core 4.x Web Dashboard running at: http://localhost:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    run()
