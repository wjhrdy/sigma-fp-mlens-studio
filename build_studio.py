#!/usr/bin/env python3
"""Build self-contained index.html for M-Lens Studio.

Embeds:
- lens_db.json (173 M-mount lenses + Leica 6-bit codes)
- assets/Leica_6bit_V5C4.stl (gzip + base64, CC BY-NC-SA 4.0 by yukosteel)
"""
import base64
import gzip
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
STL_SRC = HERE / "assets" / "Leica_6bit_V5C4.stl"
DB_SRC = HERE / "lens_db.json"
DEFAULT_OUT = HERE / "index.html"

STARTER_KIT = [
    {"code": 47, "make": "Thypoch",        "model": "Thypoch Simera 21mm F1.4 ASPH.",       "focal": "21.0", "fnum": "1.4"},
    {"code": 51, "make": "Voigtlander",    "model": "Voigtlander Color-Skopar 21mm F4",     "focal": "21.0", "fnum": "4.0"},
    {"code": 28, "make": "Thypoch",        "model": "Thypoch Simera 28mm F1.4 ASPH.",       "focal": "28.0", "fnum": "1.4"},
    {"code": 26, "make": "Voigtlander",    "model": "Voigtlander APO-Lanthar 28mm F2",      "focal": "28.0", "fnum": "2.0"},
    {"code": 29, "make": "Voigtlander",    "model": "Voigtlander Nokton Classic 35mm F1.4", "focal": "35.0", "fnum": "1.4"},
    {"code": 30, "make": "Voigtlander",    "model": "Voigtlander APO-Lanthar 35mm F2",      "focal": "35.0", "fnum": "2.0"},
    {"code": 6,  "make": "Mandler",        "model": "Mandler 35mm F2 7-Element",            "focal": "35.0", "fnum": "2.0"},
    {"code": 43, "make": "Voigtlander",    "model": "Voigtlander Color-Skopar 35mm F2.5",   "focal": "35.0", "fnum": "2.5"},
    {"code": 5,  "make": "Voigtlander",    "model": "Voigtlander Nokton Classic 40mm F1.4", "focal": "40.0", "fnum": "1.4"},
    {"code": 31, "make": "7Artisans",      "model": "7Artisans 50mm F1.1",                  "focal": "50.0", "fnum": "1.1"},
    {"code": 32, "make": "Voigtlander",    "model": "Voigtlander Nokton 50mm F1.5 II M.C",  "focal": "50.0", "fnum": "1.5"},
    {"code": 41, "make": "Voigtlander",    "model": "Voigtlander APO-Lanthar 50mm F2",      "focal": "50.0", "fnum": "2.0"},
    {"code": 33, "make": "Light Lens Lab", "model": "Light Lens Lab 50mm F2 Elcan",         "focal": "50.0", "fnum": "2.0"},
    {"code": 34, "make": "Voigtlander",    "model": "Voigtlander Heliar 50mm F3.5",         "focal": "50.0", "fnum": "3.5"},
    {"code": 35, "make": "Thypoch",        "model": "Thypoch Simera 75mm F1.4 ASPH.",       "focal": "75.0", "fnum": "1.4"},
]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>M-Lens Studio — 6-Bit Coding &amp; MLENS.TXT Builder (SIGMA fp)</title>
<style>
  :root {
    --bg: #0f1115;
    --panel: #171a21;
    --panel-2: #1f242e;
    --border: #2c3342;
    --text: #e8ecf3;
    --muted: #8f99ad;
    --accent: #e0483e;
    --accent-soft: rgba(224, 72, 62, 0.16);
    --green: #38c172;
    --green-soft: rgba(56, 193, 114, 0.15);
    --amber: #f0b429;
    --blue: #5aa9ff;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif;
    line-height: 1.45;
  }
  .app {
    display: grid;
    grid-template-columns: 360px 1fr;
    min-height: 100vh;
  }
  @media (max-width: 960px) {
    .app { grid-template-columns: 1fr; }
    .sidebar { position: static !important; height: auto !important; border-right: none; border-bottom: 1px solid var(--border); }
  }

  /* Sidebar */
  .sidebar {
    background: var(--panel);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    height: 100vh;
    position: sticky;
    top: 0;
  }
  .side-head {
    padding: 16px 16px 12px;
    border-bottom: 1px solid var(--border);
  }
  .side-head h1 {
    margin: 0 0 3px;
    font-size: 16px;
    font-weight: 750;
    letter-spacing: -0.01em;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .red-dot-badge {
    width: 10px; height: 10px; border-radius: 50%;
    background: var(--accent);
    display: inline-block;
    box-shadow: 0 0 8px rgba(224, 72, 62, 0.7);
  }
  .side-sub { color: var(--muted); font-size: 12px; }
  .side-actions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-top: 10px;
  }
  .progress-wrap { margin-top: 10px; }
  .progress-meta {
    display: flex; justify-content: space-between;
    font-size: 11.5px; color: var(--muted); margin-bottom: 5px;
  }
  .progress-bar { height: 5px; background: var(--panel-2); border-radius: 99px; overflow: hidden; }
  .progress-fill { height: 100%; background: var(--green); width: 0%; transition: width 0.25s ease; }

  .conflict-banner {
    margin: 8px 10px 0;
    padding: 8px 10px;
    border-radius: 8px;
    background: var(--accent-soft);
    border: 1px solid var(--accent);
    color: #ffb8b3;
    font-size: 12px;
    display: none;
  }
  .conflict-banner.show { display: block; }

  .lens-list {
    overflow-y: auto;
    padding: 8px;
    flex: 1;
  }
  .empty-kit {
    text-align: center;
    padding: 28px 16px;
    color: var(--muted);
    font-size: 13px;
  }
  .lens-item {
    display: grid;
    grid-template-columns: 22px 1fr auto;
    align-items: center;
    gap: 9px;
    padding: 9px 10px;
    border-radius: 8px;
    cursor: pointer;
    border: 1px solid transparent;
    transition: background 0.12s, border-color 0.12s;
    margin-bottom: 4px;
  }
  .lens-item:hover { background: var(--panel-2); }
  .lens-item.active { background: var(--panel-2); border-color: var(--accent); }
  .lens-item.conflict { border-color: rgba(224, 72, 62, 0.7); background: rgba(224, 72, 62, 0.08); }
  .lens-item.done .lens-name { color: var(--muted); text-decoration: line-through; }
  .item-check {
    width: 19px; height: 19px;
    border-radius: 5px;
    border: 1.5px solid var(--border);
    display: flex; align-items: center; justify-content: center;
    font-size: 11px; font-weight: 700;
    color: transparent;
  }
  .lens-item.done .item-check {
    background: var(--green); border-color: var(--green); color: #09140d;
  }
  .lens-name {
    font-size: 12.5px; font-weight: 600;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .lens-meta { font-size: 11px; color: var(--muted); margin-top: 1px; }
  .mini-dots { display: flex; gap: 2px; align-items: center; }
  .mini-dot { width: 6.5px; height: 9.5px; border-radius: 1.5px; border: 1px solid #596378; }
  .mini-dot.b1 { background: #0a0b0e; border-color: #9aa5bc; }
  .mini-dot.b0 { background: #d2d8e4; border-color: #8f99ad; }

  .side-foot {
    padding: 10px 12px 12px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: #13161c;
  }
  .foot-row { display: flex; gap: 6px; }
  .stl-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 11px;
    color: var(--muted);
  }
  .stl-card-top {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    margin-bottom: 4px;
  }
  .stl-card a { color: var(--blue); text-decoration: none; }
  .stl-card a:hover { text-decoration: underline; }

  /* Buttons */
  button {
    font: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 7px 12px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--panel-2);
    color: var(--text);
    cursor: pointer;
    transition: background 0.12s, border-color 0.12s;
  }
  button:hover { background: #29303e; border-color: #465066; }
  button.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  button.primary:hover { background: #c93b32; }
  button.done-btn { background: var(--green-soft); border-color: var(--green); color: var(--green); }
  button.done-btn.is-done { background: var(--green); color: #07140c; }
  button.danger { color: #ff8f87; border-color: rgba(224,72,62,0.45); background: transparent; }
  button.danger:hover { background: var(--accent-soft); border-color: var(--accent); }
  button.small { padding: 5px 9px; font-size: 11.5px; }

  /* Main stage */
  .main {
    padding: 22px 28px 44px;
    max-width: 1060px;
    margin: 0 auto;
    width: 100%;
  }
  .topbar {
    display: flex; flex-wrap: wrap; align-items: center;
    justify-content: space-between; gap: 10px; margin-bottom: 16px;
  }
  .step-pill {
    font-size: 12px; font-weight: 600; color: var(--muted);
    background: var(--panel); border: 1px solid var(--border);
    padding: 5px 11px; border-radius: 99px;
  }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }

  .hero-title { margin: 0 0 4px; font-size: 25px; font-weight: 750; letter-spacing: -0.02em; }
  .hero-sub {
    color: var(--muted); font-size: 13.5px; margin-bottom: 18px;
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
  }
  .tag {
    display: inline-flex; align-items: center; gap: 5px;
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 6px; padding: 2px 8px; font-size: 12px;
    color: var(--text); font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .tag.proven { border-color: rgba(56,193,114,0.5); color: var(--green); }
  .tag.extended { border-color: rgba(240,180,41,0.55); color: var(--amber); }
  .tag.dup { border-color: var(--accent); background: var(--accent-soft); color: #ffb8b3; }

  /* 6-bit strip */
  .strip-card {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 14px; padding: 15px 18px; margin-bottom: 18px;
  }
  .strip-header {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 11px; flex-wrap: wrap; gap: 8px;
  }
  .strip-dir { font-size: 12.5px; font-weight: 600; color: var(--amber); }
  .bit-strip { display: grid; grid-template-columns: repeat(6, 1fr); gap: 9px; }
  .bit-box {
    border-radius: 10px; padding: 11px 6px; text-align: center;
    border: 2px solid var(--border);
    display: flex; flex-direction: column; align-items: center; gap: 3px;
  }
  .bit-box.mark-black { background: #0a0b0e; border-color: var(--accent); }
  .bit-box.mark-bare { background: linear-gradient(145deg, #cfd6e2, #9aa4b6); border-color: #7c879b; color: #151922; }
  .bit-box.mark-white { background: #f8fafc; border-color: #cbd5e1; color: #0f172a; }
  .bit-pos { font-size: 10.5px; font-weight: 700; opacity: 0.8; text-transform: uppercase; }
  .bit-val { font-size: 22px; font-weight: 800; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; line-height: 1.1; }
  .bit-action { font-size: 10.5px; font-weight: 700; padding: 2px 6px; border-radius: 4px; }
  .mark-black .bit-action { background: var(--accent); color: #fff; }
  .mark-bare .bit-action { background: rgba(15, 17, 21, 0.14); color: #151922; }
  .mark-white .bit-action { background: #e2e8f0; color: #0f172a; }

  /* Diagram + info */
  .stage-grid {
    display: grid; grid-template-columns: minmax(320px, 460px) 1fr;
    gap: 18px; align-items: start;
  }
  @media (max-width: 1120px) { .stage-grid { grid-template-columns: 1fr; } }
  .diagram-card {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 14px; padding: 14px;
    display: flex; flex-direction: column; align-items: center;
  }
  .diagram-toggles {
    display: flex; flex-wrap: wrap; gap: 6px; width: 100%;
    justify-content: center; margin-bottom: 8px;
  }
  .toggle-group {
    display: inline-flex; background: var(--bg);
    border: 1px solid var(--border); border-radius: 8px; padding: 2px;
  }
  .toggle-group button {
    border: none; background: transparent; padding: 5px 9px;
    font-size: 11px; border-radius: 6px; color: var(--muted);
  }
  .toggle-group button.active { background: var(--panel-2); color: var(--text); }
  .svg-wrap { width: 100%; max-width: 430px; aspect-ratio: 568 / 478; }
  .diagram-caption { margin-top: 6px; font-size: 11.5px; color: var(--muted); text-align: center; }

  .info-stack { display: flex; flex-direction: column; gap: 13px; }
  .card {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 13px 15px;
  }
  .card h3 {
    margin: 0 0 9px; font-size: 12px; text-transform: uppercase;
    letter-spacing: 0.06em; color: var(--muted);
    display: flex; align-items: center; justify-content: space-between;
  }
  .kv { display: grid; grid-template-columns: 115px 1fr; gap: 5px 10px; font-size: 12.5px; }
  .kv .k { color: var(--muted); }
  .kv .v { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; word-break: break-word; }

  .checklist { margin: 0; padding-left: 18px; font-size: 12.5px; color: #cdd5e3; }
  .checklist li { margin-bottom: 5px; }
  .tip-box {
    background: rgba(240, 180, 41, 0.1); border: 1px solid rgba(240, 180, 41, 0.35);
    border-radius: 10px; padding: 10px 12px; font-size: 12px; color: #f6d58e;
  }
  .tip-box strong { color: #fde6ad; }

  .edit-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 6px; }
  label.field { display: flex; flex-direction: column; gap: 3px; font-size: 11.5px; color: var(--muted); }
  input[type="text"], input[type="number"], select, textarea {
    background: var(--bg); border: 1px solid var(--border); border-radius: 6px;
    padding: 6px 8px; color: var(--text); font-size: 12.5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    width: 100%;
  }
  input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); }
  .kbd {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px;
    background: var(--panel-2); border: 1px solid var(--border);
    padding: 1px 5px; border-radius: 4px; color: var(--muted);
  }

  /* Modals */
  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(0, 0, 0, 0.72);
    display: none; align-items: center; justify-content: center;
    padding: 20px; z-index: 100;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 14px; width: 100%; max-width: 760px; max-height: 86vh;
    display: flex; flex-direction: column; overflow: hidden;
    box-shadow: 0 24px 60px rgba(0,0,0,0.6);
  }
  .modal-head {
    padding: 14px 18px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
  }
  .modal-head h2 { margin: 0; font-size: 16px; }
  .modal-body { padding: 14px 18px; overflow-y: auto; flex: 1; }
  .modal-foot {
    padding: 12px 18px; border-top: 1px solid var(--border);
    display: flex; justify-content: flex-end; gap: 8px;
  }
  .brand-pills { display: flex; flex-wrap: wrap; gap: 5px; margin: 10px 0; }
  .pill {
    padding: 4px 9px; font-size: 11.5px; border-radius: 99px;
    border: 1px solid var(--border); background: var(--bg); color: var(--muted); cursor: pointer;
  }
  .pill.active { background: var(--accent); border-color: var(--accent); color: #fff; }
  .db-list { display: flex; flex-direction: column; gap: 5px; margin-top: 8px; }
  .db-row {
    display: grid; grid-template-columns: 1fr auto; gap: 10px; align-items: center;
    padding: 8px 11px; border-radius: 8px; background: var(--bg); border: 1px solid var(--border);
  }
  .db-row-title { font-size: 13px; font-weight: 600; }
  .db-row-sub { font-size: 11.5px; color: var(--muted); }

  .drop-overlay {
    position: fixed; inset: 0; background: rgba(224, 72, 62, 0.16);
    border: 3px dashed var(--accent);
    display: none; align-items: center; justify-content: center;
    font-size: 22px; font-weight: 700; color: #fff; z-index: 200;
    pointer-events: none;
  }
  .drop-overlay.show { display: flex; }

  .empty-stage {
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 44px 28px; text-align: center; margin-top: 24px;
  }
</style>
</head>
<body>
<div class="drop-overlay" id="dropOverlay">Drop MLENS.TXT here to import</div>
<div class="app">
  <aside class="sidebar">
    <div class="side-head">
      <h1><span class="red-dot-badge"></span>M-Lens Studio</h1>
      <div class="side-sub" id="dbCountLabel">SIGMA fp + Leica M-Adapter L · MLENS.TXT Builder</div>
      <div class="side-actions">
        <button class="primary" id="btnOpenAdd">+ Add Lens</button>
        <button id="btnOpenImport">Import MLENS.TXT</button>
      </div>
      <div class="progress-wrap">
        <div class="progress-meta">
          <span id="progText">0 of 0 stamped</span>
          <span id="progPct">0%</span>
        </div>
        <div class="progress-bar"><div class="progress-fill" id="progFill"></div></div>
      </div>
    </div>

    <div class="conflict-banner" id="conflictBanner"></div>
    <div class="lens-list" id="lensList"></div>

    <div class="side-foot">
      <div class="foot-row">
        <button class="primary" style="flex:1" id="btnDownloadTxt">Download MLENS.TXT</button>
        <button class="small" id="btnKitMenu" title="Load starter kit or start empty">Kit ▾</button>
      </div>
      <div class="stl-card">
        <div class="stl-card-top">
          <strong>3D-Printed 6-Bit Guide (V5C4)</strong>
          <button class="small" id="btnDownloadStl">Download STL</button>
        </div>
        <div>
          Model by <a href="https://www.printables.com/model/911935-leica-m-lens-6bit-coding-m-mount-frame-template-wi" target="_blank" rel="noopener">yukosteel (Printables #911935)</a> ·
          Licensed <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a> (non-commercial, attribution, share-alike).
        </div>
      </div>
    </div>
  </aside>

  <main class="main" id="mainArea"></main>
</div>

<!-- Add Lens Modal (Database + Custom) -->
<div class="modal-backdrop" id="addModal">
  <div class="modal">
    <div class="modal-head">
      <h2>Add M-Mount Lens</h2>
      <div style="display:flex; gap:6px; align-items:center;">
        <div class="toggle-group">
          <button id="tabDb" class="active">Lens Database</button>
          <button id="tabCustom">Custom Lens</button>
        </div>
        <button class="small" id="btnCloseAdd">✕</button>
      </div>
    </div>
    <div class="modal-body" id="addModalBody">
      <div id="paneDb">
        <div style="display:grid; grid-template-columns: 1fr 120px; gap:8px;">
          <input type="text" id="dbSearch" placeholder="Search 160+ M-mount lenses (e.g. Nokton, Biogon, Simera, 35mm)...">
          <select id="dbFocalFilter">
            <option value="">All focals</option>
            <option value="wide">≤ 24mm</option>
            <option value="28">28mm</option>
            <option value="35">35mm</option>
            <option value="40">40mm</option>
            <option value="50">50mm</option>
            <option value="tele">≥ 73mm</option>
          </select>
        </div>
        <div class="brand-pills" id="brandPills"></div>
        <div style="font-size:11.5px; color:var(--muted);" id="dbMatchMeta"></div>
        <div class="db-list" id="dbList"></div>
      </div>

      <div id="paneCustom" style="display:none;">
        <p style="margin-top:0; font-size:13px; color:var(--muted);">
          Add any lens not in the database. An unused Leica 6-bit code closest to your focal length &amp; aperture will be assigned automatically.
        </p>
        <div class="edit-grid">
          <label class="field">Lens Make (≤20 ASCII, no commas)
            <input type="text" id="cMake" maxlength="20" placeholder="e.g. Voigtlander">
          </label>
          <label class="field">6-Bit Code (blank = auto-pick)
            <input type="number" id="cCode" min="1" max="63" placeholder="Auto">
          </label>
        </div>
        <div class="edit-grid" style="grid-template-columns:1fr; margin-top:8px;">
          <label class="field">Lens Model (≤60 ASCII — shown in Lightroom)
            <input type="text" id="cModel" maxlength="60" placeholder="e.g. Voigtlander Ultron 28mm F2 II">
          </label>
        </div>
        <div class="edit-grid" style="margin-top:8px;">
          <label class="field">Focal Length (mm)
            <input type="text" id="cFocal" placeholder="e.g. 28.0">
          </label>
          <label class="field">Widest Aperture (f/)
            <input type="text" id="cFnum" placeholder="e.g. 2.0">
          </label>
        </div>
        <div style="margin-top:14px;">
          <button class="primary" id="btnAddCustomSubmit">Add Custom Lens to Kit</button>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- Import MLENS.TXT Modal -->
<div class="modal-backdrop" id="importModal">
  <div class="modal" style="max-width:620px;">
    <div class="modal-head">
      <h2>Import MLENS.TXT</h2>
      <button class="small" id="btnCloseImport">✕</button>
    </div>
    <div class="modal-body">
      <div style="display:flex; gap:10px; align-items:center; margin-bottom:10px;">
        <input type="file" id="importFile" accept=".txt,.csv,text/plain" style="flex:1;">
      </div>
      <label class="field">Or paste MLENS.TXT contents directly:
        <textarea id="importText" rows="10" placeholder="# code, make, model, focal_mm, max_fnum&#10;26, Voigtlander, Voigtlander APO-Lanthar 28mm F2, 28.0, 2.0"></textarea>
      </label>
      <div id="importPreview" style="margin-top:8px; font-size:12px; color:var(--muted);"></div>
    </div>
    <div class="modal-foot">
      <button id="btnImportMerge">Merge into Current Kit</button>
      <button class="primary" id="btnImportReplace">Replace Current Kit</button>
    </div>
  </div>
</div>

<!-- Kit Menu Modal -->
<div class="modal-backdrop" id="kitModal">
  <div class="modal" style="max-width:440px;">
    <div class="modal-head">
      <h2>Kit Options</h2>
      <button class="small" id="btnCloseKit">✕</button>
    </div>
    <div class="modal-body" style="display:flex; flex-direction:column; gap:10px;">
      <button id="btnLoadStarter">Load 15-Lens Starter Kit (resets kit)</button>
      <button id="btnStartEmpty">Start with Empty Kit</button>
      <button class="danger" id="btnClearChecks">Clear All Stamped Checkmarks</button>
    </div>
  </div>
</div>

<script>
const LENS_DB = __LENS_DB_JSON__;
const STARTER_KIT = __STARTER_KIT_JSON__;
const STL_GZIP_B64 = "__STL_GZIP_B64__";

const LEICA_BY_CODE = new Map(LENS_DB.leica_codes.map(c => [c.code, c]));
const PROVEN36_CODES = LENS_DB.leica_codes.filter(c => c.proven36);
const STORAGE_KEY = "fp_mlens_studio_v1";
const MLENS_MAX_BYTES = 8188;
const RE_UINT = /^\d+$/;
const RE_DEC = /^\d+(?:\.\d+)?$/;

function sanitizeAsciiField(str, maxLen) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/,/g, " ")
    .replace(/[^\x20-\x7E]/g, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, maxLen);
}

function formatNum(val, fallback, minVal = 0.01, maxVal = 9999.9, maxDecimals = 2) {
  const s = String(val ?? "").trim();
  if (!RE_DEC.test(s)) return fallback;
  const n = Number(s);
  if (!Number.isFinite(n) || n < minVal || n > maxVal) return fallback;
  const factor = Math.pow(10, maxDecimals);
  const truncated = Math.floor(n * factor + 1e-9) / factor;
  if (truncated < minVal) return fallback;
  return Number.isInteger(truncated) ? truncated.toFixed(1) : String(truncated);
}

function makeEntry(raw, idSeed) {
  const code = Math.max(1, Math.min(63, parseInt(raw.code, 10) || 1));
  return {
    id: raw.id || (Date.now() + Math.random() + (idSeed || 0)),
    code,
    make: sanitizeAsciiField(raw.make, 20) || "Custom",
    model: sanitizeAsciiField(raw.model, 60) || "Custom M Lens",
    focal: formatNum(raw.focal, "50.0", 0.1, 9999.9, 1),
    fnum: formatNum(raw.fnum, "2.0", 0.01, 99.99, 2),
    done: !!raw.done
  };
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed.kit)) {
        return {
          kit: parsed.kit.map((x, i) => makeEntry(x, i)),
          idx: Math.max(0, Math.min(parsed.idx || 0, Math.max(0, parsed.kit.length - 1))),
          orientation: parsed.orientation === "bot" ? "bot" : "top",
          finish: parsed.finish === "black" ? "black" : "silver",
          showTemplate: parsed.showTemplate !== false
        };
      }
    }
  } catch (e) {}
  return {
    kit: [],
    idx: 0,
    orientation: "top",
    finish: "silver",
    showTemplate: true
  };
}

let state = loadState();
function saveState() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) {}
}

function toBin6(n) {
  const c = Math.max(1, Math.min(63, parseInt(n, 10) || 1));
  return c.toString(2).padStart(6, "0");
}

function usedCodes(excludeId = null) {
  const s = new Set();
  for (const item of state.kit) {
    if (excludeId !== null && item.id === excludeId) continue;
    s.add(item.code);
  }
  return s;
}

function pickClosestFreeCode(focal, fnum, preferredCode = null, excludeId = null) {
  const used = usedCodes(excludeId);
  if (preferredCode && preferredCode >= 1 && preferredCode <= 63 && !used.has(preferredCode)) {
    return preferredCode;
  }
  const fl = parseFloat(focal) || 50;
  const fn = parseFloat(fnum) || 2;
  const score = (c) => Math.abs(Math.log(c.focal / fl)) * 10 + Math.abs(c.fnum - fn);

  const freeProven = PROVEN36_CODES.filter(c => !used.has(c.code));
  if (freeProven.length) {
    freeProven.sort((a, b) => score(a) - score(b));
    return freeProven[0].code;
  }
  const freeKnown = LENS_DB.leica_codes.filter(c => !used.has(c.code));
  if (freeKnown.length) {
    freeKnown.sort((a, b) => score(a) - score(b));
    return freeKnown[0].code;
  }
  for (let c = 1; c <= 63; c++) {
    if (!used.has(c)) return c;
  }
  return preferredCode || 1;
}

function codeConflicts() {
  const counts = new Map();
  for (const item of state.kit) counts.set(item.code, (counts.get(item.code) || 0) + 1);
  return new Set([...counts.entries()].filter(([, n]) => n > 1).map(([c]) => c));
}

function parseMlensTxt(text) {
  const cleaned = String(text || "").replace(/^\uFEFF/, "");
  const out = [];
  let skipped = 0;
  for (const rawLine of cleaned.split(/\r?\n/)) {
    const s = rawLine.trim();
    if (!s || s.startsWith("#")) continue;
    const parts = s.split(",");
    if (parts.length !== 5) { skipped++; continue; }
    const cStr = parts[0].trim();
    const flStr = parts[3].trim();
    const fnStr = parts[4].trim();
    if (!RE_UINT.test(cStr) || !RE_DEC.test(flStr) || !RE_DEC.test(fnStr)) { skipped++; continue; }
    const code = Number(cStr);
    const make = sanitizeAsciiField(parts[1], 20);
    const model = sanitizeAsciiField(parts[2], 60);
    const focal = formatNum(flStr, "", 0.1, 9999.9, 1);
    const fnum = formatNum(fnStr, "", 0.01, 99.99, 2);
    if (!(code >= 1 && code <= 63) || !make || !model || !focal || !fnum) {
      skipped++; continue;
    }
    out.push(makeEntry({ code, make, model, focal, fnum }, out.length));
  }
  return { entries: out, skipped };
}

function generateMlensTxt() {
  const lines = [
    "# SIGMA fp M-Adapter L custom lens table (\\fpSup\\MLENS.TXT)",
    "# Format: code, make, model, focal_mm, max_fnum",
    "# 6-bit codes (1-63) read clockwise with the 6-dot arc at 12 o'clock (1=Black, 0=Bare/White).",
    ""
  ];
  for (const l of state.kit) {
    const make = sanitizeAsciiField(l.make, 20) || "Custom";
    const model = sanitizeAsciiField(l.model, 60) || "Custom M Lens";
    lines.push(`${l.code}, ${make}, ${model}, ${formatNum(l.focal, "50.0", 0.1, 9999.9, 1)}, ${formatNum(l.fnum, "2.0", 0.01, 99.99, 2)}`);
  }
  lines.push("");
  return lines.join("\n");
}

function buildLensSVG(code, orientation, finish, showTemplate) {
  const bits = toBin6(code).split("").map(Number);
  const rot = orientation === "bot" ? 180 : 0;
  const cx = 220, cy = 220;

  const flangeGrad = finish === "black"
    ? `<linearGradient id="flangeMetal" x1="0%" y1="0%" x2="100%" y2="100%">
         <stop offset="0%" stop-color="#353942"/>
         <stop offset="45%" stop-color="#1e2128"/>
         <stop offset="100%" stop-color="#2c303a"/>
       </linearGradient>`
    : `<linearGradient id="flangeMetal" x1="0%" y1="0%" x2="100%" y2="100%">
         <stop offset="0%" stop-color="#eef2f8"/>
         <stop offset="35%" stop-color="#b9c2d1"/>
         <stop offset="65%" stop-color="#dde3ee"/>
         <stop offset="100%" stop-color="#9aa4b6"/>
       </linearGradient>`;

  // Exact CAD angles from Leica_6bit_V5C4.stl (CC BY-NC-SA 4.0 by yukosteel):
  // 6-bit pits centered at -90 deg (12:00), lock notch at +143 deg (~7:45), red dot at +113 deg (~6:45)
  const pitAngles = [-102.31, -97.37, -92.43, -87.57, -82.59, -77.69];
  const rPit = 150;
  const pt = (r, deg) => {
    const rad = (deg * Math.PI) / 180;
    return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
  };

  const lugAngles = [[-163.8, -110.0], [-55.9, -18.2], [40.0, 71.8], [124.1, 169.9]];
  const lugPaths = lugAngles.map(([a0, a1]) => {
    const r1 = 104, r2 = 123;
    const [x1, y1] = pt(r1, a0), [x2, y2] = pt(r2, a0);
    const [x3, y3] = pt(r2, a1), [x4, y4] = pt(r1, a1);
    return `<path d="M ${x1.toFixed(1)} ${y1.toFixed(1)} L ${x2.toFixed(1)} ${y2.toFixed(1)} A ${r2} ${r2} 0 0 1 ${x3.toFixed(1)} ${y3.toFixed(1)} L ${x4.toFixed(1)} ${y4.toFixed(1)} A ${r1} ${r1} 0 0 0 ${x1.toFixed(1)} ${y1.toFixed(1)} Z"
      fill="${finish === "black" ? "#262a33" : "#b8c1d0"}" stroke="#12151b" stroke-width="1.4"/>`;
  }).join("");

  const screwAngles = [-52, -5, 60, 115, 180, -128];
  const screws = screwAngles.map(a => {
    const [sx, sy] = pt(145, a);
    return `<g transform="translate(${sx.toFixed(1)},${sy.toFixed(1)}) rotate(${a})">
      <circle r="5.2" fill="${finish === "black" ? "#3b414f" : "#98a3b5"}" stroke="#1c2028" stroke-width="1"/>
      <line x1="-3.5" y1="0" x2="3.5" y2="0" stroke="#1c2028" stroke-width="1.1"/>
      <line x1="0" y1="-3.5" x2="0" y2="3.5" stroke="#1c2028" stroke-width="1.1"/>
    </g>`;
  }).join("");

  const lockDeg = 143.0;
  const [nx, ny] = pt(160, lockDeg);
  const lockNotch = `
    <g transform="translate(${nx.toFixed(1)},${ny.toFixed(1)}) rotate(${lockDeg + 90})">
      <path d="M -6.5 9 L -6.5 -2 A 6.5 6.5 0 0 1 6.5 -2 L 6.5 9 Z"
            fill="#141821" stroke="#6f7a91" stroke-width="1.4"/>
    </g>`;

  const redDeg = 113.0;
  const [rx, ry] = pt(194, redDeg);
  const redDot = `
    <g transform="translate(${rx.toFixed(1)},${ry.toFixed(1)}) rotate(${redDeg + 90})">
      <ellipse cx="0" cy="0" rx="7.5" ry="6.2" fill="#e03128" stroke="#63120e" stroke-width="1.4"/>
      <circle cx="-2" cy="-1.5" r="1.8" fill="#ff9d98" opacity="0.75"/>
    </g>`;

  let tplOverlay = "";
  if (showTemplate) {
    const [b0x, b0y] = pt(174, -108), [b1x, b1y] = pt(174, -72);
    const [t0x, t0y] = pt(164, -108), [t1x, t1y] = pt(164, -72);
    const [l0x, l0y] = pt(164, 134),  [l1x, l1y] = pt(188, 134);
    const [l2x, l2y] = pt(188, 152),  [l3x, l3y] = pt(164, 152);
    const [pinX, pinY] = pt(166, lockDeg);
    tplOverlay = `
      <g opacity="0.88">
        <circle cx="${cx}" cy="${cy}" r="151" fill="none" stroke="#ff7a2f" stroke-width="25" opacity="0.16"/>
        <circle cx="${cx}" cy="${cy}" r="163.5" fill="none" stroke="#ff7a2f" stroke-width="1.6" stroke-dasharray="4 3"/>
        <circle cx="${cx}" cy="${cy}" r="138" fill="none" stroke="#ff7a2f" stroke-width="1.4" opacity="0.65"/>
        <path d="M ${t0x.toFixed(1)} ${t0y.toFixed(1)} L ${b0x.toFixed(1)} ${b0y.toFixed(1)} A 174 174 0 0 1 ${b1x.toFixed(1)} ${b1y.toFixed(1)} L ${t1x.toFixed(1)} ${t1y.toFixed(1)}"
              fill="rgba(255,122,47,0.14)" stroke="#ff7a2f" stroke-width="1.8"/>
        <path d="M ${l0x.toFixed(1)} ${l0y.toFixed(1)} L ${l1x.toFixed(1)} ${l1y.toFixed(1)} A 188 188 0 0 1 ${l2x.toFixed(1)} ${l2y.toFixed(1)} L ${l3x.toFixed(1)} ${l3y.toFixed(1)}"
              fill="rgba(255,122,47,0.22)" stroke="#ff7a2f" stroke-width="1.8"/>
        <g transform="translate(${pinX.toFixed(1)},${pinY.toFixed(1)}) rotate(${lockDeg + 90})">
          <rect x="-4" y="-12" width="8" height="16" rx="2" fill="rgba(255,122,47,0.45)" stroke="#ff9a5c" stroke-width="1.2"/>
        </g>
      </g>`;
  }

  const pits = pitAngles.map((ang, i) => {
    const bit = bits[i];
    const [px, py] = pt(rPit, ang);
    const badgeAng = -110 + i * 8;
    const [lx, ly] = pt(200, badgeAng);
    const [tx, ty] = pt(164, ang);
    const fill = bit === 1 ? "#07080a" : (finish === "black" ? "#f8fafc" : "#eef2f8");
    const stroke = bit === 1 ? "#e0483e" : (finish === "black" ? "#94a3b8" : "#556075");
    return `
      <g>
        <line x1="${tx.toFixed(1)}" y1="${ty.toFixed(1)}" x2="${lx.toFixed(1)}" y2="${ly.toFixed(1)}"
              stroke="${bit === 1 ? "#e0483e" : "#556075"}" stroke-width="1.1" opacity="0.7"/>
        <g transform="translate(${px.toFixed(1)},${py.toFixed(1)}) rotate(${ang + 90})">
          <rect x="-4.4" y="-7.6" width="8.8" height="15.2" rx="2.1"
                fill="${fill}" stroke="${stroke}" stroke-width="${bit === 1 ? 2.2 : 1.3}"/>
          ${bit === 1 ? `<circle cx="0" cy="0" r="1.9" fill="#e0483e" opacity="0.9"/>` : ""}
        </g>
        <g transform="translate(${lx.toFixed(1)},${ly.toFixed(1)}) rotate(${-rot})">
          <circle r="9.5" fill="${bit === 1 ? "#e0483e" : "#3a4254"}" stroke="#0f1115" stroke-width="1.4"/>
          <text y="3.5" text-anchor="middle" font-size="10.5" font-weight="800"
                font-family="ui-monospace, SFMono-Regular, Menlo, monospace"
                fill="${bit === 1 ? "#ffffff" : "#cbd5e1"}">${i + 1}</text>
        </g>
      </g>`;
  }).join("");

  const [a0x, a0y] = pt(218, -112), [a1x, a1y] = pt(218, -68);
  const cwArrow = `<path d="M ${a0x.toFixed(1)} ${a0y.toFixed(1)} A 218 218 0 0 1 ${a1x.toFixed(1)} ${a1y.toFixed(1)}"
          fill="none" stroke="#f0b429" stroke-width="2" marker-end="url(#arrowHead)"/>`;

  const labelPos = (r, deg) => pt(r, deg + rot);
  const [lockLx, lockLy] = labelPos(204, lockDeg + 3);
  const [redLx, redLy] = labelPos(214, redDeg - 3);

  return `
  <svg viewBox="-64 -14 568 478" xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
    <defs>
      ${flangeGrad}
      <radialGradient id="barrelGrad" cx="45%" cy="40%" r="60%">
        <stop offset="0%" stop-color="#333845"/><stop offset="70%" stop-color="#191c24"/><stop offset="100%" stop-color="#0d0f14"/>
      </radialGradient>
      <radialGradient id="glassGrad" cx="35%" cy="32%" r="68%">
        <stop offset="0%" stop-color="#2e6b62" stop-opacity="0.72"/><stop offset="40%" stop-color="#24294a" stop-opacity="0.88"/>
        <stop offset="78%" stop-color="#141326"/><stop offset="100%" stop-color="#08090e"/>
      </radialGradient>
      <marker id="arrowHead" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#f0b429"/>
      </marker>
    </defs>
    <g transform="rotate(${rot} ${cx} ${cy})">
      <circle cx="${cx}" cy="${cy}" r="190" fill="url(#barrelGrad)" stroke="#3c4456" stroke-width="1.5"/>
      <circle cx="${cx}" cy="${cy}" r="176" fill="none" stroke="#2c3240" stroke-width="1"/>
      ${redDot}
      <circle cx="${cx}" cy="${cy}" r="166" fill="url(#flangeMetal)" stroke="#161920" stroke-width="2"/>
      <circle cx="${cx}" cy="${cy}" r="150" fill="none" stroke="${finish === "black" ? "#454c5c" : "#8b95a8"}" stroke-width="0.9" stroke-dasharray="2 2" opacity="0.55"/>
      ${lockNotch}
      ${screws}
      <circle cx="${cx}" cy="${cy}" r="122" fill="#14171f" stroke="#232834" stroke-width="1.5"/>
      ${lugPaths}
      <circle cx="${cx}" cy="${cy}" r="103" fill="#1c202a" stroke="#9e8249" stroke-width="3.2"/>
      <circle cx="${cx}" cy="${cy}" r="94" fill="#0d0f15" stroke="#2c3342" stroke-width="1.2"/>
      <circle cx="${cx}" cy="${cy}" r="76" fill="url(#glassGrad)" stroke="#384359" stroke-width="1.5"/>
      <ellipse cx="${cx - 22}" cy="${cy - 24}" rx="20" ry="11" transform="rotate(-32 ${cx - 22} ${cy - 24})" fill="#78ffd6" opacity="0.16"/>
      <ellipse cx="${cx + 24}" cy="${cy + 26}" rx="12" ry="6" transform="rotate(-32 ${cx + 24} ${cy + 26})" fill="#b47cff" opacity="0.18"/>
      <circle cx="${cx}" cy="${cy}" r="36" fill="none" stroke="#181b26" stroke-width="2" opacity="0.7"/>
      ${tplOverlay}
      ${cwArrow}
      ${pits}
    </g>
    <text x="${cx}" y="${cx + 4}" text-anchor="middle" font-size="11" font-weight="600" fill="#9aa6bd" opacity="0.75" letter-spacing="0.08em">REAR GLASS</text>
    <text x="${lockLx.toFixed(1)}" y="${(lockLy - 4).toFixed(1)}" text-anchor="${lockLx > cx ? "start" : "end"}" font-size="11" font-weight="700" fill="#ff9a5c">
      <tspan x="${lockLx.toFixed(1)}" dy="0">Lock notch</tspan>
      ${showTemplate ? `<tspan x="${lockLx.toFixed(1)}" dy="13" font-size="10" fill="#ffb685">(V5C4 tab)</tspan>` : ""}
    </text>
    <text x="${redLx.toFixed(1)}" y="${redLy.toFixed(1)}" text-anchor="${redLx > cx ? "start" : "end"}" font-size="11" font-weight="700" fill="#e06c65">Red dot</text>
  </svg>`;
}

function escHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function render() {
  const conflicts = codeConflicts();
  const total = state.kit.length;
  const doneCount = state.kit.filter(l => l.done).length;
  document.getElementById("dbCountLabel").textContent = `${LENS_DB.lenses.length} M-mount lenses in database · SIGMA fp`;
  document.getElementById("progText").textContent = `${doneCount} of ${total} stamped`;
  document.getElementById("progPct").textContent = total ? `${Math.round((doneCount / total) * 100)}%` : "0%";
  document.getElementById("progFill").style.width = total ? `${(doneCount / total) * 100}%` : "0%";

  const banner = document.getElementById("conflictBanner");
  const txtBytes = generateMlensTxt().length;
  const warnings = [];
  if (conflicts.size > 0) {
    warnings.push(`Duplicate 6-bit code(s): ${[...conflicts].sort((a,b)=>a-b).join(", ")}.`);
  }
  if (txtBytes > MLENS_MAX_BYTES) {
    warnings.push(`MLENS.TXT is ${txtBytes} bytes (camera reads max ${MLENS_MAX_BYTES} bytes — trim entries or shorten names).`);
  }
  if (warnings.length) {
    banner.textContent = warnings.join(" ");
    banner.classList.add("show");
  } else {
    banner.classList.remove("show");
  }

  // Sidebar list
  const listEl = document.getElementById("lensList");
  listEl.innerHTML = "";
  if (total === 0) {
    listEl.innerHTML = `<div class="empty-kit">Your kit is empty.<br>Click <strong>+ Add Lens</strong> or <strong>Import MLENS.TXT</strong> (or drop a file here).</div>`;
  } else {
    state.kit.forEach((item, i) => {
      const b = toBin6(item.code);
      const isDup = conflicts.has(item.code);
      const el = document.createElement("div");
      el.className = `lens-item${i === state.idx ? " active" : ""}${item.done ? " done" : ""}${isDup ? " conflict" : ""}`;
      el.innerHTML = `
        <div class="item-check" title="Toggle stamped">✓</div>
        <div style="min-width:0">
          <div class="lens-name">${escHtml(item.model)}</div>
          <div class="lens-meta">Code ${item.code} (${b}) · ${escHtml(item.focal)}mm f/${escHtml(item.fnum)}${isDup ? " · DUP" : ""}</div>
        </div>
        <div class="mini-dots">${b.split("").map(x => `<span class="mini-dot b${x}"></span>`).join("")}</div>
      `;
      el.querySelector(".item-check").addEventListener("click", (e) => {
        e.stopPropagation();
        item.done = !item.done;
        saveState();
        render();
      });
      el.addEventListener("click", () => {
        state.idx = i;
        saveState();
        render();
      });
      listEl.appendChild(el);
    });
  }

  // Main stage
  const main = document.getElementById("mainArea");
  if (total === 0) {
    main.innerHTML = `
      <div class="empty-stage">
        <h2 style="margin-top:0;">Build Your Custom M-Mount Kit</h2>
        <p style="color:var(--muted); max-width:500px; margin:8px auto 20px;">
          Pick lenses from the built-in ${LENS_DB.lenses.length}-lens M-mount database, import an existing <code>\\fpSup\\MLENS.TXT</code> from your SD card, or load the 15-lens starter kit.
        </p>
        <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
          <button class="primary" id="emptyAdd">+ Add Lens from Database</button>
          <button id="emptyImport">Import MLENS.TXT</button>
          <button id="emptyStarter">Load 15-Lens Starter Kit</button>
        </div>
      </div>`;
    document.getElementById("emptyAdd").onclick = () => openAddModal();
    document.getElementById("emptyImport").onclick = () => openImportModal();
    document.getElementById("emptyStarter").onclick = () => {
      state.kit = STARTER_KIT.map((x, i) => makeEntry(x, i));
      state.idx = 0; saveState(); render();
    };
    return;
  }

  if (state.idx >= total) state.idx = total - 1;
  const lens = state.kit[state.idx];
  const bin = toBin6(lens.code);
  const bits = bin.split("").map(Number);
  const isBot = state.orientation === "bot";
  const isDup = conflicts.has(lens.code);
  const leicaInfo = LEICA_BY_CODE.get(lens.code);
  const isProven = leicaInfo && leicaInfo.proven36;

  const order = isBot ? [5, 4, 3, 2, 1, 0] : [0, 1, 2, 3, 4, 5];
  const stripHtml = order.map(idx => {
    const bit = bits[idx];
    const cls = bit === 1 ? "mark-black" : (state.finish === "black" ? "mark-white" : "mark-bare");
    const action = bit === 1 ? "BLACK" : (state.finish === "black" ? "WHITE" : "BARE");
    return `
      <div class="bit-box ${cls}">
        <div class="bit-pos">Pos ${idx + 1} · ${1 << (5 - idx)}</div>
        <div class="bit-val">${bit}</div>
        <div class="bit-action">${action}</div>
      </div>`;
  }).join("");

  const blackPos = bits.map((b, i) => b ? i + 1 : null).filter(Boolean);
  const zeroPos = bits.map((b, i) => !b ? i + 1 : null).filter(Boolean);
  const zeroAction = state.finish === "black"
    ? `Paint positions <strong>${zeroPos.join(", ") || "none"}</strong> with <strong>white</strong> paint.`
    : `Leave positions <strong>${zeroPos.join(", ") || "none"}</strong> bare silver metal.`;

  const usedSet = usedCodes(lens.id);
  const codeOptions = [];
  for (const c of LENS_DB.leica_codes) {
    const mark = usedSet.has(c.code) ? " [USED]" : "";
    const ptag = c.proven36 ? "" : " [Ext]";
    codeOptions.push(`<option value="${c.code}"${c.code === lens.code ? " selected" : ""}>${c.code} (${toBin6(c.code)}) — ${escHtml(c.name)}${ptag}${mark}</option>`);
  }
  const knownCodes = new Set(LENS_DB.leica_codes.map(c => c.code));
  for (let c = 1; c <= 63; c++) {
    if (!knownCodes.has(c)) {
      const mark = usedSet.has(c) ? " [USED]" : "";
      codeOptions.push(`<option value="${c}"${c === lens.code ? " selected" : ""}>${c} (${toBin6(c)}) — Unassigned custom slot [Ext]${mark}</option>`);
    }
  }

  const logPreview = (`M lens ${lens.code}: ${lens.model}`).slice(0, 39);
  const rowPreview = `${lens.code}, ${lens.make}, ${lens.model}, ${lens.focal}, ${lens.fnum}`;

  main.innerHTML = `
    <div class="topbar">
      <div class="step-pill">Lens ${state.idx + 1} of ${total}</div>
      <div class="controls">
        <button id="btnPrev">← Prev</button>
        <button id="btnNext">Next →</button>
        <button class="done-btn${lens.done ? " is-done" : ""}" id="btnDone">${lens.done ? "✓ Stamped (Done)" : "✓ Mark Done"}</button>
        <button class="danger small" id="btnDelete">Remove</button>
      </div>
    </div>

    <h2 class="hero-title">${escHtml(lens.model)}</h2>
    <div class="hero-sub">
      <span class="tag">Code ${lens.code} · ${bin}</span>
      <span class="tag ${isProven ? "proven" : "extended"}">${isProven ? "Proven 36-code" : "Extended 1–63"}</span>
      ${isDup ? `<span class="tag dup">⚠ Duplicate code</span><button class="small" id="btnFixDup">Auto-pick free code</button>` : ""}
      <span>Leica code: <strong>${escHtml(leicaInfo ? leicaInfo.name : "Custom unassigned code")}</strong></span>
    </div>

    <section class="strip-card">
      <div class="strip-header">
        <div class="strip-dir">${isBot
          ? "⚠ 6-bit window at 6 o'clock (bottom) → visual LEFT to RIGHT is positions 6 down to 1 (clockwise runs right → left!)"
          : "6-bit window at 12 o'clock (top) → mark LEFT to RIGHT (positions 1 → 6, clockwise)"}</div>
        <div class="tag">Code ${lens.code} · ${bin}</div>
      </div>
      <div class="bit-strip">${stripHtml}</div>
    </section>

    <div class="stage-grid">
      <section class="diagram-card">
        <div class="diagram-toggles">
          <div class="toggle-group">
            <button id="oriTop" class="${!isBot ? "active" : ""}">6-bit at 12 o'clock (Top)</button>
            <button id="oriBot" class="${isBot ? "active" : ""}">6-bit at 6 o'clock (Bottom)</button>
          </div>
          <div class="toggle-group">
            <button id="finSilver" class="${state.finish === "silver" ? "active" : ""}">Silver Mount</button>
            <button id="finBlack" class="${state.finish === "black" ? "active" : ""}">Black Mount</button>
          </div>
          <div class="toggle-group">
            <button id="tplOn" class="${state.showTemplate ? "active" : ""}">V5C4 Guide: On</button>
            <button id="tplOff" class="${!state.showTemplate ? "active" : ""}">Off</button>
          </div>
        </div>
        <div class="svg-wrap">${buildLensSVG(lens.code, state.orientation, state.finish, state.showTemplate)}</div>
        <div class="diagram-caption">${isBot
          ? `Rear mount facing you, <strong>6-bit arc at 6 o'clock</strong>. Pos 1 on <strong>right</strong>, Pos 6 on <strong>left</strong>. Lock notch ~1:45; red dot ~12:45.`
          : `Rear mount facing you, <strong>6-bit arc at 12 o'clock</strong>. Mark <strong>Pos 1 → 6 left to right</strong>. Lock notch ~7:45; red dot ~6:45.`}</div>
      </section>

      <div class="info-stack">
        <div class="card">
          <h3>Camera &amp; Lightroom Metadata</h3>
          <div class="kv">
            <div class="k">LensMake</div><div class="v">${escHtml(lens.make)}</div>
            <div class="k">LensModel</div><div class="v">${escHtml(lens.model)}</div>
            <div class="k">Focal / Max f/</div><div class="v">${escHtml(lens.focal)} mm · f/${escHtml(lens.fnum)}</div>
            <div class="k">LOAD.LOG line</div><div class="v">${escHtml(logPreview)}</div>
            <div class="k">MLENS.TXT row</div><div class="v">${escHtml(rowPreview)}</div>
          </div>
        </div>

        <div class="card">
          <h3>Stamping Steps</h3>
          <ol class="checklist">
            <li>Degrease flange with 90%+ IPA and clip on your V5C4 3D-printed guide (lock tab into the ~7:45 notch).</li>
            <li>Hold rear mount facing you with the 6-bit window at <strong>${isBot ? "6 o'clock (bottom)" : "12 o'clock (top)"}</strong>.</li>
            <li>Dot positions <strong>${blackPos.join(", ") || "none"}</strong> thin with <strong>matte black enamel / IR-opaque pigment pen</strong> toward the outer rim.</li>
            <li>${zeroAction}</li>
            <li>Let cure fully, mount on M-Adapter L + SIGMA fp, and verify <code>M lens ${lens.code}: ...</code> in <code>\\fpSup\\LOAD.LOG</code>.</li>
          </ol>
        </div>

        <div class="card">
          <h3>Edit Lens &amp; 6-Bit Code</h3>
          <div class="edit-grid">
            <label class="field">Lens Make (${lens.make.length}/20 ASCII)
              <input type="text" id="edMake" maxlength="20" value="${escHtml(lens.make)}">
            </label>
            <label class="field">Focal / Widest f/
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px;">
                <input type="text" id="edFocal" value="${escHtml(lens.focal)}" title="Focal length mm">
                <input type="text" id="edFnum" value="${escHtml(lens.fnum)}" title="Widest aperture">
              </div>
            </label>
          </div>
          <div class="edit-grid" style="grid-template-columns:1fr;">
            <label class="field">Lens Model (${lens.model.length}/60 ASCII — Lightroom Lens name)
              <input type="text" id="edModel" maxlength="60" value="${escHtml(lens.model)}">
            </label>
          </div>
          <div class="edit-grid" style="grid-template-columns:1fr;">
            <label class="field">Assigned 6-Bit Code
              <select id="edCodeSelect">${codeOptions.join("")}</select>
            </label>
          </div>
          <div style="margin-top:8px; font-size:11px; color:var(--muted);">
            Shortcuts: <span class="kbd">←</span> <span class="kbd">→</span> switch lens · <span class="kbd">Space</span> toggle done
          </div>
        </div>
      </div>
    </div>
  `;

  document.getElementById("btnPrev").onclick = () => { state.idx = (state.idx - 1 + total) % total; saveState(); render(); };
  document.getElementById("btnNext").onclick = () => { state.idx = (state.idx + 1) % total; saveState(); render(); };
  document.getElementById("btnDone").onclick = () => { lens.done = !lens.done; saveState(); render(); };
  document.getElementById("btnDelete").onclick = () => {
    state.kit.splice(state.idx, 1);
    if (state.idx >= state.kit.length) state.idx = Math.max(0, state.kit.length - 1);
    saveState(); render();
  };
  const fixBtn = document.getElementById("btnFixDup");
  if (fixBtn) {
    fixBtn.onclick = () => {
      lens.code = pickClosestFreeCode(lens.focal, lens.fnum, null, lens.id);
      saveState(); render();
    };
  }
  document.getElementById("oriTop").onclick = () => { state.orientation = "top"; saveState(); render(); };
  document.getElementById("oriBot").onclick = () => { state.orientation = "bot"; saveState(); render(); };
  document.getElementById("finSilver").onclick = () => { state.finish = "silver"; saveState(); render(); };
  document.getElementById("finBlack").onclick = () => { state.finish = "black"; saveState(); render(); };
  document.getElementById("tplOn").onclick = () => { state.showTemplate = true; saveState(); render(); };
  document.getElementById("tplOff").onclick = () => { state.showTemplate = false; saveState(); render(); };

  document.getElementById("edMake").onchange = (e) => { lens.make = sanitizeAsciiField(e.target.value, 20) || "Custom"; saveState(); render(); };
  document.getElementById("edModel").onchange = (e) => { lens.model = sanitizeAsciiField(e.target.value, 60) || "Custom M Lens"; saveState(); render(); };
  document.getElementById("edFocal").onchange = (e) => { lens.focal = formatNum(e.target.value, lens.focal, 0.1, 9999.9, 1); saveState(); render(); };
  document.getElementById("edFnum").onchange = (e) => { lens.fnum = formatNum(e.target.value, lens.fnum, 0.01, 99.99, 2); saveState(); render(); };
  document.getElementById("edCodeSelect").onchange = (e) => { lens.code = parseInt(e.target.value, 10); saveState(); render(); };
}

// --- Add Lens Database Modal ---
let activeBrand = "All";
const ALL_BRANDS = ["All", ...new Set(LENS_DB.lenses.map(l => l.make))];

function renderDbModal() {
  const pillsEl = document.getElementById("brandPills");
  pillsEl.innerHTML = ALL_BRANDS.map(b =>
    `<button class="pill${b === activeBrand ? " active" : ""}" data-brand="${escHtml(b)}">${escHtml(b)}</button>`
  ).join("");
  pillsEl.querySelectorAll(".pill").forEach(btn => {
    btn.onclick = () => { activeBrand = btn.dataset.brand; renderDbModal(); };
  });

  const q = document.getElementById("dbSearch").value.trim().toLowerCase();
  const ff = document.getElementById("dbFocalFilter").value;
  const filtered = LENS_DB.lenses.filter(l => {
    if (activeBrand !== "All" && l.make !== activeBrand) return false;
    if (ff === "wide" && l.focal > 24) return false;
    if (ff === "28" && l.focal !== 28) return false;
    if (ff === "35" && l.focal !== 35) return false;
    if (ff === "40" && l.focal !== 40) return false;
    if (ff === "50" && l.focal !== 50) return false;
    if (ff === "tele" && l.focal < 73) return false;
    if (q && !(l.model.toLowerCase().includes(q) || l.make.toLowerCase().includes(q) || String(l.focal).includes(q))) return false;
    return true;
  });

  document.getElementById("dbMatchMeta").textContent = `Showing ${filtered.length} of ${LENS_DB.lenses.length} lenses`;
  const list = document.getElementById("dbList");
  list.innerHTML = "";
  const inKitModels = new Set(state.kit.map(k => k.model.toLowerCase()));
  filtered.slice(0, 120).forEach(l => {
    const suggested = pickClosestFreeCode(l.focal, l.fnum, l.recommended_code);
    const already = inKitModels.has(l.model.toLowerCase());
    const row = document.createElement("div");
    row.className = "db-row";
    row.innerHTML = `
      <div>
        <div class="db-row-title">${escHtml(l.model)}</div>
        <div class="db-row-sub">${escHtml(l.make)} · ${l.focal}mm f/${l.fnum} · Auto code: <strong>${suggested}</strong> (${toBin6(suggested)})${already ? " · Already in kit" : ""}</div>
      </div>
      <button class="${already ? "small" : "primary small"}">+ Add</button>
    `;
    row.querySelector("button").onclick = () => {
      const code = pickClosestFreeCode(l.focal, l.fnum, l.recommended_code);
      state.kit.push(makeEntry({ code, make: l.make, model: l.model, focal: l.focal, fnum: l.fnum }));
      state.idx = state.kit.length - 1;
      saveState();
      closeModal("addModal");
      render();
    };
    list.appendChild(row);
  });
}

function openAddModal() {
  document.getElementById("addModal").classList.add("open");
  document.getElementById("tabDb").click();
  renderDbModal();
  setTimeout(() => document.getElementById("dbSearch").focus(), 40);
}

function openImportModal(prefillText = null) {
  document.getElementById("importModal").classList.add("open");
  if (prefillText !== null) document.getElementById("importText").value = prefillText;
  updateImportPreview();
}

function updateImportPreview() {
  const txt = document.getElementById("importText").value;
  const { entries, skipped } = parseMlensTxt(txt);
  document.getElementById("importPreview").textContent =
    txt.trim() ? `Parsed ${entries.length} valid lens row(s)${skipped ? `, ${skipped} malformed row(s) skipped` : ""}.` : "";
}

function closeModal(id) { document.getElementById(id).classList.remove("open"); }

// Modal wiring
document.getElementById("btnOpenAdd").onclick = () => openAddModal();
document.getElementById("btnCloseAdd").onclick = () => closeModal("addModal");
document.getElementById("tabDb").onclick = () => {
  document.getElementById("tabDb").classList.add("active");
  document.getElementById("tabCustom").classList.remove("active");
  document.getElementById("paneDb").style.display = "";
  document.getElementById("paneCustom").style.display = "none";
};
document.getElementById("tabCustom").onclick = () => {
  document.getElementById("tabCustom").classList.add("active");
  document.getElementById("tabDb").classList.remove("active");
  document.getElementById("paneDb").style.display = "none";
  document.getElementById("paneCustom").style.display = "";
};
document.getElementById("dbSearch").oninput = renderDbModal;
document.getElementById("dbFocalFilter").onchange = renderDbModal;
document.getElementById("btnAddCustomSubmit").onclick = () => {
  const make = sanitizeAsciiField(document.getElementById("cMake").value, 20);
  const model = sanitizeAsciiField(document.getElementById("cModel").value, 60);
  const focal = formatNum(document.getElementById("cFocal").value, "", 0.1, 9999.9, 1);
  const fnum = formatNum(document.getElementById("cFnum").value, "", 0.01, 99.99, 2);
  const rawCode = parseInt(document.getElementById("cCode").value, 10);
  if (!make || !model || !focal || !fnum) {
    alert("Please enter valid Make, Model, Focal Length (0.1–9999.9 mm), and Widest Aperture (0.01–99.99).");
    return;
  }
  const code = (rawCode >= 1 && rawCode <= 63) ? rawCode : pickClosestFreeCode(focal, fnum);
  state.kit.push(makeEntry({ code, make, model, focal, fnum }));
  state.idx = state.kit.length - 1;
  saveState();
  ["cMake", "cModel", "cFocal", "cFnum", "cCode"].forEach(id => document.getElementById(id).value = "");
  closeModal("addModal");
  render();
};

document.getElementById("btnOpenImport").onclick = () => openImportModal();
document.getElementById("btnCloseImport").onclick = () => closeModal("importModal");
document.getElementById("importText").oninput = updateImportPreview;
document.getElementById("importFile").onchange = (e) => {
  const f = e.target.files && e.target.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => { document.getElementById("importText").value = r.result; updateImportPreview(); };
  r.readAsText(f);
};
document.getElementById("btnImportReplace").onclick = () => {
  const { entries } = parseMlensTxt(document.getElementById("importText").value);
  if (!entries.length) { alert("No valid rows found in MLENS.TXT."); return; }
  state.kit = entries;
  state.idx = 0;
  saveState(); closeModal("importModal"); render();
};
document.getElementById("btnImportMerge").onclick = () => {
  const { entries } = parseMlensTxt(document.getElementById("importText").value);
  if (!entries.length) { alert("No valid rows found in MLENS.TXT."); return; }
  for (const ent of entries) {
    const existing = state.kit.findIndex(k => k.code === ent.code);
    if (existing >= 0) state.kit[existing] = ent;
    else state.kit.push(ent);
  }
  state.idx = Math.max(0, state.kit.length - 1);
  saveState(); closeModal("importModal"); render();
};

// Kit options modal
document.getElementById("btnKitMenu").onclick = () => document.getElementById("kitModal").classList.add("open");
document.getElementById("btnCloseKit").onclick = () => closeModal("kitModal");
document.getElementById("btnLoadStarter").onclick = () => {
  state.kit = STARTER_KIT.map((x, i) => makeEntry(x, i));
  state.idx = 0; saveState(); closeModal("kitModal"); render();
};
document.getElementById("btnStartEmpty").onclick = () => {
  state.kit = []; state.idx = 0; saveState(); closeModal("kitModal"); render();
};
document.getElementById("btnClearChecks").onclick = () => {
  state.kit.forEach(l => l.done = false); saveState(); closeModal("kitModal"); render();
};

// Download MLENS.TXT
document.getElementById("btnDownloadTxt").onclick = () => {
  const blob = new Blob([generateMlensTxt()], { type: "text/plain;charset=ascii" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "MLENS.TXT";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};

// Download embedded Leica_6bit_V5C4.stl (CC BY-NC-SA 4.0 by yukosteel)
document.getElementById("btnDownloadStl").onclick = async () => {
  try {
    const bin = atob(STL_GZIP_B64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    let outBlob;
    if (typeof DecompressionStream !== "undefined") {
      const ds = new DecompressionStream("gzip");
      const stream = new Blob([bytes]).stream().pipeThrough(ds);
      outBlob = await new Response(stream).blob();
    } else {
      window.open("https://www.printables.com/model/911935-leica-m-lens-6bit-coding-m-mount-frame-template-wi", "_blank");
      return;
    }
    const url = URL.createObjectURL(outBlob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "Leica_6bit_V5C4.stl";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (err) {
    alert("Could not decompress STL in this browser — please use the Printables link instead.");
  }
};

// Drag-and-drop MLENS.TXT anywhere
window.addEventListener("dragover", (e) => { e.preventDefault(); document.getElementById("dropOverlay").classList.add("show"); });
window.addEventListener("dragleave", (e) => { if (e.target === document.documentElement) document.getElementById("dropOverlay").classList.remove("show"); });
window.addEventListener("drop", (e) => {
  e.preventDefault();
  document.getElementById("dropOverlay").classList.remove("show");
  const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => openImportModal(r.result);
  r.readAsText(f);
});

// Close modals on backdrop click or Escape
["addModal", "importModal", "kitModal"].forEach(id => {
  const el = document.getElementById(id);
  el.addEventListener("click", (e) => { if (e.target === el) closeModal(id); });
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { ["addModal", "importModal", "kitModal"].forEach(closeModal); return; }
  if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
  if (document.querySelector(".modal-backdrop.open")) return;
  if (!state.kit.length) return;
  if (e.key === "ArrowLeft") { state.idx = (state.idx - 1 + state.kit.length) % state.kit.length; saveState(); render(); }
  else if (e.key === "ArrowRight") { state.idx = (state.idx + 1) % state.kit.length; saveState(); render(); }
  else if (e.key === " ") { e.preventDefault(); state.kit[state.idx].done = !state.kit[state.idx].done; saveState(); render(); }
});

render();
</script>
</body>
</html>
"""


def build(out_html: pathlib.Path | None = None) -> dict:
    if out_html is None:
        out_html = DEFAULT_OUT
    out_html.parent.mkdir(parents=True, exist_ok=True)

    db = json.loads(DB_SRC.read_text("utf-8"))
    stl_gz = gzip.compress(STL_SRC.read_bytes(), compresslevel=9, mtime=0)
    stl_b64 = base64.b64encode(stl_gz).decode("ascii")

    html = (
        HTML_TEMPLATE
        .replace("__LENS_DB_JSON__", json.dumps(db, separators=(",", ":")).replace("</", "<\\/"))
        .replace("__STARTER_KIT_JSON__", json.dumps(STARTER_KIT, separators=(",", ":")).replace("</", "<\\/"))
        .replace("__STL_GZIP_B64__", stl_b64)
    )
    out_html.write_text(html, encoding="utf-8")
    return {
        "html_path": str(out_html),
        "html_bytes": len(html.encode("utf-8")),
        "lens_count": len(db["lenses"]),
        "stl_gz_bytes": len(stl_gz),
    }


if __name__ == "__main__":
    info = build()
    for k, v in info.items():
        print(f"{k}: {v}")
