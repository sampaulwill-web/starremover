path = "app/src/main/assets/index.html"
html = open(path, "r", encoding="utf-8").read()
extra = """
<script>
(function(){
  if (!window.Android) return;
  const origClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function() {
    if (this.download && this.href) {
      const self = this;
      fetch(self.href).then(r => r.blob())
        .then(b => window.saveBlobChunked(b, self.download || 'download'))
        .catch(e => alert('Save failed: ' + e));
      return;
    }
    return origClick.apply(this, arguments);
  };
})();
</script>
"""
if "HTMLAnchorElement.prototype.click" not in html:
    html = html.replace("</body>", extra + "</body>", 1)
    open(path, "w", encoding="utf-8").write(html)
    print("✓ Dynamic download hook added")
else:
    print("✓ Already added")
