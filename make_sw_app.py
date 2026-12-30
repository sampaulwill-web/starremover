import os, re

SRC_CANDIDATES = [
    "/sdcard/Download/gemini-star-remover.html",
    "/sdcard/Download/gemini-star-remover-video.html",
    os.path.expanduser("~/storage/downloads/gemini-star-remover.html"),
    "app/src/main/assets/index.html",
]
wm_block = None
for p in SRC_CANDIDATES:
    if os.path.exists(p):
        txt = open(p, "r", encoding="utf-8", errors="ignore").read()
        m = re.search(r"const\s+WM_B64\s*=\s*\{[\s\S]*?\};", txt)
        if m and "a48" in m.group(0) and "a96" in m.group(0):
            wm_block = m.group(0)
            print("✓ Extracted exact WM_B64 maps from:", p)
            break

if not wm_block:
    wm_block = "const WM_B64 = null;"
    print("✓ Using built-in analytical high-precision star maps")

HTML = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>SW StarRemover — Gemini Watermark Cleaner</title>
<meta name="theme-color" content="#0a0b10">
<style>
:root{
  --bg:#0a0b10;
  --glow1:rgba(124,92,255,.22);
  --glow2:rgba(55,184,255,.15);
  --surface:rgba(255,255,255,.045);
  --surface2:rgba(255,255,255,.08);
  --surface3:rgba(255,255,255,.13);
  --border:rgba(255,255,255,.09);
  --border2:rgba(255,255,255,.17);
  --text:#eef1f7;
  --text2:#b9c2d4;
  --muted:#8b95ab;
  --accent:#7c5cff;
  --accent2:#37b8ff;
  --gold:#ffc457;
  --ok:#4ade80;
  --warn:#ffb020;
  --danger:#ff6b6b;
  --radius:22px;
  --radius-sm:14px;
  --shadow:0 24px 70px rgba(0,0,0,.55);
  --shadow-sm:0 8px 24px rgba(0,0,0,.3);
  --ease:cubic-bezier(.4,0,.2,1);
  color-scheme:dark;
}
:root[data-theme="light"]{
  --bg:#f5f7fc;
  --glow1:rgba(124,92,255,.16);
  --glow2:rgba(55,184,255,.14);
  --surface:rgba(255,255,255,.8);
  --surface2:rgba(12,20,40,.04);
  --surface3:rgba(12,20,40,.08);
  --border:rgba(12,20,40,.1);
  --border2:rgba(12,20,40,.2);
  --text:#0d1220;
  --text2:#354059;
  --muted:#5f6a80;
  --accent:#5b3df5;
  --accent2:#0ea5e9;
  --gold:#d99b12;
  --ok:#16a34a;
  --warn:#c2740a;
  --danger:#dc2626;
  --shadow:0 24px 60px rgba(20,30,60,.14);
  --shadow-sm:0 6px 18px rgba(20,30,60,.09);
  color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{
  margin:0;min-height:100svh;
  background:
    radial-gradient(1000px 700px at 82% -10%, var(--glow1), transparent 60%),
    radial-gradient(850px 650px at 8% 110%, var(--glow2), transparent 58%),
    var(--bg);
  background-attachment:fixed;
  color:var(--text);
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Inter,Roboto,sans-serif;
  font-size:16px;line-height:1.55;
  -webkit-font-smoothing:antialiased;
  overflow-x:hidden;
}
button,input{font:inherit;color:inherit}
[hidden]{display:none!important}
.wrap{max-width:920px;margin:0 auto;padding:0 16px 90px}

/* Topbar */
.topbar{
  position:sticky;top:0;z-index:50;
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding:12px 16px;margin:0 -16px 6px;
  background:color-mix(in srgb, var(--bg) 82%, transparent);
  backdrop-filter:blur(18px) saturate(160%);
  -webkit-backdrop-filter:blur(18px) saturate(160%);
  border-bottom:1px solid var(--border);
}
.brand{display:flex;align-items:center;gap:11px;font-weight:800;letter-spacing:-.02em;font-size:1.02rem}
.brand .logo{
  width:36px;height:36px;display:grid;place-items:center;border-radius:11px;
  background:linear-gradient(140deg,var(--accent),var(--accent2));
  box-shadow:0 8px 22px -8px var(--accent);
}
.brand .logo svg{width:19px;height:19px;fill:#fff}
.brand small{display:block;font-weight:500;font-size:.7rem;color:var(--muted);letter-spacing:.01em;line-height:1.1}
.icon-btn{
  width:44px;height:44px;border-radius:13px;border:1px solid var(--border);
  background:var(--surface);display:grid;place-items:center;cursor:pointer;
  transition:all .2s var(--ease);
}
.icon-btn:hover{background:var(--surface2);border-color:var(--border2)}
.icon-btn:active{transform:scale(.94)}
.icon-btn svg{width:20px;height:20px;fill:none;stroke:var(--text2);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
:root[data-theme="dark"] .icon-sun{display:block}
:root[data-theme="dark"] .icon-moon{display:none}
:root[data-theme="light"] .icon-sun{display:none}
:root[data-theme="light"] .icon-moon{display:block}

/* Hero */
.hero{padding:26px 0 22px;text-align:center}
.hero h1{
  font-size:clamp(2rem,7.2vw,3.15rem);
  line-height:1.05;font-weight:850;letter-spacing:-.035em;margin:0 0 14px;
}
.hero h1 .grad{
  background:linear-gradient(100deg,var(--accent) 0%,var(--accent2) 55%,var(--gold) 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
}
.hero h1 .spark{
  display:inline-block;width:.58em;height:.58em;vertical-align:.06em;margin-left:.05em;
  animation:spin 9s linear infinite;transform-origin:50% 50%;
}
@keyframes spin{to{transform:rotate(360deg)}}
.hero p{color:var(--muted);margin:0 auto;max-width:40em;font-size:1rem}
.chips{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:18px}
.chip{
  display:inline-flex;align-items:center;gap:6px;font-size:.78rem;font-weight:650;
  padding:7px 13px;border-radius:999px;border:1px solid var(--border);
  background:var(--surface);color:var(--text2);
}
.chip svg{width:13px;height:13px;fill:none;stroke:var(--ok);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}

/* Tabs */
.tabs-wrap{display:flex;justify-content:center;margin:0 0 24px}
.tabs{
  display:flex;gap:5px;padding:5px;
  background:var(--surface);border:1px solid var(--border);border-radius:999px;
  box-shadow:var(--shadow-sm);
}
.tab{
  border:0;background:transparent;cursor:pointer;
  padding:11px 28px;border-radius:999px;font-weight:700;font-size:.94rem;
  color:var(--muted);transition:all .22s var(--ease);
  display:flex;align-items:center;gap:8px;
}
.tab svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.tab[aria-selected="true"]{
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  color:#fff;box-shadow:0 8px 26px -8px var(--accent);
}
.tab:hover:not([aria-selected="true"]){color:var(--text)}

/* Drop zone */
.drop{
  position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
  padding:46px 22px;border-radius:var(--radius);
  border:2px dashed var(--border2);
  background:var(--surface);
  cursor:pointer;text-align:center;overflow:hidden;
  transition:all .25s var(--ease);
}
.drop::before{
  content:"";position:absolute;inset:0;
  background:radial-gradient(420px 240px at 50% 0%, var(--glow1), transparent 70%);
  opacity:0;transition:opacity .3s var(--ease);pointer-events:none;
}
.drop:hover,.drop.over{border-color:var(--accent);background:var(--surface2)}
.drop:hover::before,.drop.over::before{opacity:1}
.drop.over{transform:scale(1.008)}
.drop input{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.drop .icon{
  width:68px;height:68px;border-radius:20px;display:grid;place-items:center;
  background:linear-gradient(140deg,color-mix(in srgb,var(--accent) 24%,transparent),color-mix(in srgb,var(--accent2) 18%,transparent));
  border:1px solid var(--border);transition:transform .3s var(--ease);
}
.drop:hover .icon{transform:translateY(-3px) scale(1.04)}
.drop .icon svg{width:28px;height:28px;fill:none;stroke:var(--accent);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.drop strong{font-size:1.25rem;font-weight:750;letter-spacing:-.015em}
.drop span.sub{color:var(--muted);font-size:.92rem;max-width:34em}

/* Cards */
.card{
  margin-top:18px;padding:16px;border-radius:var(--radius);
  background:var(--surface);border:1px solid var(--border);
  box-shadow:var(--shadow-sm);
  animation:rise .35s var(--ease);
}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.card-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px;flex-wrap:wrap}
.card-name{font-weight:700;font-size:.95rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:70%}
.card-meta{color:var(--muted);font-size:.8rem;font-variant-numeric:tabular-nums}
.badge{
  display:inline-flex;align-items:center;gap:6px;font-size:.76rem;font-weight:700;
  padding:5px 11px;border-radius:999px;border:1px solid var(--border);
  background:var(--surface2);color:var(--text2);white-space:nowrap;
}
.badge.ok{color:var(--ok);border-color:color-mix(in srgb,var(--ok) 36%,transparent);background:color-mix(in srgb,var(--ok) 10%,transparent)}
.badge.warn{color:var(--warn);border-color:color-mix(in srgb,var(--warn) 36%,transparent);background:color-mix(in srgb,var(--warn) 10%,transparent)}
.badge.err{color:var(--danger);border-color:color-mix(in srgb,var(--danger) 36%,transparent);background:color-mix(in srgb,var(--danger) 10%,transparent)}

/* Compare slider */
.compare{
  position:relative;border-radius:14px;overflow:hidden;background:#000;
  user-select:none;-webkit-user-select:none;touch-action:none;cursor:ew-resize;
  box-shadow:inset 0 0 0 1px var(--border);line-height:0;
}
.compare img{display:block;width:100%;height:auto;pointer-events:none}
.compare .after{position:absolute;inset:0;clip-path:inset(0 0 0 var(--pos,50%))}
.compare .after img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.compare .handle{
  position:absolute;top:0;bottom:0;left:var(--pos,50%);width:2px;background:#fff;
  transform:translateX(-1px);box-shadow:0 0 0 1px rgba(0,0,0,.35),0 0 16px rgba(255,255,255,.5);
  pointer-events:none;
}
.compare .handle::after{
  content:"";position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
  width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.94);
  box-shadow:0 4px 16px rgba(0,0,0,.4);
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23111' stroke-width='2' stroke-linecap='round'%3E%3Cpath d='M9 6l-4 6 4 6M15 6l4 6-4 6'/%3E%3C/svg%3E");
  background-size:18px;background-repeat:no-repeat;background-position:center;
}
.compare .lbl{
  position:absolute;top:10px;font-size:.68rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;
  padding:4px 9px;border-radius:999px;background:rgba(0,0,0,.58);color:#fff;
  backdrop-filter:blur(6px);pointer-events:none;
}
.compare .lbl.l{left:10px}
.compare .lbl.r{right:10px}

/* Video stage */
.video-stage{
  position:relative;border-radius:16px;overflow:hidden;background:#000;
  box-shadow:inset 0 0 0 1px var(--border);line-height:0;
}
.video-stage canvas,.video-stage video{display:block;width:100%;height:auto}
.video-stage.pick canvas{cursor:crosshair;outline:3px solid var(--warn);outline-offset:-3px}
.video-bar{
  position:absolute;left:0;right:0;bottom:0;padding:16px 14px 12px;
  background:linear-gradient(transparent,rgba(0,0,0,.78));
  display:flex;align-items:center;gap:10px;color:#fff;font-size:.84rem;
}
.progress{flex:1;height:6px;border-radius:999px;background:rgba(255,255,255,.22);overflow:hidden}
.progress i{display:block;height:100%;width:0%;border-radius:999px;
  background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width .16s linear}
.pct{font-variant-numeric:tabular-nums;font-weight:750;min-width:42px;text-align:right}
.stage-tag{
  position:absolute;top:12px;left:12px;font-size:.78rem;font-weight:750;
  padding:5px 12px;border-radius:999px;background:rgba(0,0,0,.62);color:#fff;
  backdrop-filter:blur(6px);pointer-events:none;
}
.stage-tag.good{background:var(--accent);color:#fff}
.stage-tag.pick{background:var(--warn);color:#111}

/* Actions & Buttons */
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.btn{
  display:inline-flex;align-items:center;justify-content:center;gap:8px;
  min-height:44px;padding:11px 20px;border-radius:12px;border:1px solid var(--border);
  background:var(--surface2);color:var(--text);font-weight:700;font-size:.92rem;
  cursor:pointer;transition:all .18s var(--ease);text-decoration:none;
}
.btn:hover{background:var(--surface3);border-color:var(--border2);transform:translateY(-1px)}
.btn:active{transform:translateY(0)}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none}
.btn svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.btn.primary{
  border-color:transparent;color:#fff;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  box-shadow:0 10px 26px -12px var(--accent);
}
.btn.primary:hover{filter:brightness(1.08)}
.btn.ghost{background:transparent}
.btn.sm{min-height:38px;padding:8px 14px;font-size:.85rem;border-radius:10px}
.btn.warn{background:color-mix(in srgb,var(--warn) 22%,var(--surface2));border-color:color-mix(in srgb,var(--warn) 45%,transparent);color:var(--warn)}

/* Alerts */
.alert{
  display:flex;gap:11px;align-items:flex-start;padding:14px 15px;border-radius:var(--radius-sm);
  margin-top:16px;border:1px solid var(--border);background:var(--surface);
  font-size:.88rem;color:var(--text2);
}
.alert svg{width:18px;height:18px;flex:none;margin-top:1px;stroke:var(--warn);fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.alert.ok svg{stroke:var(--ok)}
.alert.err svg{stroke:var(--danger)}

/* Footer */
.foot{margin-top:56px;padding-top:24px;border-top:1px solid var(--border);color:var(--muted);font-size:.83rem;line-height:1.7}
.foot p{margin:0 0 8px}
.foot strong{color:var(--text2)}

/* Toast */
#toast{
  position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);
  background:rgba(15,18,28,.94);color:#fff;border:1px solid var(--border2);
  padding:11px 18px;border-radius:999px;font-size:.88rem;font-weight:650;
  opacity:0;pointer-events:none;transition:all .25s var(--ease);z-index:999;
  box-shadow:var(--shadow);max-width:88vw;text-align:center;
}
#toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

dialog{
  border:1px solid var(--border);border-radius:var(--radius);padding:14px;
  background:var(--bg);color:var(--text);max-width:min(94vw,760px);box-shadow:var(--shadow);
}
dialog::backdrop{background:rgba(6,8,16,.8);backdrop-filter:blur(4px)}
dialog img{display:block;max-width:100%;max-height:74svh;border-radius:10px;margin:0 auto}
dialog p{margin:12px 4px 8px;font-size:.85rem;color:var(--muted);text-align:center}

@media (max-width:560px){
  .hero{padding:18px 0 16px}
  .drop{padding:36px 16px}
  .tab{padding:10px 20px;font-size:.88rem}
  .actions{flex-direction:column}
  .actions .btn{width:100%}
}
@media (prefers-reduced-motion:reduce){
  *{animation-duration:.01ms!important;transition-duration:.01ms!important}
  .hero h1 .spark{animation:none}
}
</style>
</head>
<body>

<div class="wrap">
  <header class="topbar">
    <div class="brand">
      <span class="logo" aria-hidden="true">
        <svg viewBox="0 0 24 24"><path d="M12 1C12.9 8 16 11.1 23 12 16 12.9 12.9 16 12 23 11.1 16 8 12.9 1 12 8 11.1 11.1 8 12 1Z"/></svg>
      </span>
      <span>SW StarRemover<small>Gemini watermark cleaner</small></span>
    </div>
    <button class="icon-btn" id="themeBtn" aria-label="Toggle theme">
      <svg class="icon-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.2 4.2l1.6 1.6M18.2 18.2l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.2 19.8l1.6-1.6M18.2 5.8l1.6-1.6"/></svg>
      <svg class="icon-moon" viewBox="0 0 24 24"><path d="M20.5 14.3A8.6 8.6 0 1 1 9.7 3.5a6.9 6.9 0 0 0 10.8 10.8Z"/></svg>
    </button>
  </header>

  <section class="hero">
    <h1>Remove the Gemini <span class="grad">star</span><svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0C12.9 7.2 16.8 11.1 24 12 16.8 12.9 12.9 16.8 12 24 11.1 16.8 7.2 12.9 0 12 7.2 11.1 11.1 7.2 12 0Z" fill="var(--gold)"/></svg></h1>
    <p>Clean the sparkle mark from your own Gemini &amp; Nano-Banana images and videos. Everything runs on your device — no uploads, no accounts, no internet.</p>
    <div class="chips">
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>100% private</span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>Images &amp; video</span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>No install</span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>Free forever</span>
    </div>
  </section>

  <div class="tabs-wrap">
    <div class="tabs" role="tablist" aria-label="Media type">
      <button class="tab" role="tab" id="tab-image" aria-selected="true" data-tab="image">
        <svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="m3.5 17 5-4.5 4 3.5 3-2.5 5 4"/></svg>
        Images
      </button>
      <button class="tab" role="tab" id="tab-video" aria-selected="false" data-tab="video">
        <svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="13" height="13" rx="2.5"/><path d="m16 10.5 5.5-3v9l-5.5-3z"/></svg>
        Videos
      </button>
    </div>
  </div>

  <!-- IMAGE PANEL -->
  <section id="panel-image" class="panel" role="tabpanel" aria-labelledby="tab-image">
    <label class="drop" id="dropImage">
      <input id="fileImage" type="file" accept="image/png,image/jpeg,image/webp,image/avif" multiple>
      <span class="icon" aria-hidden="true">
        <svg viewBox="0 0 24 24"><path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5"/><path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11A2.5 2.5 0 0 0 20 18.5V15"/></svg>
      </span>
      <strong>Drop your images here</strong>
      <span class="sub">or click to choose &nbsp;·&nbsp; PNG, JPG, WEBP, AVIF &nbsp;·&nbsp; one or many</span>
    </label>
    <div id="imageResults"></div>
  </section>

  <!-- VIDEO PANEL -->
  <section id="panel-video" class="panel" role="tabpanel" aria-labelledby="tab-video" hidden>
    <label class="drop" id="dropVideo">
      <input id="fileVideo" type="file" accept="video/mp4,video/webm,video/quicktime,video/x-matroska">
      <span class="icon" aria-hidden="true">
        <svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="13" height="13" rx="2.5"/><path d="m16 10.5 5.5-3v9l-5.5-3z"/></svg>
      </span>
      <strong>Drop your videos here</strong>
      <span class="sub">or click to choose &nbsp;·&nbsp; MP4, WEBM, MOV &nbsp;·&nbsp; real-time frame-by-frame removal</span>
    </label>
    <div id="videoResults"></div>
    <div class="alert" id="videoHint">
      <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>
      <span><strong>Video tip:</strong> Keep this screen open while processing. Video renders in real time with original audio preserved. If the star is in an unusual corner, tap <strong>Pick watermark spot</strong> and touch the star on the preview.</span>
    </div>
  </section>

  <footer class="foot">
    <p><strong>Output</strong> — images are saved as lossless PNG at original resolution; videos are saved as WebM/MP4 with audio intact. The hidden SynthID mark inside the file is not touched.</p>
    <p><strong>Ethics</strong> — use this on pictures/videos you made yourself. If AI made it, say so when you post.</p>
    <p>SW StarRemover · All-in-One Offline Edition · Built for Termux + GitHub Actions</p>
  </footer>
</div>

<div id="toast"></div>
<dialog id="viewer">
  <img id="viewImg" alt="Cleaned preview">
  <p>Press and hold (or right-click) to save, or use the Save button in the card.</p>
  <div class="actions" style="justify-content:center">
    <button class="btn ghost sm" id="closeView">Close</button>
  </div>
</dialog>

<script>
"use strict";
/* =====================================================================
   SW StarRemover Engine — Exact Alpha Unblend + Multi-Corner + Video
   ===================================================================== */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

function toast(msg) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.remove('show'), 2600);
}

/* ---- Exact WM_B64 maps (extracted from original file if available) ---- */
/*__WM_B64_INJECT__*/

const WM_BASE = (() => {
  const dec = s => {
    const b = atob(s), u = new Float32Array(b.length);
    for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i) / 255;
    return u;
  };
  const list = [];
  if (typeof WM_B64 === 'object' && WM_B64) {
    if (WM_B64.a48)   list.push({ id: 'a48',   n: 48, a: dec(WM_B64.a48) });
    if (WM_B64.a96)   list.push({ id: 'a96',   n: 96, a: dec(WM_B64.a96) });
    if (WM_B64.a96b)  list.push({ id: 'a96b',  n: 96, a: dec(WM_B64.a96b) });
    if (WM_B64.a36v2) list.push({ id: 'a36v2', n: 36, a: dec(WM_B64.a36v2) });
  }
  // Analytical super-ellipse astroid fallback (always available for any size)
  const makeAstroid = (n, p = 0.68, peak = 0.5) => {
    const a = new Float32Array(n * n), cx = n / 2, cy = n / 2, R = n / 2;
    const SS = 3;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      let acc = 0;
      for (let sy = 0; sy < SS; sy++) for (let sx = 0; sx < SS; sx++) {
        const ux = (x + (sx + .5) / SS - cx) / R;
        const uy = (y + (sy + .5) / SS - cy) / R;
        const d = Math.pow(Math.abs(ux), p) + Math.pow(Math.abs(uy), p);
        if (d <= 1) acc += 1;
        else {
          // soft glow outside the 4-point core
          const r2 = ux * ux + uy * uy;
          acc += Math.max(0, 0.16 * Math.exp(-r2 * 5.5));
        }
      }
      a[y * n + x] = (acc / (SS * SS)) * peak;
    }
    return a;
  };
  list.push({ id: 'astroid48',  n: 48,  a: makeAstroid(48) });
  list.push({ id: 'astroid96',  n: 96,  a: makeAstroid(96) });
  list.push({ id: 'astroid36',  n: 36,  a: makeAstroid(36) });
  list.push({ id: 'astroid64',  n: 64,  a: makeAstroid(64) });
  list.push({ id: 'astroid128', n: 128, a: makeAstroid(128) });
  return list;
})();

const wmCache = new Map();
function wmTemplate(base, size, fx, fy) {
  const key = base.id + '|' + size + '|' + fx + '|' + fy;
  if (wmCache.has(key)) return wmCache.get(key);
  const n = base.n, f = n / size;
  const W = Math.ceil(size + Math.max(fx, fy)) + 1;
  const weights = off => {
    const L = [];
    for (let x = 0; x < W; x++) {
      const u0 = (x - off) * f, u1 = (x + 1 - off) * f, row = [];
      for (let i = Math.max(0, Math.floor(u0)); i < Math.min(n, Math.ceil(u1)); i++) {
        const ov = Math.min(u1, i + 1) - Math.max(u0, i);
        if (ov > 1e-6) row.push(i, ov / f);
      }
      L.push(row);
    }
    return L;
  };
  const WX = weights(fx), WY = weights(fy);
  const a = new Float32Array(W * W);
  for (let y = 0; y < W; y++) {
    const ry = WY[y];
    for (let x = 0; x < W; x++) {
      const rx = WX[x];
      let acc = 0;
      for (let j = 0; j < ry.length; j += 2) {
        const r = ry[j] * n;
        let s2 = 0;
        for (let i = 0; i < rx.length; i += 2) s2 += base.a[r + rx[i]] * rx[i + 1];
        acc += s2 * ry[j + 1];
      }
      a[y * W + x] = acc;
    }
  }
  const P = [], A = (x, y) => (x < 0 || y < 0 || x >= W || y >= W) ? 0 : a[y * W + x];
  for (let y = -1; y < W; y++) for (let x = -1; x < W; x++) {
    const a0 = A(x, y), ah = A(x + 1, y), av = A(x, y + 1);
    if (y >= 0 && Math.abs(ah - a0) > 0.004) P.push(x, y, x + 1, y, a0, ah);
    if (x >= 0 && Math.abs(av - a0) > 0.004) P.push(x, y, x, y + 1, a0, av);
  }
  const t = { a, W, P: Float32Array.from(P), size, fx, fy };
  if (wmCache.size > 3000) wmCache.clear();
  wmCache.set(key, t);
  return t;
}

function wmScore(G, s, t, x0, y0, g) {
  const P = t.P;
  let num = 0, den = 0;
  const un = (v, a) => {
    a = Math.min(a * g, 0.99);
    return a > 0.002 ? (v - a * 255) / (1 - a) : v;
  };
  for (let k = 0; k < P.length; k += 6) {
    const i0 = (y0 + P[k + 1]) * s + x0 + P[k];
    const i1 = (y0 + P[k + 3]) * s + x0 + P[k + 2];
    const w = Math.abs(P[k + 5] - P[k + 4]);
    const g0 = G[i0], g1 = G[i1];
    num += w * Math.abs(un(g1, P[k + 5]) - un(g0, P[k + 4]));
    den += w * Math.abs(g1 - g0);
  }
  return { r: num / (den + 1e-6), den: den / (P.length / 6 + 1e-6) };
}

function applyExact(data, s, t, ix, iy, g, doOutline) {
  const W = t.W, a = t.a;
  for (let y = 0; y < W; y++) {
    for (let x = 0; x < W; x++) {
      const raw = a[y * W + x] * g;
      if (raw < 0.012) continue;
      const al = Math.min(raw, 0.99);
      const px = ix + x, py = iy + y;
      if (px < 0 || py < 0 || px >= s || py >= s) continue;
      const p = (py * s + px) * 4;
      data[p]     = clamp((data[p]     - al * 255) / (1 - al), 0, 255);
      data[p + 1] = clamp((data[p + 1] - al * 255) / (1 - al), 0, 255);
      data[p + 2] = clamp((data[p + 2] - al * 255) / (1 - al), 0, 255);
    }
  }
  if (doOutline) {
    const A = (x, y) => (x < 0 || y < 0 || x >= W || y >= W) ? 0 : a[y * W + x] * g;
    const band = [];
    for (let y = -1; y <= W; y++) for (let x = -1; x <= W; x++) {
      const gx = (A(x + 1, y) - A(x - 1, y)) / 2;
      const gy = (A(x, y + 1) - A(x, y - 1)) / 2;
      if (Math.hypot(gx, gy) > 0.018) {
        const px = ix + x, py = iy + y;
        if (px >= 2 && py >= 2 && px < s - 2 && py < s - 2) band.push(px, py);
      }
    }
    if (band.length) {
      const R = 2, sr2 = 2 * 20 * 20, ss2 = 2 * (R / 1.5) ** 2;
      const out = new Float32Array(band.length / 2 * 3);
      for (let b = 0; b < band.length; b += 2) {
        const cx = band[b], cy = band[b + 1], c = (cy * s + cx) * 4;
        let s0 = 0, s1 = 0, s2 = 0, ws = 0;
        for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) {
          const q = ((cy + dy) * s + cx + dx) * 4;
          const d0 = data[q] - data[c], d1 = data[q + 1] - data[c + 1], d2 = data[q + 2] - data[c + 2];
          const wt = Math.exp(-(dx * dx + dy * dy) / ss2 - (d0 * d0 + d1 * d1 + d2 * d2) / sr2);
          s0 += data[q] * wt; s1 += data[q + 1] * wt; s2 += data[q + 2] * wt; ws += wt;
        }
        const idx = b / 2 * 3;
        out[idx] = s0 / ws; out[idx + 1] = s1 / ws; out[idx + 2] = s2 / ws;
      }
      for (let b = 0; b < band.length; b += 2) {
        const c = (band[b + 1] * s + band[b]) * 4;
        data[c] = out[b / 2 * 3];
        data[c + 1] = out[b / 2 * 3 + 1];
        data[c + 2] = out[b / 2 * 3 + 2];
      }
    }
  }
}

function boxMean(A, s, r) {
  const W = s + 1, I = new Float64Array(W * W);
  for (let y = 0; y < s; y++) {
    let row = 0;
    for (let x = 0; x < s; x++) {
      row += A[y * s + x];
      I[(y + 1) * W + x + 1] = I[y * W + x + 1] + row;
    }
  }
  const out = new Float32Array(s * s);
  for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) {
    const x0 = Math.max(0, x - r), x1 = Math.min(s, x + r + 1);
    const y0 = Math.max(0, y - r), y1 = Math.min(s, y + r + 1);
    out[y * s + x] = (I[y1 * W + x1] - I[y0 * W + x1] - I[y1 * W + x0] + I[y0 * W + x0]) /
                     ((x1 - x0) * (y1 - y0));
  }
  return out;
}

function findStarBlobs(G, s) {
  const N = s * s, bg = boxMean(G, s, 20);
  const light = new Uint8Array(N);
  let any = false;
  for (let i = 0; i < N; i++) if (G[i] - bg[i] > 7) { light[i] = 1; any = true; }
  if (!any) return [];
  const lab = new Int32Array(N), comps = [], st = [];
  let n = 0;
  for (let i = 0; i < N; i++) if (light[i] && !lab[i]) {
    n++; lab[i] = n; st.push(i);
    let area = 0, x0 = s, y0 = s, x1 = 0, y1 = 0, sx = 0, sy = 0;
    while (st.length) {
      const j = st.pop(), x = j % s, y = (j / s) | 0;
      area++; sx += x; sy += y;
      if (x < x0) x0 = x; if (x > x1) x1 = x;
      if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= s || yy >= s) continue;
        const k = yy * s + xx;
        if (light[k] && !lab[k]) { lab[k] = n; st.push(k); }
      }
    }
    comps.push({ id: n, area, x0, y0, bw: x1 - x0 + 1, bh: y1 - y0 + 1, cx: sx / area, cy: sy / area });
  }
  const out = [];
  for (const c of comps) {
    const m = Math.max(c.bw, c.bh);
    if (c.area < 16 || m > s * 0.75) continue;
    if (Math.abs(c.bw - c.bh) > m * 0.4) continue;
    let interH = 0, interV = 0;
    for (let yy = 0; yy < c.bh; yy++) for (let xx = 0; xx < c.bw; xx++) {
      if (lab[(c.y0 + yy) * s + c.x0 + xx] !== c.id) continue;
      if (lab[(c.y0 + yy) * s + c.x0 + (c.bw - 1 - xx)] === c.id) interH++;
      if (lab[(c.y0 + c.bh - 1 - yy) * s + c.x0 + xx] === c.id) interV++;
    }
    const sym = Math.min(interH, interV) / c.area;
    const fill = c.area / (c.bw * c.bh);
    if (sym < 0.55 || fill < 0.14 || fill > 0.68) continue;
    out.push({ cx: c.cx, cy: c.cy, m, sym, area: c.area });
  }
  out.sort((a, b) => b.sym * b.area - a.sym * a.area);
  return out.slice(0, 5);
}

const WM_SPOTS = [
  [48, 32], [96, 64], [96, 192], [48, 96], [48, 89], [46, 32],
  [36, 96], [64, 48], [128, 64], [48, 64], [96, 128], [192, 128]
];
const WM_GAINS = [0.5, 0.75, 1.0, 1.35, 1.75];

function scoreAt(G, s, base, m, X, Y, g) {
  const ix = Math.floor(X), iy = Math.floor(Y);
  const fx = +(X - ix).toFixed(3), fy = +(Y - iy).toFixed(3);
  if (m < 12 || ix < 1 || iy < 1) return null;
  const t = wmTemplate(base, m, fx, fy);
  if (ix + t.W > s - 1 || iy + t.W > s - 1) return null;
  const sc = wmScore(G, s, t, ix, iy, g);
  if (sc.den < 1.0) return null;
  return { r: sc.r, base, t, ix, iy, g, m, X, Y, fx, fy, W: t.W };
}

function findStarInRegion(G, s, hint) {
  const seeds = [];
  for (const [m, gap] of WM_SPOTS) {
    if (m + gap + 2 < s) seeds.push({ mode: 'corner', m, gap });
  }
  for (const b of findStarBlobs(G, s)) {
    seeds.push({ mode: 'center', cx: b.cx, cy: b.cy, m0: Math.max(12, Math.round(b.m * .85)), m1: Math.min(s - 4, Math.round(b.m * 1.15)), d: 3 });
  }
  if (hint) {
    seeds.push({ mode: 'center', cx: hint.x, cy: hint.y, m0: 14, m1: Math.min(s - 4, 200), d: 6 });
  }
  const pool = [];
  const basesFor = m => WM_BASE.filter(b => b.n === 96 || (b.n === 48 && m <= 76) || (b.n === 36 && m <= 52) || (b.n === 64 && m >= 40 && m <= 90) || (b.n === 128 && m >= 80));

  for (const sd of seeds) {
    if (sd.mode === 'corner') {
      const m = sd.m, gap = sd.gap;
      for (const b of basesFor(m)) {
        for (const g of WM_GAINS) {
          let best = null;
          for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
            const X = s - gap - m + dx, Y = s - gap - m + dy;
            const c = scoreAt(G, s, b, m, X, Y, g);
            if (c && (!best || c.r < best.r)) best = c;
          }
          if (best) pool.push(best);
        }
      }
    } else {
      for (let m = sd.m0; m <= sd.m1; m += Math.max(1, Math.round((sd.m1 - sd.m0) / 24))) {
        for (const b of basesFor(m)) {
          for (const g of WM_GAINS) {
            let best = null;
            for (let dy = -sd.d; dy <= sd.d; dy++) for (let dx = -sd.d; dx <= sd.d; dx++) {
              const X = Math.round(sd.cx - m / 2) + dx;
              const Y = Math.round(sd.cy - m / 2) + dy;
              const c = scoreAt(G, s, b, m, X, Y, g);
              if (c && (!best || c.r < best.r)) best = c;
            }
            if (best) pool.push(best);
          }
        }
      }
    }
  }
  if (!pool.length) return null;
  pool.sort((a, b) => a.r - b.r);
  const top = pool.filter(c => c.r < 0.82).slice(0, 3);
  if (!top.length) return null;

  let best = null;
  for (const c0 of top) {
    let c = c0;
    const tryv = (b, m, X, Y, g) => {
      const r = scoreAt(G, s, b, m, X, Y, g);
      if (r && r.r < c.r) c = r;
    };
    for (let pass = 0; pass < 2; pass++) {
      const b1 = c;
      for (let dm = -1.5; dm <= 1.5; dm += 0.5) tryv(b1.base, b1.m + dm, b1.X - dm / 2, b1.Y - dm / 2, b1.g);
      const b2 = c;
      for (let dx = -0.75; dx <= 0.75; dx += 0.25) tryv(b2.base, b2.m, b2.X + dx, b2.Y, b2.g);
      const b3 = c;
      for (let dy = -0.75; dy <= 0.75; dy += 0.25) tryv(b3.base, b3.m, b3.X, b3.Y + dy, b3.g);
      const b4 = c;
      for (let dg = -0.08; dg <= 0.08; dg += 0.02) tryv(b4.base, b4.m, b4.X, b4.Y, +(b4.g + dg).toFixed(3));
    }
    if (!best || c.r < best.r) best = c;
  }
  if (!best || best.r > 0.62) return null;
  return best;
}

function inpaintRegion(data, s, blob) {
  const N = s * s, mask = new Uint8Array(N), r = Math.max(3, blob.m * 0.52);
  for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) {
    if (Math.hypot(x - blob.cx, y - blob.cy) <= r) mask[y * s + x] = 1;
  }
  const C = [new Float32Array(N), new Float32Array(N), new Float32Array(N)];
  for (let i = 0; i < N; i++) { C[0][i] = data[i * 4]; C[1][i] = data[i * 4 + 1]; C[2][i] = data[i * 4 + 2]; }
  const known = new Uint8Array(N);
  let left = 0;
  for (let i = 0; i < N; i++) { known[i] = mask[i] ? 0 : 1; if (mask[i]) left++; }
  let guard = 0;
  while (left > 0 && guard++ < 300) {
    const front = [];
    for (let i = 0; i < N; i++) {
      if (known[i]) continue;
      const x = i % s, y = (i / s) | 0;
      let a0 = 0, a1 = 0, a2 = 0, ws = 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue;
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= s || yy >= s) continue;
        const k = yy * s + xx;
        if (!known[k]) continue;
        const wt = (dx && dy) ? 0.7 : 1;
        ws += wt; a0 += C[0][k] * wt; a1 += C[1][k] * wt; a2 += C[2][k] * wt;
      }
      if (ws) front.push(i, a0 / ws, a1 / ws, a2 / ws);
    }
    if (!front.length) break;
    for (let f = 0; f < front.length; f += 4) {
      const i = front[f];
      C[0][i] = front[f + 1]; C[1][i] = front[f + 2]; C[2][i] = front[f + 3];
      known[i] = 1; left--;
    }
  }
  const idx = [];
  for (let i = 0; i < N; i++) if (mask[i]) idx.push(i);
  for (let it = 0; it < 20; it++) {
    for (const i of idx) {
      const x = i % s, y = (i / s) | 0;
      let v0 = 0, v1 = 0, v2 = 0, k = 0;
      if (x > 0)     { v0 += C[0][i - 1]; v1 += C[1][i - 1]; v2 += C[2][i - 1]; k++; }
      if (x < s - 1) { v0 += C[0][i + 1]; v1 += C[1][i + 1]; v2 += C[2][i + 1]; k++; }
      if (y > 0)     { v0 += C[0][i - s]; v1 += C[1][i - s]; v2 += C[2][i - s]; k++; }
      if (y < s - 1) { v0 += C[0][i + s]; v1 += C[1][i + s]; v2 += C[2][i + s]; k++; }
      C[0][i] = v0 / k; C[1][i] = v1 / k; C[2][i] = v2 / k;
    }
  }
  for (const i of idx) { data[i * 4] = C[0][i]; data[i * 4 + 1] = C[1][i]; data[i * 4 + 2] = C[2][i]; }
}

function wmBoxSize(w, h) {
  const mn = Math.min(w, h);
  return Math.min(mn, Math.max(160, Math.round(mn * 0.32)), 380);
}

/* Process one corner region of size s */
function processRegion(data, s, hint, lossy) {
  const N = s * s, G = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const p = i * 4;
    G[i] = 0.299 * data[p] + 0.587 * data[p + 1] + 0.114 * data[p + 2];
  }
  const f = findStarInRegion(G, s, hint);
  if (f) {
    const doOutline = lossy || Math.abs(f.m - Math.round(f.m)) > 0.01 || f.r > 0.25;
    applyExact(data, s, f.t, f.ix, f.iy, f.g, doOutline);
    return {
      ok: true, method: 'exact', base: f.base, t: f.t, m: f.m,
      ix: f.ix, iy: f.iy, g: f.g, fx: f.fx, fy: f.fy,
      cx: f.X + f.m / 2, cy: f.Y + f.m / 2, r: f.r,
      box: [f.ix, f.iy, f.ix + f.t.W - 1, f.iy + f.t.W - 1]
    };
  }
  const blobs = findStarBlobs(G, s);
  if (blobs.length) {
    const b = blobs[0];
    inpaintRegion(data, s, b);
    return {
      ok: true, method: 'fill', m: b.m, cx: b.cx, cy: b.cy,
      box: [Math.max(0, Math.round(b.cx - b.m)), Math.max(0, Math.round(b.cy - b.m)),
            Math.min(s - 1, Math.round(b.cx + b.m)), Math.min(s - 1, Math.round(b.cy + b.m))]
    };
  }
  if (hint) {
    inpaintRegion(data, s, { cx: hint.x, cy: hint.y, m: Math.max(22, s * 0.16) });
    return { ok: true, method: 'fill', m: 30, cx: hint.x, cy: hint.y, box: [0, 0, s - 1, s - 1] };
  }
  return { ok: false };
}

/* Process all 4 corners on a full canvas; returns best result */
function removeStarFromCanvas(canvas, hintGlobal, lossy) {
  const w = canvas.width, h = canvas.height;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const s = wmBoxSize(w, h);
  const corners = [
    { id: 'BR', bx: w - s, by: h - s },
    { id: 'BL', bx: 0,     by: h - s },
    { id: 'TR', bx: w - s, by: 0 },
    { id: 'TL', bx: 0,     by: 0 }
  ];
  let bestRes = null, bestScore = 1e9, bestCorner = null, bestData = null;

  const order = hintGlobal ? [...corners].sort((a, b) => {
    const da = Math.hypot((hintGlobal.x - (a.bx + s / 2)), (hintGlobal.y - (a.by + s / 2)));
    const db = Math.hypot((hintGlobal.x - (b.bx + s / 2)), (hintGlobal.y - (b.by + s / 2)));
    return da - db;
  }) : corners;

  for (const c of order) {
    const reg = ctx.getImageData(c.bx, c.by, s, s);
    const localHint = hintGlobal && (hintGlobal.x >= c.bx && hintGlobal.x < c.bx + s && hintGlobal.y >= c.by && hintGlobal.y < c.by + s)
      ? { x: hintGlobal.x - c.bx, y: hintGlobal.y - c.by } : null;
    const copy = new Uint8ClampedArray(reg.data);
    const res = processRegion(reg.data, s, localHint, lossy);
    if (!res.ok) continue;
    const score = res.method === 'exact' ? res.r : 0.7;
    if (score < bestScore) {
      bestScore = score;
      bestRes = { ...res, corner: c.id, bx: c.bx, by: c.by, s };
      bestData = reg;
      bestCorner = c;
      if (score < 0.35 && !hintGlobal) break;
    }
    if (hintGlobal && localHint && res.ok) break;
  }
  if (bestRes && bestData) {
    ctx.putImageData(bestData, bestRes.bx, bestRes.by);
    return bestRes;
  }
  return { ok: false };
}

/* Fast per-frame apply using locked params on corner region */
function applyLockedFrame(ctx, s, bx, by, params) {
  const reg = ctx.getImageData(bx, by, s, s);
  if (params.method === 'exact') {
    const doOut = params.doOutline;
    applyExact(reg.data, s, params.t, params.ix, params.iy, params.g, doOut);
  } else {
    inpaintRegion(reg.data, s, { cx: params.cx, cy: params.cy, m: params.m });
  }
  ctx.putImageData(reg, bx, by);
}

/* =====================================================================
   FILE SAVING (Android WebView chunked bridge + browser fallback)
   ===================================================================== */
async function saveBlobToDevice(blob, filename) {
  if (window.Android && window.Android.startFile) {
    try {
      const CHUNK = 512 * 1024;
      const buf = await blob.arrayBuffer();
      const bytes = new Uint8Array(buf);
      window.Android.startFile(filename, blob.type || 'application/octet-stream', bytes.length);
      for (let i = 0; i < bytes.length; i += CHUNK) {
        const slice = bytes.subarray(i, Math.min(i + CHUNK, bytes.length));
        let bin = '';
        for (let j = 0; j < slice.length; j++) bin += String.fromCharCode(slice[j]);
        window.Android.appendChunk(btoa(bin));
      }
      window.Android.finishFile();
      return true;
    } catch (e) {
      console.error(e);
      toast('Save failed: ' + e.message);
      return false;
    }
  }
  // Browser download fallback
  const a = document.createElement('a');
  const url = URL.createObjectURL(blob);
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 5000);
  return true;
}
window.saveBlobToDevice = saveBlobToDevice;

/* =====================================================================
   ZIP WRITER
   ===================================================================== */
function crc32(buf) {
  const T = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    T[i] = c >>> 0;
  }
  let c = 0xFFFFFFFF;
  for (let i = 0; i < buf.length; i++) c = T[(c ^ buf[i]) & 0xFF] ^ (c >>> 8);
  return (c ^ 0xFFFFFFFF) >>> 0;
}
function makeZip(entries) {
  const enc = new TextEncoder(), parts = [], central = [];
  let offset = 0;
  for (const e of entries) {
    const nameB = enc.encode(e.name), crc = crc32(e.data), size = e.data.length;
    const lh = new Uint8Array(30 + nameB.length), dv = new DataView(lh.buffer);
    dv.setUint32(0, 0x04034b50, true); dv.setUint16(4, 20, true); dv.setUint16(6, 0x0800, true);
    dv.setUint16(8, 0, true); dv.setUint32(14, crc, true);
    dv.setUint32(18, size, true); dv.setUint32(22, size, true);
    dv.setUint16(26, nameB.length, true); lh.set(nameB, 30);
    parts.push(lh, e.data);
    const cd = new Uint8Array(46 + nameB.length), cdv = new DataView(cd.buffer);
    cdv.setUint32(0, 0x02014b50, true); cdv.setUint16(4, 20, true); cdv.setUint16(6, 20, true);
    cdv.setUint16(8, 0x0800, true); cdv.setUint32(16, crc, true);
    cdv.setUint32(20, size, true); cdv.setUint32(24, size, true);
    cdv.setUint16(28, nameB.length, true); cdv.setUint32(42, offset, true);
    cd.set(nameB, 46);
    central.push(cd);
    offset += lh.length + size;
  }
  const cdSize = central.reduce((a, b) => a + b.length, 0);
  const eocd = new Uint8Array(22), ev = new DataView(eocd.buffer);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true); ev.setUint32(12, cdSize, true);
  ev.setUint32(16, offset, true);
  return new Blob([...parts, ...central, eocd], { type: 'application/zip' });
}

/* =====================================================================
   IMAGE PIPELINE & UI
   ===================================================================== */
let imageCount = 0;
const imageResults = $('#imageResults');

function wireCompare(el) {
  const set = pct => el.style.setProperty('--pos', clamp(pct, 0, 100) + '%');
  let dragging = false;
  const move = e => {
    if (!dragging) return;
    const r = el.getBoundingClientRect();
    set(((e.clientX - r.left) / r.width) * 100);
  };
  el.addEventListener('pointerdown', e => {
    dragging = true; el.setPointerCapture(e.pointerId); move(e);
  });
  el.addEventListener('pointermove', move);
  el.addEventListener('pointerup', () => dragging = false);
  el.addEventListener('pointercancel', () => dragging = false);
}

async function processSingleImage(file, card, hintGlobal) {
  const badge = card.querySelector('.badge');
  badge.className = 'badge';
  badge.textContent = 'Processing…';

  const bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  const w = bitmap.width, h = bitmap.height;
  const canvas = document.createElement('canvas');
  canvas.width = w; canvas.height = h;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0);
  bitmap.close?.();

  const t0 = performance.now();
  const lossy = /jpe?g|webp|avif/i.test(file.type);
  const res = removeStarFromCanvas(canvas, hintGlobal, lossy);
  const ms = Math.round(performance.now() - t0);

  const blob = await new Promise(r => canvas.toBlob(r, 'image/png'));
  const url = URL.createObjectURL(blob);

  card._blob = blob;
  card._cleanUrl = url;
  card._canvas = canvas;
  card._file = file;

  const compare = card.querySelector('.compare');
  card.querySelector('.before').src = card._beforeUrl;
  card.querySelector('.after img').src = url;
  compare.hidden = false;
  card.querySelector('.actions').hidden = false;

  if (res.ok) {
    badge.className = 'badge ok';
    badge.textContent = res.method === 'exact' ? 'Star removed · ' + ms + ' ms' : 'Smoothed · ' + ms + ' ms';
  } else {
    badge.className = 'badge warn';
    badge.textContent = 'No star auto-detected';
  }
  return res;
}

function makeImageCard(file) {
  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML =
    '<div class="card-head">' +
      '<span class="card-name"></span>' +
      '<span class="badge">Working…</span>' +
    '</div>' +
    '<div class="compare" style="--pos:50%" hidden>' +
      '<img class="before" alt="Original">' +
      '<div class="after"><img alt="Cleaned"></div>' +
      '<div class="handle"></div>' +
      '<span class="lbl l">Before</span><span class="lbl r">After</span>' +
    '</div>' +
    '<div class="actions" hidden>' +
      '<button class="btn primary" data-act="save">' +
        '<svg viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>' +
        'Save PNG</button>' +
      '<button class="btn ghost sm" data-act="view">View large</button>' +
      '<button class="btn warn sm" data-act="pick">Pick spot</button>' +
    '</div>';
  card.querySelector('.card-name').textContent = file.name;
  return card;
}

async function handleImages(files) {
  for (const file of files) {
    if (!file.type.startsWith('image/')) continue;
    const card = makeImageCard(file);
    card._beforeUrl = URL.createObjectURL(file);
    imageResults.prepend(card);
    imageCount++;
    wireCompare(card.querySelector('.compare'));

    card.querySelector('[data-act="save"]').onclick = () =>
      saveBlobToDevice(card._blob, file.name.replace(/\.[^.]+$/, '') + '-SW-Clean.png');
    card.querySelector('[data-act="view"]').onclick = () => {
      $('#viewImg').src = card._cleanUrl;
      $('#viewer').showModal();
    };
    card.querySelector('[data-act="pick"]').onclick = () => {
      const compare = card.querySelector('.compare');
      const beforeImg = card.querySelector('.before');
      compare.style.display = 'none';
      const pickWrap = document.createElement('div');
      pickWrap.className = 'video-stage pick';
      pickWrap.style.marginBottom = '12px';
      const c = document.createElement('canvas');
      c.width = card._canvas.width; c.height = card._canvas.height;
      c.getContext('2d').drawImage(beforeImg, 0, 0, c.width, c.height);
      c.style.display = 'block'; c.style.width = '100%';
      const tag = document.createElement('span');
      tag.className = 'stage-tag pick';
      tag.textContent = 'Tap the star on this image';
      pickWrap.appendChild(c); pickWrap.appendChild(tag);
      compare.parentNode.insertBefore(pickWrap, compare);
      const onTap = async e => {
        e.preventDefault();
        const r = c.getBoundingClientRect();
        const hx = Math.round(((e.clientX - r.left) / r.width) * c.width);
        const hy = Math.round(((e.clientY - r.top) / r.height) * c.height);
        pickWrap.remove();
        compare.style.display = '';
        await processSingleImage(file, card, { x: hx, y: hy });
        toast('Applied manual watermark spot');
      };
      c.addEventListener('pointerdown', onTap, { once: true });
    };

    try {
      await processSingleImage(file, card, null);
    } catch (err) {
      card.querySelector('.badge').className = 'badge err';
      card.querySelector('.badge').textContent = 'Failed';
      console.error(err);
    }
  }
  if (imageCount > 1) ensureZipButton();
}

function ensureZipButton() {
  if ($('#zipBtn')) return;
  const bar = document.createElement('div');
  bar.className = 'actions';
  bar.style.justifyContent = 'center';
  bar.innerHTML =
    '<button class="btn primary" id="zipBtn">' +
      '<svg viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>' +
      'Save all as ZIP</button>';
  imageResults.after(bar);
  $('#zipBtn').onclick = async () => {
    const btn = $('#zipBtn');
    btn.disabled = true; btn.textContent = 'Packing…';
    const entries = [];
    const cards = $$('#imageResults .card');
    for (let i = 0; i < cards.length; i++) {
      const b = cards[i]._blob;
      if (!b) continue;
      const name = (cards[i]._file?.name || 'image-' + (i + 1)).replace(/\.[^.]+$/, '') + '-SW-Clean.png';
      entries.push({ name, data: new Uint8Array(await b.arrayBuffer()) });
    }
    if (entries.length) {
      const zip = makeZip(entries);
      await saveBlobToDevice(zip, 'SW-StarRemover-Images.zip');
      toast('ZIP saved to Downloads');
    }
    btn.disabled = false; btn.textContent = 'Save all as ZIP';
  };
}

/* =====================================================================
   VIDEO PIPELINE & UI
   ===================================================================== */
const videoResults = $('#videoResults');
let activeVideoAbort = null;

const VIDEO_MIMES = [
  'video/webm;codecs=vp9,opus',
  'video/webm;codecs=vp8,opus',
  'video/webm;codecs=vp9',
  'video/webm;codecs=vp8',
  'video/webm',
  'video/mp4;codecs=avc1.42E01E,mp4a.40.2',
  'video/mp4;codecs=avc1,mp4a',
  'video/mp4'
];
function pickVideoMime() {
  if (typeof MediaRecorder === 'undefined') return null;
  for (const m of VIDEO_MIMES) {
    try { if (MediaRecorder.isTypeSupported(m)) return m; } catch (_) {}
  }
  return null;
}

async function probeVideoWatermark(video, w, h) {
  const probe = document.createElement('canvas');
  const s = wmBoxSize(w, h);
  probe.width = w; probe.height = h;
  const pctx = probe.getContext('2d', { willReadFrequently: true });
  const duration = isFinite(video.duration) && video.duration > 0 ? video.duration : 0.1;
  const times = [0, duration * 0.25, duration * 0.5, duration * 0.75].filter((t, i, a) => a.indexOf(t) === i);

  let best = null, bestScore = 1e9;
  for (const t of times) {
    try {
      video.currentTime = Math.min(t, Math.max(0, duration - 0.05));
      await new Promise(res => {
        const on = () => { video.removeEventListener('seeked', on); res(); };
        video.addEventListener('seeked', on);
        setTimeout(on, 700);
      });
    } catch (_) {}
    pctx.drawImage(video, 0, 0, w, h);
    const corners = [
      { id: 'BR', bx: w - s, by: h - s },
      { id: 'BL', bx: 0,     by: h - s },
      { id: 'TR', bx: w - s, by: 0 },
      { id: 'TL', bx: 0,     by: 0 }
    ];
    for (const c of corners) {
      const reg = pctx.getImageData(c.bx, c.by, s, s);
      const N = s * s, G = new Float32Array(N);
      for (let i = 0; i < N; i++) {
        const p = i * 4;
        G[i] = 0.299 * reg.data[p] + 0.587 * reg.data[p + 1] + 0.114 * reg.data[p + 2];
      }
      const f = findStarInRegion(G, s, null);
      if (f && f.r < bestScore) {
        bestScore = f.r;
        best = {
          corner: c.id, bx: c.bx, by: c.by, s,
          method: 'exact', base: f.base, m: f.m, ix: f.ix, iy: f.iy, g: f.g,
          fx: f.fx, fy: f.fy, t: wmTemplate(f.base, f.m, f.fx, f.fy),
          doOutline: true, r: f.r
        };
      }
    }
    if (best && bestScore < 0.35) break;
  }
  return best;
}

async function processVideoCard(card, file, manualSpot) {
  if (activeVideoAbort) activeVideoAbort.abort();
  const ctrl = new AbortController();
  activeVideoAbort = ctrl;

  const badge = card.querySelector('.badge');
  const stage = card.querySelector('.video-stage');
  const canvas = card.querySelector('canvas');
  const barWrap = card.querySelector('.video-bar');
  const progEl = card.querySelector('.progress i');
  const pctEl = card.querySelector('.pct');
  const actions = card.querySelector('.actions');
  const statusNote = card.querySelector('.status-note');

  badge.className = 'badge'; badge.textContent = 'Loading video…';
  progEl.style.width = '0%'; pctEl.textContent = '0%';
  barWrap.hidden = false;

  const mime = pickVideoMime();
  if (!mime) {
    badge.className = 'badge err';
    badge.textContent = 'MediaRecorder not supported';
    return;
  }

  const video = document.createElement('video');
  video.preload = 'auto';
  video.playsInline = true;
  video.crossOrigin = 'anonymous';
  video.src = URL.createObjectURL(file);
  await new Promise((res, rej) => {
    video.onloadedmetadata = res;
    video.onerror = () => rej(new Error('Cannot decode video'));
  });

  const w = video.videoWidth, h = video.videoHeight;
  canvas.width = w; canvas.height = h;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(video, 0, 0, w, h);

  let params = null;
  if (manualSpot) {
    const s = wmBoxSize(w, h);
    let corner = { id: 'BR', bx: w - s, by: h - s };
    if (manualSpot.x < w / 2) corner.bx = 0;
    if (manualSpot.y < h / 2) corner.by = 0;
    corner.id = (corner.by === 0 ? 'T' : 'B') + (corner.bx === 0 ? 'L' : 'R');
    const lx = manualSpot.x - corner.bx, ly = manualSpot.y - corner.by;
    const reg = ctx.getImageData(corner.bx, corner.by, s, s);
    const N = s * s, G = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const p = i * 4;
      G[i] = 0.299 * reg.data[p] + 0.587 * reg.data[p + 1] + 0.114 * reg.data[p + 2];
    }
    const f = findStarInRegion(G, s, { x: lx, y: ly });
    if (f) {
      params = {
        corner: corner.id, bx: corner.bx, by: corner.by, s,
        method: 'exact', base: f.base, m: f.m, ix: f.ix, iy: f.iy, g: f.g,
        fx: f.fx, fy: f.fy, t: wmTemplate(f.base, f.m, f.fx, f.fy), doOutline: true, r: f.r
      };
    } else {
      params = {
        corner: corner.id, bx: corner.bx, by: corner.by, s,
        method: 'fill', cx: lx, cy: ly, m: Math.max(24, s * 0.14)
      };
    }
  } else {
    badge.textContent = 'Detecting star…';
    params = await probeVideoWatermark(video, w, h);
  }

  if (params) {
    badge.className = 'badge ok';
    badge.textContent = 'Star found (' + params.corner + ') · rendering…';
    statusNote.textContent = 'Detected Gemini star in ' + params.corner + ' corner. Removing frame-by-frame…';
  } else {
    badge.className = 'badge warn';
    badge.textContent = 'No auto star · tap Pick spot';
    statusNote.textContent = 'Could not auto-detect the star. You can still tap "Pick watermark spot" and touch the star on the preview, or save the video as-is.';
  }

  /* Seek back to 0 */
  video.currentTime = 0;
  await new Promise(res => {
    const on = () => { video.removeEventListener('seeked', on); res(); };
    video.addEventListener('seeked', on);
    setTimeout(on, 500);
  });
  ctx.drawImage(video, 0, 0, w, h);

  /* Capture stream & audio */
  const vStream = canvas.captureStream(30);
  const tracks = [...vStream.getVideoTracks()];
  let audioCtx = null;

  try {
    if (video.captureStream) {
      const raw = video.captureStream();
      raw.getAudioTracks().forEach(tr => tracks.push(tr));
    } else if (video.mozCaptureStream) {
      const raw = video.mozCaptureStream();
      raw.getAudioTracks().forEach(tr => tracks.push(tr));
    }
  } catch (_) {}

  if (tracks.length === 1) {
    try {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const srcNode = audioCtx.createMediaElementSource(video);
      const dest = audioCtx.createMediaStreamDestination();
      srcNode.connect(dest);
      dest.stream.getAudioTracks().forEach(tr => tracks.push(tr));
      await audioCtx.resume();
    } catch (_) {
      audioCtx = null;
    }
  }

  const outStream = new MediaStream(tracks);
  const bitrate = Math.min(30000000, Math.max(5000000, Math.round(w * h * 30 * 0.15)));
  let rec;
  try {
    rec = new MediaRecorder(outStream, { mimeType: mime, videoBitsPerSecond: bitrate });
  } catch (e) {
    rec = new MediaRecorder(outStream);
  }
  const chunks = [];
  rec.ondataavailable = e => { if (e.data && e.data.size) chunks.push(e.data); };
  const stopped = new Promise(res => { rec.onstop = res; });

  const duration = isFinite(video.duration) && video.duration > 0 ? video.duration : 1;
  rec.start(800);
  await video.play().catch(() => {});

  await new Promise(resolve => {
    let raf = 0, done = false;
    const finish = () => {
      if (done) return;
      done = true;
      cancelAnimationFrame(raf);
      resolve();
    };
    const drawFrame = () => {
      if (ctrl.signal.aborted || done) return finish();
      ctx.drawImage(video, 0, 0, w, h);
      if (params) {
        applyLockedFrame(ctx, params.s, params.bx, params.by, params);
      }
      progEl.style.width = Math.min(100, (video.currentTime / duration) * 100).toFixed(1) + '%';
      pctEl.textContent = Math.round(Math.min(100, (video.currentTime / duration) * 100)) + '%';
      if (video.ended) return finish();
      raf = requestAnimationFrame(drawFrame);
    };
    video.onended = finish;
    raf = requestAnimationFrame(drawFrame);
  });

  await new Promise(r => setTimeout(r, 150));
  try { rec.stop(); } catch (_) {}
  await stopped;
  try { video.pause(); } catch (_) {}
  if (audioCtx) { try { await audioCtx.close(); } catch (_) {} }
  URL.revokeObjectURL(video.src);

  const outBlob = new Blob(chunks, { type: mime });
  const ext = mime.includes('mp4') ? 'mp4' : 'webm';
  const outUrl = URL.createObjectURL(outBlob);

  card._videoBlob = outBlob;
  card._videoName = file.name.replace(/\.[^.]+$/, '') + '-SW-Clean.' + ext;

  /* Show processed video in stage */
  stage.innerHTML = '<video controls playsinline src="' + outUrl + '"></video>';
  actions.hidden = false;
  const saveBtn = actions.querySelector('[data-act="save"]');
  saveBtn.disabled = false;

  if (params) {
    badge.className = 'badge ok';
    badge.textContent = 'Done · Star removed (' + ext.toUpperCase() + ')';
    statusNote.textContent = 'Processed ' + (outBlob.size / 1048576).toFixed(1) + ' MB · ' + w + '×' + h + ' · ' + ext.toUpperCase() + '. Ready to save.';
  } else {
    badge.className = 'badge warn';
    badge.textContent = 'Done · Original quality';
    statusNote.textContent = 'No star detected; video saved with original pixels.';
  }
}

async function handleVideo(files) {
  const file = files.find(f => f.type.startsWith('video/'));
  if (!file) return;
  videoResults.innerHTML = '';

  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML =
    '<div class="card-head">' +
      '<span class="card-name"></span>' +
      '<span class="badge">Preparing…</span>' +
    '</div>' +
    '<div class="video-stage">' +
      '<canvas></canvas>' +
      '<span class="stage-tag">Live Preview</span>' +
      '<div class="video-bar">' +
        '<div class="progress"><i></i></div>' +
        '<span class="pct">0%</span>' +
      '</div>' +
    '</div>' +
    '<p class="card-meta status-note" style="margin:10px 2px 0"></p>' +
    '<div class="actions">' +
      '<button class="btn primary" data-act="save" disabled>' +
        '<svg viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg>' +
        'Save Video</button>' +
      '<button class="btn warn sm" data-act="pick">Pick watermark spot</button>' +
      '<button class="btn ghost sm" data-act="rerun">Re-run</button>' +
    '</div>';

  card.querySelector('.card-name').textContent = file.name;
  videoResults.appendChild(card);

  const actions = card.querySelector('.actions');
  actions.querySelector('[data-act="save"]').onclick = () => {
    if (card._videoBlob) {
      saveBlobToDevice(card._videoBlob, card._videoName || 'SW-Clean-Video.webm');
      toast('Saving video to Downloads…');
    }
  };
  actions.querySelector('[data-act="rerun"]').onclick = () => {
    handleVideo([file]);
  };

  /* Wire manual pick before/while running */
  const pickBtn = actions.querySelector('[data-act="pick"]');
  let picking = false;
  pickBtn.onclick = () => {
    const stage = card.querySelector('.video-stage');
    const cv = stage.querySelector('canvas');
    if (!cv) return;
    picking = true;
    stage.classList.add('pick');
    const tag = stage.querySelector('.stage-tag');
    if (tag) { tag.textContent = 'Tap the star on the video'; tag.className = 'stage-tag pick'; }
    if (activeVideoAbort) activeVideoAbort.abort();
    const onTap = async e => {
      if (!picking) return;
      e.preventDefault();
      const r = cv.getBoundingClientRect();
      const hx = Math.round(((e.clientX - r.left) / r.width) * cv.width);
      const hy = Math.round(((e.clientY - r.top) / r.height) * cv.height);
      picking = false;
      stage.classList.remove('pick');
      await processVideoCard(card, file, { x: hx, y: hy });
      toast('Applied star removal at selected spot');
    };
    cv.addEventListener('pointerdown', onTap, { once: true });
  };

  try {
    await processVideoCard(card, file, null);
  } catch (err) {
    card.querySelector('.badge').className = 'badge err';
    card.querySelector('.badge').textContent = 'Video error';
    card.querySelector('.status-note').textContent = err.message || 'Could not process this video.';
    console.error(err);
  }
}

/* =====================================================================
   DROP ZONES, TABS, THEME
   ===================================================================== */
function wireDrop(zone, input, handler) {
  ['dragenter', 'dragover'].forEach(ev =>
    zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.add('over'); })
  );
  ['dragleave', 'dragend'].forEach(ev =>
    zone.addEventListener(ev, () => zone.classList.remove('over'))
  );
  zone.addEventListener('drop', e => {
    e.preventDefault(); zone.classList.remove('over');
    const files = Array.from(e.dataTransfer?.files || []);
    if (files.length) handler(files);
  });
  input.addEventListener('change', () => {
    const files = Array.from(input.files || []);
    if (files.length) handler(files);
    input.value = '';
  });
}

$$('.tab').forEach(t => {
  t.addEventListener('click', () => {
    $$('.tab').forEach(x => x.setAttribute('aria-selected', String(x === t)));
    $$('.panel').forEach(p => { p.hidden = p.id !== 'panel-' + t.dataset.tab; });
  });
});

$('#themeBtn').addEventListener('click', () => {
  const r = document.documentElement;
  r.dataset.theme = r.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('sw-theme', r.dataset.theme); } catch (_) {}
});
try {
  const saved = localStorage.getItem('sw-theme');
  if (saved === 'light' || saved === 'dark') document.documentElement.dataset.theme = saved;
} catch (_) {}

wireDrop($('#dropImage'), $('#fileImage'), handleImages);
wireDrop($('#dropVideo'), $('#fileVideo'), handleVideo);

$('#closeView').addEventListener('click', () => $('#viewer').close());
$('#viewer').addEventListener('click', e => { if (e.target === $('#viewer')) $('#viewer').close(); });

/* In-app browser warning */
(() => {
  const ua = navigator.userAgent || '';
  if (/Instagram|FBAN|FBAV|Line\/|MicroMessenger/i.test(ua)) {
    const el = document.createElement('div');
    el.className = 'alert';
    el.innerHTML =
      '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>' +
      '<span><strong>Open this page in Chrome or Safari first.</strong> In-app browsers often cannot save files.</span>';
    $('.hero').after(el);
  }
})();

/* Legacy anchor download interception for Android bridge */
document.addEventListener('click', e => {
  const a = e.target.closest('a[download]');
  if (!a || !window.Android) return;
  e.preventDefault();
  fetch(a.href).then(r => r.blob()).then(b => saveBlobToDevice(b, a.download || 'download'));
}, true);
</script>
</body>
</html>
"""

HTML = HTML.replace("/*__WM_B64_INJECT__*/", wm_block)
os.makedirs("app/src/main/assets", exist_ok=True)
with open("app/src/main/assets/index.html", "w", encoding="utf-8") as f:
    f.write(HTML)
print("✓ Created unified SW StarRemover index.html:", len(HTML), "bytes")
