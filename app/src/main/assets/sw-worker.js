
importScripts('sw-image-core.js');
self.onmessage = function(e){
  const d = e.data || {};
  try {
    if (d.cmd === 'upscale') {
      const res = SWCore.upscaleImageData(d.data, d.w, d.h, d.factor);
      self.postMessage({ id: d.id, ok: true, data: res.data, w: res.w, h: res.h }, [res.data.buffer]);
    } else if (d.cmd === 'ping') {
      self.postMessage({ id: d.id, ok: true, pong: true });
    }
  } catch (err) {
    self.postMessage({ id: d.id, ok: false, error: String(err) });
  }
};
