#!/usr/bin/env python3
import sys, re

path = sys.argv[1]
html = open(path, 'r', encoding='utf-8').read()

# 1) Make the ZIP anchor part of the DOM so click events bubble
old = """const a = document.createElement('a');
    a.href = URL.createObjectURL(zip);
    a.download = 'starremover-images.zip';
    a.click();"""
new = """const a = document.createElement('a');
    a.href = URL.createObjectURL(zip);
    a.download = 'starremover-images.zip';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);"""
if old in html:
    html = html.replace(old, new)
    print("✓ ZIP anchor patched")
else:
    print("! ZIP anchor pattern not found (already patched?)")

# 2) Append the Android WebView bridge
bridge = r"""
<!-- ===== Android WebView bridge (appended for APK build) ===== -->
<script>
(function () {
  if (!window.Android) return;          // not in the app → ignore

  /* Save any Blob to Android storage via chunked base64 (works for big files) */
  async function saveBlobChunked(blob, filename) {
    const CHUNK = 256 * 1024;
    const buf = await blob.arrayBuffer();
    const bytes = new Uint8Array(buf);
    window.Android.startFile(filename, blob.type || 'application/octet-stream', bytes.length);
    for (let i = 0; i < bytes.length; i += CHUNK) {
      const chunk = bytes.subarray(i, Math.min(i + CHUNK, bytes.length));
      let bin = '';
      for (let j = 0; j < chunk.length; j++) bin += String.fromCharCode(chunk[j]);
      window.Android.appendChunk(btoa(bin));
    }
    window.Android.finishFile();
  }
  window.saveBlobChunked = saveBlobChunked;

  /* Intercept every <a download> click and route through the bridge */
  document.addEventListener('click', async (e) => {
    const a = e.target.closest('a[download]');
    if (!a || !a.href) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    try {
      const blob = await (await fetch(a.href)).blob();
      await saveBlobChunked(blob, a.download || 'download');
    } catch (err) {
      console.error('Save failed:', err);
      alert('Save failed: ' + (err && err.message ? err.message : err));
    }
  }, true);
})();
</script>
"""

if '</body>' in html:
    html = html.replace('</body>', bridge + '</body>', 1)
else:
    html += bridge

open(path, 'w', encoding='utf-8').write(html)
print("✓ Bridge appended. Final size:", len(html), "bytes")
