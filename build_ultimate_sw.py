#!/usr/bin/env python3
import os, sys

ASSETS = "app/src/main/assets"
os.makedirs(ASSETS, exist_ok=True)

def find_file(names):
    for n in names:
        for p in [
            os.path.join("/sdcard/Download", n),
            os.path.join("/storage/emulated/0/Download", n),
            os.path.expanduser("~/storage/downloads/" + n),
            os.path.expanduser("~/" + n),
            os.path.join(ASSETS, n),
        ]:
            if os.path.isfile(p) and os.path.getsize(p) > 1000:
                return p
    return None

img_src = find_file(["gemini-star-remover.html"])
vid_src = find_file(["gemini-star-remover-video.html"])

if not img_src:
    print("❌ /sdcard/Download/gemini-star-remover.html கிடைக்கவில்லை!")
    sys.exit(1)
if not vid_src:
    print("❌ /sdcard/Download/gemini-star-remover-video.html கிடைக்கவில்லை!")
    sys.exit(1)

print("✓ Image engine:", img_src)
print("✓ Video engine:", vid_src)

SW_CSS = r"""
<style id="sw-ultimate-theme">
:root{
  --bg:#0a0b10;
  --surface:rgba(255,255,255,.045);
  --ink:#eef1f7;
  --muted:#8b95ab;
  --line:rgba(255,255,255,.13);
  --accent:#7c5cff;
  --accent-ink:#ffffff;
  --accent2:#37b8ff;
  --ok:#4ade80;
  --warn:#ffb020;
  color-scheme:dark;
}
@media (prefers-color-scheme:light){
  :root:not([data-theme="dark"]){
    --bg:#f5f7fc; --surface:rgba(255,255,255,.82); --ink:#0d1220;
    --muted:#5f6a80; --line:rgba(12,20,40,.15);
    --accent:#5b3df5; --accent-ink:#ffffff; --accent2:#0ea5e9;
    --ok:#16a34a; --warn:#c2740a; color-scheme:light;
  }
}
:root[data-theme="light"]{
  --bg:#f5f7fc; --surface:rgba(255,255,255,.82); --ink:#0d1220;
  --muted:#5f6a80; --line:rgba(12,20,40,.15);
  --accent:#5b3df5; --accent-ink:#ffffff; --accent2:#0ea5e9;
  --ok:#16a34a; --warn:#c2740a; color-scheme:light;
}
html, body {
  background: transparent !important;
  color: var(--ink) !important;
  margin: 0 !important;
  padding: 0 !important;
  overflow-x: hidden !important;
}
main {
  max-width: 100% !important;
  margin: 0 !important;
  padding: 0 0 18px 0 !important;
}
main > h1, main > .lede, main > .note { display: none !important; }
.inapp {
  background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
  color: #fff !important;
  border-radius: 14px !important;
  padding: 13px 16px !important;
  font-size: .88rem !important;
  border: 0 !important;
  margin: 0 0 16px 0 !important;
}
.drop {
  align-items: center !important;
  text-align: center !important;
  justify-content: center !important;
  gap: 12px !important;
  padding: 38px 18px !important;
  border: 2px dashed var(--line) !important;
  border-radius: 22px !important;
  background: var(--surface) !important;
  transition: all .25s cubic-bezier(.4,0,.2,1) !important;
  position: relative !important;
  overflow: hidden !important;
}
.drop:hover, .drop.over {
  border-color: var(--accent) !important;
  background: rgba(255,255,255,.075) !important;
}
.sw-drop-icon {
  width: 64px; height: 64px; border-radius: 19px;
  display: grid; place-items: center;
  background: linear-gradient(140deg, rgba(124,92,255,.25), rgba(55,184,255,.18));
  border: 1px solid var(--line);
  margin: 0 auto 2px auto;
  transition: transform .3s cubic-bezier(.4,0,.2,1);
}
.drop:hover .sw-drop-icon { transform: translateY(-3px) scale(1.04); }
.sw-drop-icon svg {
  width: 27px; height: 27px; fill: none; stroke: var(--accent);
  stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;
}
.drop strong {
  font-size: 1.3rem !important;
  font-weight: 750 !important;
  letter-spacing: -.015em !important;
  color: var(--ink) !important;
}
.drop span {
  color: var(--muted) !important;
  font-size: .9rem !important;
}
ul { gap: 18px !important; }
li {
  background: var(--surface) !important;
  border: 1px solid var(--line) !important;
  border-radius: 22px !important;
  padding: 16px !important;
  box-shadow: 0 12px 34px rgba(0,0,0,.3) !important;
  color: var(--ink) !important;
}
.loupe {
  background: #000 !important;
  box-shadow: 0 0 0 3px var(--surface), 0 0 0 5px var(--line) !important;
}
.loupe.pick {
  box-shadow: 0 0 0 3px var(--surface), 0 0 0 5px var(--warn) !important;
}
.stage {
  background: #000 !important;
  border-radius: 16px !important;
  box-shadow: inset 0 0 0 1px var(--line) !important;
}
.stage.pick { outline: 3px solid var(--warn) !important; outline-offset: -3px !important; }
.name { color: var(--ink) !important; font-weight: 700 !important; }
.status { color: var(--muted) !important; }
.status.ok { color: var(--ok) !important; }
.status.warn { color: var(--warn) !important; }
.tag {
  background: rgba(0,0,0,.68) !important;
  color: #fff !important;
  backdrop-filter: blur(6px);
  font-weight: 700 !important;
  padding: 5px 13px !important;
  font-size: .8rem !important;
}
.stage .tag.good, .loupe .tag.good {
  background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
  color: #fff !important;
}
.track {
  background: rgba(255,255,255,.16) !important;
  height: 6px !important;
  border-radius: 999px !important;
}
.track i {
  background: linear-gradient(90deg, var(--accent), var(--accent2)) !important;
  border-radius: 999px !important;
}
button, .primary, .ghost {
  border-radius: 12px !important;
  font-weight: 700 !important;
  transition: all .18s ease !important;
  min-height: 44px !important;
  padding: 10px 18px !important;
  font-size: .92rem !important;
}
.primary {
  background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
  color: #fff !important;
  border: 0 !important;
  box-shadow: 0 8px 24px -10px var(--accent) !important;
}
.primary:hover { filter: brightness(1.08); }
.ghost {
  background: rgba(255,255,255,.07) !important;
  color: var(--ink) !important;
  border: 1px solid var(--line) !important;
}
.ghost:hover { background: rgba(255,255,255,.13) !important; }
button[disabled] { opacity: .42 !important; cursor: not-allowed !important; }
dialog {
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  background: var(--bg) !important;
  color: var(--ink) !important;
  box-shadow: 0 24px 70px rgba(0,0,0,.65) !important;
}
dialog::backdrop { background: rgba(6,8,16,.82) !important; backdrop-filter: blur(4px); }
dialog p { color: var(--muted) !important; }
.actions {
  gap: 8px !important;
  justify-content: center !important;
  margin-top: 8px !important;
}
.bar {
  margin: 18px 0 10px !important;
}
.bar p { color: var(--muted) !important; }
</style>
"""

BRIDGE_TEMPLATE = r"""
<script id="sw-android-bridge">
(function(){
  var ENGINE = "__ENGINE_ID__";

  /* Theme init & sync */
  try {
    var savedTheme = localStorage.getItem('sw-theme') || 'dark';
    document.documentElement.dataset.theme = savedTheme;
  } catch(e) {}

  /* Capture all created Blob URLs so saving is instant & reliable */
  var _origCreate = URL.createObjectURL ? URL.createObjectURL.bind(URL) : null;
  var _blobs = new Map();
  if (_origCreate) {
    URL.createObjectURL = function(obj) {
      var url = _origCreate(obj);
      try {
        if (obj && (obj instanceof Blob || obj instanceof File)) {
          _blobs.set(url, obj);
          if (_blobs.size > 60) {
            var k = _blobs.keys().next().value;
            _blobs.delete(k);
          }
        }
      } catch(e) {}
      return url;
    };
  }

  async function saveBlobChunked(blob, filename) {
    if (window.Android && window.Android.startFile) {
      var CHUNK = 256 * 1024;
      var buf = await blob.arrayBuffer();
      var bytes = new Uint8Array(buf);
      window.Android.startFile(filename, blob.type || 'application/octet-stream', bytes.length);
      for (var i = 0; i < bytes.length; i += CHUNK) {
        var slice = bytes.subarray(i, Math.min(i + CHUNK, bytes.length));
        var bin = '';
        for (var j = 0; j < slice.length; j++) bin += String.fromCharCode(slice[j]);
        window.Android.appendChunk(btoa(bin));
        if (i % (1024 * 1024) < CHUNK) await new Promise(function(r){ setTimeout(r, 0); });
      }
      window.Android.finishFile();
      return true;
    }
    var a = document.createElement('a');
    var url = _origCreate ? _origCreate(blob) : URL.createObjectURL(blob);
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function(){ try{ URL.revokeObjectURL(url); }catch(e){} }, 6000);
    return true;
  }
  window.saveBlobToDevice = saveBlobChunked;
  window.saveBlob = saveBlobChunked;

  async function resolveAnchorBlob(a) {
    if (!a) return null;
    var href = a.href;
    if (_blobs.has(href)) return _blobs.get(href);
    if (href && href.indexOf('blob:') === 0) {
      try {
        var r = await fetch(href);
        return await r.blob();
      } catch(e) {}
    }
    return null;
  }

  /* Intercept user taps on <a download> */
  document.addEventListener('click', async function(e){
    var a = e.target && e.target.closest ? e.target.closest('a[download]') : null;
    if (!a || !a.href || !window.Android) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    var blob = await resolveAnchorBlob(a);
    if (blob) await saveBlobChunked(blob, a.download || 'download');
    else if (window.Android.toast) window.Android.toast('Could not read blob to save');
  }, true);

  /* Intercept programmatic a.click() on detached anchors */
  var origClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function() {
    var self = this;
    if (self.download && self.href && window.Android) {
      resolveAnchorBlob(self).then(function(blob){
        if (blob) saveBlobChunked(blob, self.download || 'download');
      });
      return;
    }
    return origClick.apply(this, arguments);
  };

  /* Auto-height reporting to parent shell */
  var resizeTimer = null;
  function postHeight() {
    var h = Math.max(
      document.body ? document.body.scrollHeight : 0,
      document.documentElement ? document.documentElement.scrollHeight : 0
    );
    if (h > 0) {
      window.parent.postMessage({ type: 'sw-height', engine: ENGINE, height: h + 26 }, '*');
    }
  }
  function scheduleHeight() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(postHeight, 70);
  }

  window.addEventListener('message', function(ev){
    var d = ev.data || {};
    if (d.type === 'sw-theme' && d.theme) {
      document.documentElement.dataset.theme = d.theme;
    }
    if (d.type === 'sw-measure') {
      postHeight();
    }
  });

  window.addEventListener('DOMContentLoaded', function(){
    postHeight();
    setTimeout(postHeight, 350);
    try {
      if (window.ResizeObserver) {
        new ResizeObserver(scheduleHeight).observe(document.documentElement);
        if (document.body) new ResizeObserver(scheduleHeight).observe(document.body);
      }
      if (window.MutationObserver && document.body) {
        new MutationObserver(scheduleHeight).observe(document.body, {
          childList: true, subtree: true, attributes: true
        });
      }
    } catch(e) {}
  });
  window.addEventListener('load', function(){ setTimeout(postHeight, 200); });
  setInterval(postHeight, 1200);
})();
</script>
"""

def patch_engine(src_path, out_path, engine_id, is_video):
    html = open(src_path, "r", encoding="utf-8", errors="ignore").read()

    # Title
    html = html.replace("<title>Gemini Star Remover</title>",
                        "<title>SW StarRemover - Images</title>")
    html = html.replace("<title>Gemini Star Remover for Videos</title>",
                        "<title>SW StarRemover - Videos</title>")

    # Dropzone text & icon
    if is_video:
        icon = '<span class="sw-drop-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="13" height="13" rx="2.5"/><path d="m16 10.5 5.5-3v9l-5.5-3z"/></svg></span>'
        html = html.replace("<strong>Add your video here</strong>",
                            icon + "<strong>Drop your videos here</strong>")
        html = html.replace("<span>tap to choose, or drop it here · one or many</span>",
                            '<span class="sub">or click to choose · MP4, WEBM, MOV · frame-by-frame Mediabunny engine</span>')
    else:
        icon = '<span class="sw-drop-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5"/><path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11A2.5 2.5 0 0 0 20 18.5V15"/></svg></span>'
        html = html.replace("<strong>Add your photo here</strong>",
                            icon + "<strong>Drop your images here</strong>")
        html = html.replace("<span>tap to choose, or drop it here · one or many</span>",
                            '<span class="sub">or click to choose · PNG, JPG, WEBP, AVIF · one or many</span>')

    bridge = BRIDGE_TEMPLATE.replace("__ENGINE_ID__", engine_id)
    inject = SW_CSS + bridge

    if "</head>" in html:
        html = html.replace("</head>", inject + "</head>", 1)
    else:
        html = inject + html

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("✓ Patched ->", out_path, f"({len(html)} bytes)")

patch_engine(img_src, os.path.join(ASSETS, "image.html"), "image", False)
patch_engine(vid_src, os.path.join(ASSETS, "video.html"), "video", True)

SHELL_HTML = r"""<!doctype html>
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
  --border:rgba(255,255,255,.09);
  --border2:rgba(255,255,255,.17);
  --text:#eef1f7;
  --text2:#b9c2d4;
  --muted:#8b95ab;
  --accent:#7c5cff;
  --accent2:#37b8ff;
  --gold:#ffc457;
  --ok:#4ade80;
  --ease:cubic-bezier(.4,0,.2,1);
  color-scheme:dark;
}
:root[data-theme="light"]{
  --bg:#f5f7fc;
  --glow1:rgba(124,92,255,.16);
  --glow2:rgba(55,184,255,.14);
  --surface:rgba(255,255,255,.8);
  --surface2:rgba(12,20,40,.04);
  --border:rgba(12,20,40,.1);
  --border2:rgba(12,20,40,.2);
  --text:#0d1220;
  --text2:#354059;
  --muted:#5f6a80;
  --accent:#5b3df5;
  --accent2:#0ea5e9;
  --gold:#d99b12;
  --ok:#16a34a;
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
.wrap{max-width:920px;margin:0 auto;padding:0 16px 60px}

.topbar{
  position:sticky;top:0;z-index:50;
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding:12px 16px;margin:0 -16px 4px;
  background:color-mix(in srgb, var(--bg) 84%, transparent);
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

.hero{padding:22px 0 18px;text-align:center}
.hero h1{
  font-size:clamp(1.95rem,7vw,3.05rem);
  line-height:1.05;font-weight:850;letter-spacing:-.035em;margin:0 0 12px;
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
.hero p{color:var(--muted);margin:0 auto;max-width:40em;font-size:.98rem}
.chips{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:16px}
.chip{
  display:inline-flex;align-items:center;gap:6px;font-size:.77rem;font-weight:650;
  padding:7px 13px;border-radius:999px;border:1px solid var(--border);
  background:var(--surface);color:var(--text2);
}
.chip svg{width:13px;height:13px;fill:none;stroke:var(--ok);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}

.tabs-wrap{display:flex;justify-content:center;margin:0 0 20px}
.tabs{
  display:flex;gap:5px;padding:5px;
  background:var(--surface);border:1px solid var(--border);border-radius:999px;
}
.tab{
  border:0;background:transparent;cursor:pointer;
  padding:11px 28px;border-radius:999px;font-weight:700;font-size:.93rem;
  color:var(--muted);transition:all .22s var(--ease);
  display:flex;align-items:center;gap:8px;
}
.tab svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.tab[aria-selected="true"]{
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  color:#fff;box-shadow:0 8px 26px -8px var(--accent);
}
.tab:hover:not([aria-selected="true"]){color:var(--text)}

.panel{position:relative}
.engine-frame{
  width:100%;border:0;display:block;background:transparent;
  min-height:220px;
}

.foot{margin-top:44px;padding-top:22px;border-top:1px solid var(--border);color:var(--muted);font-size:.83rem;line-height:1.7}
.foot p{margin:0 0 8px}
.foot strong{color:var(--text2)}

@media (max-width:560px){
  .hero{padding:16px 0 14px}
  .tab{padding:10px 20px;font-size:.87rem}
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

  <section id="panel-image" class="panel" role="tabpanel" aria-labelledby="tab-image">
    <iframe id="frameImage" class="engine-frame" src="image.html" title="Image remover"></iframe>
  </section>

  <section id="panel-video" class="panel" role="tabpanel" aria-labelledby="tab-video" hidden>
    <iframe id="frameVideo" class="engine-frame" src="video.html" title="Video remover"></iframe>
  </section>

  <footer class="foot">
    <p><strong>Output</strong> — images are saved as lossless PNG at original resolution; videos are encoded with Mediabunny (WebCodecs) keeping original size, length and sound. The hidden SynthID mark inside the file is not touched.</p>
    <p><strong>Ethics</strong> — use this on pictures/videos you made yourself. If AI made it, say so when you post.</p>
    <p>SW StarRemover · Ultimate All-in-One Offline Edition · Built for Termux + GitHub Actions</p>
  </footer>
</div>

<script>
(function(){
  var root = document.documentElement;
  var tabImage = document.getElementById('tab-image');
  var tabVideo = document.getElementById('tab-video');
  var panelImage = document.getElementById('panel-image');
  var panelVideo = document.getElementById('panel-video');
  var frameImage = document.getElementById('frameImage');
  var frameVideo = document.getElementById('frameVideo');
  var themeBtn = document.getElementById('themeBtn');

  try {
    var saved = localStorage.getItem('sw-theme');
    if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
  } catch(e) {}

  function syncTheme(theme) {
    root.dataset.theme = theme;
    try { localStorage.setItem('sw-theme', theme); } catch(e) {}
    [frameImage, frameVideo].forEach(function(f){
      try { f.contentWindow.postMessage({ type: 'sw-theme', theme: theme }, '*'); } catch(e) {}
    });
  }

  themeBtn.addEventListener('click', function(){
    syncTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');
  });

  function setTab(tab) {
    var isImg = tab === 'image';
    tabImage.setAttribute('aria-selected', String(isImg));
    tabVideo.setAttribute('aria-selected', String(!isImg));
    panelImage.hidden = !isImg;
    panelVideo.hidden = isImg;
    var active = isImg ? frameImage : frameVideo;
    try { active.contentWindow.postMessage({ type: 'sw-measure' }, '*'); } catch(e) {}
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
  tabImage.addEventListener('click', function(){ setTab('image'); });
  tabVideo.addEventListener('click', function(){ setTab('video'); });

  window.addEventListener('message', function(ev){
    var d = ev.data || {};
    if (d.type === 'sw-height' && d.engine) {
      var fr = d.engine === 'image' ? frameImage : frameVideo;
      if (fr && d.height > 120) {
        fr.style.height = d.height + 'px';
      }
    }
  });

  [frameImage, frameVideo].forEach(function(f){
    f.addEventListener('load', function(){
      try {
        f.contentWindow.postMessage({ type: 'sw-theme', theme: root.dataset.theme }, '*');
        f.contentWindow.postMessage({ type: 'sw-measure' }, '*');
      } catch(e) {}
    });
  });
})();
</script>
</body>
</html>
"""

with open(os.path.join(ASSETS, "index.html"), "w", encoding="utf-8") as f:
    f.write(SHELL_HTML)
print("✓ Created unified SW StarRemover shell index.html")
