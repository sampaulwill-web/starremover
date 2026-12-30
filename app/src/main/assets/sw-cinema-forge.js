/* SW StarRemover v3.5 CINEMA FORGE — Offline Video Studio Engine */
(function (global) {
  'use strict';

  const CF = (global.SWCinemaForge = {});

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
  function fmtTime(sec) {
    sec = Math.max(0, Number(sec) || 0);
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    const d = Math.floor((sec - Math.floor(sec)) * 10);
    return String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0') + '.' + d;
  }
  function fmtMB(bytes) {
    if (!bytes || bytes <= 0) return '0 MB';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(0) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  }
  function even(n) {
    n = Math.max(2, Math.round(n));
    return n % 2 === 0 ? n : n - 1;
  }

  function loadVideoMeta(fileOrBlob) {
    return new Promise((resolve, reject) => {
      const url = URL.createObjectURL(fileOrBlob);
      const v = document.createElement('video');
      v.muted = true;
      v.playsInline = true;
      v.preload = 'metadata';
      v.src = url;
      const timer = setTimeout(() => { URL.revokeObjectURL(url); reject(new Error('Metadata timeout')); }, 10000);
      v.onloadedmetadata = () => {
        clearTimeout(timer);
        const info = {
          duration: isFinite(v.duration) && v.duration > 0 ? v.duration : 5,
          width: v.videoWidth || 1280,
          height: v.videoHeight || 720,
          url: url,
          video: v
        };
        resolve(info);
      };
      v.onerror = () => {
        clearTimeout(timer);
        URL.revokeObjectURL(url);
        reject(new Error('Could not decode video'));
      };
    });
  }

  function seekVideo(v, t) {
    return new Promise((resolve) => {
      const target = clamp(t, 0, Math.max(0, (v.duration || 0) - 0.02));
      if (Math.abs(v.currentTime - target) < 0.015 && v.readyState >= 2) {
        resolve();
        return;
      }
      let done = false;
      const fin = () => { if (!done) { done = true; v.removeEventListener('seeked', fin); resolve(); } };
      v.addEventListener('seeked', fin);
      setTimeout(fin, 1200);
      try { v.currentTime = target; } catch (e) { fin(); }
    });
  }

  async function extractFilmstrip(fileOrBlob, count) {
    count = count || 10;
    const meta = await loadVideoMeta(fileOrBlob);
    const v = meta.video;
    const dur = meta.duration;
    const thumbs = [];
    const tw = 128;
    const th = Math.max(48, Math.round((meta.height / meta.width) * tw));
    const c = document.createElement('canvas');
    c.width = tw;
    c.height = th;
    const ctx = c.getContext('2d');
    for (let i = 0; i < count; i++) {
      const t = count > 1 ? (dur * i) / (count - 1) : 0;
      await seekVideo(v, Math.min(dur - 0.05, t + 0.04));
      ctx.drawImage(v, 0, 0, tw, th);
      thumbs.push({ time: t, dataUrl: c.toDataURL('image/jpeg', 0.65) });
    }
    URL.revokeObjectURL(meta.url);
    c.width = 1; c.height = 1;
    return { thumbs, duration: dur, width: meta.width, height: meta.height };
  }

  function pickRecorderMime(hasAudio) {
    if (typeof MediaRecorder === 'undefined') return '';
    const candidates = hasAudio
      ? [
          'video/mp4;codecs=avc1.42E01E,mp4a.40.2',
          'video/mp4;codecs=avc1,mp4a.40.2',
          'video/mp4',
          'video/webm;codecs=vp9,opus',
          'video/webm;codecs=vp8,opus',
          'video/webm'
        ]
      : [
          'video/mp4;codecs=avc1.42E01E',
          'video/mp4',
          'video/webm;codecs=vp9',
          'video/webm;codecs=vp8',
          'video/webm'
        ];
    for (let i = 0; i < candidates.length; i++) {
      try {
        if (MediaRecorder.isTypeSupported(candidates[i])) return candidates[i];
      } catch (e) {}
    }
    return '';
  }

  // Draw source video/canvas onto destination canvas with aspect-fit ('cover' or 'contain')
  function drawFitted(ctx, src, sw, sh, dw, dh, fitMode) {
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, dw, dh);
    const sr = sw / Math.max(1, sh);
    const dr = dw / Math.max(1, dh);
    let rw = dw, rh = dh, rx = 0, ry = 0;
    if (fitMode === 'contain') {
      if (sr > dr) { rw = dw; rh = dw / sr; ry = (dh - rh) / 2; }
      else { rh = dh; rw = dh * sr; rx = (dw - rw) / 2; }
    } else {
      // cover (fill frame cleanly for Reels/Shorts/YouTube)
      if (sr > dr) { rh = dh; rw = dh * sr; rx = (dw - rw) / 2; }
      else { rw = dw; rh = dw / sr; ry = (dh - rh) / 2; }
    }
    ctx.drawImage(src, rx, ry, rw, rh);
  }

  // Render transition between prevFrameCanvas and currFrameCanvas at progress p in [0..1]
  function renderTransition(ctx, prevC, currC, w, h, type, p) {
    p = clamp(p, 0, 1);
    if (type === 'crossfade') {
      ctx.globalAlpha = 1;
      ctx.drawImage(prevC, 0, 0, w, h);
      ctx.globalAlpha = p;
      ctx.drawImage(currC, 0, 0, w, h);
      ctx.globalAlpha = 1;
    } else if (type === 'fadeblack') {
      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, w, h);
      if (p < 0.5) {
        ctx.globalAlpha = 1 - p * 2;
        ctx.drawImage(prevC, 0, 0, w, h);
      } else {
        ctx.globalAlpha = (p - 0.5) * 2;
        ctx.drawImage(currC, 0, 0, w, h);
      }
      ctx.globalAlpha = 1;
    } else if (type === 'zoom') {
      const sPrev = 1 + p * 0.14;
      ctx.save();
      ctx.globalAlpha = 1 - p;
      ctx.translate(w / 2, h / 2);
      ctx.scale(sPrev, sPrev);
      ctx.drawImage(prevC, -w / 2, -h / 2, w, h);
      ctx.restore();

      const sCurr = 1.12 - p * 0.12;
      ctx.save();
      ctx.globalAlpha = p;
      ctx.translate(w / 2, h / 2);
      ctx.scale(sCurr, sCurr);
      ctx.drawImage(currC, -w / 2, -h / 2, w, h);
      ctx.restore();
      ctx.globalAlpha = 1;
    } else if (type === 'slide') {
      const offset = Math.round(w * p);
      ctx.drawImage(prevC, -offset, 0, w, h);
      ctx.drawImage(currC, w - offset, 0, w, h);
    } else {
      ctx.drawImage(currC, 0, 0, w, h);
    }
  }

  // Compute target dimensions for aspect preset
  function resolveAspectDims(preset, refW, refH) {
    if (preset === '9:16') return { w: 720, h: 1280 };
    if (preset === '9:16-hd') return { w: 1080, h: 1920 };
    if (preset === '16:9') return { w: 1280, h: 720 };
    if (preset === '16:9-hd') return { w: 1920, h: 1080 };
    if (preset === '1:1') return { w: 1080, h: 1080 };
    // Auto match 1st clip (capped at 1080p for mobile RAM safety)
    const k = Math.min(1, 1920 / Math.max(refW, refH));
    return { w: even(refW * k), h: even(refH * k) };
  }

  // ========================================================================
  // ENGINE 1: VISUAL TIMELINE TRIM EXPORT & SMART COMPRESSOR (MB WebCodecs)
  // ========================================================================
  CF.transcodeRangeMB = async function (opts) {
    const {
      file, MB, startSec, endSec, maxW, maxH, bitrate, fpsLimit,
      cleanStar, settings, onProgress, abortSignal
    } = opts;

    const input = new MB.Input({
      formats: [MB.MP4, MB.WEBM, MB.QTFF].filter(Boolean),
      source: new MB.BlobSource(file)
    });
    const videoTrack = await Promise.resolve(
      input.getPrimaryVideoTrack ? input.getPrimaryVideoTrack() : (input.getVideoTracks ? input.getVideoTracks()[0] : null)
    );
    if (!videoTrack) throw new Error('No video track found');
    const audioTrack = await Promise.resolve(input.getPrimaryAudioTrack ? input.getPrimaryAudioTrack() : null);

    const srcW = videoTrack.displayWidth || videoTrack.width || 1280;
    const srcH = videoTrack.displayHeight || videoTrack.height || 720;
    const scale = Math.min(1, (maxW || srcW) / srcW, (maxH || srcH) / srcH);
    const outW = even(srcW * scale);
    const outH = even(srcH * scale);

    const duration = videoTrack.duration || 10;
    const tStart = clamp(Number(startSec) || 0, 0, Math.max(0, duration - 0.1));
    const tEnd = (Number(endSec) > tStart) ? Math.min(duration, Number(endSec)) : duration;
    const span = Math.max(0.1, tEnd - tStart);

    const outFmt = new (MB.Mp4OutputFormat || MB.MP4)();
    const target = new MB.BufferTarget();
    const output = new MB.Output({ format: outFmt, target });

    const bps = Math.max(400000, Math.min(25000000, Math.round(bitrate || (outW * outH * 30 * 0.14))));
    let vs = null;
    for (const cfg of [
      { codec: 'avc', bitrate: bps, width: outW, height: outH, framerate: fpsLimit || 30 },
      { codec: 'avc', bitrate: bps, width: outW, height: outH },
      { codec: 'avc', bitrate: bps }
    ]) {
      try { vs = new MB.VideoSampleSource(cfg); break; } catch (e) {}
    }
    if (!vs) throw new Error('H.264 encoder unavailable on this device');
    try { output.addVideoTrack(vs, { frameRate: fpsLimit || 30 }); } catch (e) { output.addVideoTrack(vs); }

    let as = null;
    if (audioTrack) {
      try { as = new MB.EncodedAudioPacketSource(audioTrack.codec); } catch (e) {
        try { as = new MB.EncodedAudioPacketSource({ codec: audioTrack.codec }); } catch (e2) {}
      }
      if (as) { try { output.addAudioTrack(as); } catch (e) {} }
    }

    await output.start();

    const canvas = document.createElement('canvas');
    canvas.width = outW;
    canvas.height = outH;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });

    let starProc = null;
    if (cleanStar && global.SWCore && typeof global.SWCore.makeVideoProcessor === 'function') {
      starProc = global.SWCore.makeVideoProcessor(outW, outH, settings || { preset: 'gemini', regionLock: 'auto' });
    }

    const minDelta = fpsLimit ? (1 / fpsLimit) : 0;
    let lastT = -999;
    let frames = 0;

    const sink = new MB.VideoSampleSink(videoTrack);
    const iter = sink.samples ? sink.samples() : sink;
    for await (const sample of iter) {
      if (abortSignal && abortSignal.aborted) {
        sample.close && sample.close();
        throw new Error('Cancelled');
      }
      const t = sample.timestamp;
      if (t < tStart) { sample.close && sample.close(); continue; }
      if (t > tEnd) { sample.close && sample.close(); break; }
      if (minDelta > 0 && (t - lastT) < minDelta - 0.002) { sample.close && sample.close(); continue; }
      lastT = t;

      let drawn = false;
      try { if (typeof sample.draw === 'function') { sample.draw(ctx, 0, 0, outW, outH); drawn = true; } } catch (e) {}
      if (!drawn) try { if (typeof sample.toCanvas === 'function') { ctx.drawImage(sample.toCanvas(), 0, 0, outW, outH); drawn = true; } } catch (e) {}
      if (!drawn) try { if (sample.image) { ctx.drawImage(sample.image, 0, 0, outW, outH); drawn = true; } } catch (e) {}
      if (!drawn) try { if (typeof sample.toVideoFrame === 'function') { const vf = sample.toVideoFrame(); ctx.drawImage(vf, 0, 0, outW, outH); vf.close && vf.close(); drawn = true; } } catch (e) {}
      const dur = sample.duration || (1 / (fpsLimit || 30));
      sample.close && sample.close();
      if (!drawn) continue;

      if (starProc) {
        try { starProc.process(canvas); } catch (e) {}
      }

      const relT = Math.max(0, t - tStart);
      let ns = null;
      for (const fn of [
        () => new MB.VideoSample(canvas, { timestamp: relT, duration: dur }),
        () => new MB.VideoSample(canvas, { timestamp: relT }),
        () => new MB.VideoSample(canvas)
      ]) {
        try { ns = fn(); if (ns) break; } catch (e) {}
      }
      if (!ns) throw new Error('VideoSample creation failed');
      await Promise.resolve(vs.add(ns));
      ns.close && ns.close();
      frames++;

      if (onProgress && frames % 4 === 0) {
        onProgress(clamp((t - tStart) / span, 0, 0.94), frames);
      }
    }

    if (as && audioTrack) {
      try {
        const asink = new MB.EncodedPacketSink(audioTrack);
        const aiter = asink.packets ? asink.packets() : asink;
        for await (const pkt of aiter) {
          const pt = pkt.timestamp || 0;
          if (pt < tStart) continue;
          if (pt > tEnd) break;
          if (tStart > 0 && typeof pkt.clone === 'function') {
            try { await Promise.resolve(as.add(pkt.clone({ timestamp: pt - tStart }))); continue; } catch (e) {}
          }
          await Promise.resolve(as.add(pkt));
        }
      } catch (e) {}
    }

    if (onProgress) onProgress(0.97, frames);
    await output.finalize();
    canvas.width = 1; canvas.height = 1;
    const buffer = target.buffer;
    if (!buffer || !buffer.byteLength) throw new Error('Empty MP4 output');
    if (onProgress) onProgress(1, frames);
    return { blob: new Blob([buffer], { type: 'video/mp4' }), ext: 'mp4', frames, width: outW, height: outH };
  };

  // ========================================================================
  // ENGINE 2: MULTI-CLIP STITCHER + MP3 AUDIO MIXER (Live Render + Transitions)
  // ========================================================================
  CF.stitchClipsLive = async function (opts) {
    const {
      clips, aspect, fitMode, transition, transDur, cleanStar, settings,
      mp3File, mp3Offset, mp3Volume, clipVolume, fadeOutSec,
      previewCanvas, onProgress, abortSignal
    } = opts;

    if (!clips || !clips.length) throw new Error('Add at least 1 video clip');
    const first = clips[0];
    const dims = resolveAspectDims(aspect || 'auto', first.width || 1280, first.height || 720);
    const W = dims.w, H = dims.h;

    const outCanvas = previewCanvas || document.createElement('canvas');
    outCanvas.width = W;
    outCanvas.height = H;
    const outCtx = outCanvas.getContext('2d', { willReadFrequently: true });

    const currCanvas = document.createElement('canvas');
    currCanvas.width = W; currCanvas.height = H;
    const currCtx = currCanvas.getContext('2d', { willReadFrequently: true });

    const prevCanvas = document.createElement('canvas');
    prevCanvas.width = W; prevCanvas.height = H;
    const prevCtx = prevCanvas.getContext('2d', { willReadFrequently: true });

    const totalDur = clips.reduce((acc, c) => acc + Math.max(0.2, (c.trimEnd || c.duration) - (c.trimStart || 0)), 0);

    // Prepare WebAudio Mixer (MP3 + optional clip audio)
    const AudioCtx = global.AudioContext || global.webkitAudioContext;
    let actx = null;
    let audioDest = null;
    let mp3Source = null;
    let mp3Gain = null;
    const wantAudio = !!mp3File || (clipVolume > 0.01);

    if (wantAudio && AudioCtx) {
      actx = new AudioCtx();
      if (actx.state === 'suspended') {
        try { await actx.resume(); } catch (e) {}
      }
      audioDest = actx.createMediaStreamDestination();

      if (mp3File) {
        const abuf = await mp3File.arrayBuffer();
        const decoded = await actx.decodeAudioData(abuf.slice(0));
        mp3Source = actx.createBufferSource();
        mp3Source.buffer = decoded;
        mp3Source.loop = true;
        mp3Gain = actx.createGain();
        const vol = clamp(Number(mp3Volume) ?? 0.85, 0, 1);
        mp3Gain.gain.setValueAtTime(vol, actx.currentTime);
        mp3Source.connect(mp3Gain);
        mp3Gain.connect(audioDest);
      }
    }

    const vStream = outCanvas.captureStream(30);
    const tracks = [...vStream.getVideoTracks()];
    if (audioDest && audioDest.stream.getAudioTracks().length) {
      tracks.push(...audioDest.stream.getAudioTracks());
    }
    const mixedStream = new MediaStream(tracks);
    const mime = pickRecorderMime(tracks.length > 1);
    const recOpts = { videoBitsPerSecond: Math.min(14000000, Math.max(3500000, W * H * 6)) };
    if (mime) recOpts.mimeType = mime;

    const recorder = new MediaRecorder(mixedStream, recOpts);
    const chunks = [];
    recorder.ondataavailable = (e) => { if (e.data && e.data.size > 0) chunks.push(e.data); };
    const stopPromise = new Promise((resolve) => {
      recorder.onstop = () => {
        const finalMime = (mime && mime.includes('mp4')) ? 'video/mp4' : 'video/webm';
        const ext = finalMime === 'video/mp4' ? 'mp4' : 'webm';
        resolve({ blob: new Blob(chunks, { type: finalMime }), ext, mime: finalMime, width: W, height: H, duration: totalDur });
      };
    });

    recorder.start(250);
    const startWall = performance.now();

    if (mp3Source && actx) {
      const off = clamp(Number(mp3Offset) || 0, 0, Math.max(0, mp3Source.buffer.duration - 0.5));
      mp3Source.start(actx.currentTime, off);
      if (fadeOutSec > 0 && mp3Gain && totalDur > fadeOutSec + 0.3) {
        const fadeAt = actx.currentTime + Math.max(0.2, totalDur - fadeOutSec);
        mp3Gain.gain.setValueAtTime(clamp(Number(mp3Volume) ?? 0.85, 0, 1), fadeAt);
        mp3Gain.gain.linearRampToValueAtTime(0.001, fadeAt + fadeOutSec);
      }
    }

    let elapsedPrev = 0;
    let hasPrev = false;

    try {
      for (let ci = 0; ci < clips.length; ci++) {
        if (abortSignal && abortSignal.aborted) throw new Error('Cancelled');
        const clip = clips[ci];
        const tStart = clamp(Number(clip.trimStart) || 0, 0, Math.max(0, clip.duration - 0.2));
        const tEnd = (Number(clip.trimEnd) > tStart) ? Math.min(clip.duration, Number(clip.trimEnd)) : clip.duration;
        const clipDur = Math.max(0.2, tEnd - tStart);

        const url = URL.createObjectURL(clip.file);
        const v = document.createElement('video');
        v.playsInline = true;
        v.preload = 'auto';
        v.crossOrigin = 'anonymous';
        v.src = url;
        v.muted = !(clipVolume > 0.01 && actx && audioDest);

        let mediaNode = null;
        let clipGainNode = null;
        if (clipVolume > 0.01 && actx && audioDest) {
          try {
            mediaNode = actx.createMediaElementSource(v);
            clipGainNode = actx.createGain();
            clipGainNode.gain.value = clamp(Number(clipVolume), 0, 1);
            mediaNode.connect(clipGainNode);
            clipGainNode.connect(audioDest);
          } catch (e) { v.muted = true; }
        }

        await new Promise((res, rej) => {
          v.onloadeddata = res;
          v.onerror = () => rej(new Error('Clip load failed: ' + clip.name));
          setTimeout(res, 4000);
        });
        await seekVideo(v, tStart);

        let starProc = null;
        if (cleanStar && global.SWCore && typeof global.SWCore.makeVideoProcessor === 'function') {
          starProc = global.SWCore.makeVideoProcessor(W, H, settings || { preset: 'gemini', regionLock: 'auto' });
        }

        await v.play().catch(() => {});

        await new Promise((resolveClip) => {
          let finished = false;
          const finishClip = () => {
            if (finished) return;
            finished = true;
            try { v.pause(); } catch (e) {}
            prevCtx.drawImage(currCanvas, 0, 0, W, H);
            hasPrev = true;
            resolveClip();
          };

          const drawLoop = () => {
            if (finished) return;
            if (abortSignal && abortSignal.aborted) { finishClip(); return; }
            const curT = v.currentTime || tStart;
            const localElapsed = Math.max(0, curT - tStart);

            drawFitted(currCtx, v, v.videoWidth || W, v.videoHeight || H, W, H, fitMode || 'cover');
            if (starProc) {
              try { starProc.process(currCanvas); } catch (e) {}
            }

            if (hasPrev && transition && transition !== 'none' && localElapsed < (transDur || 0.5)) {
              const p = localElapsed / Math.max(0.1, transDur || 0.5);
              renderTransition(outCtx, prevCanvas, currCanvas, W, H, transition, p);
            } else {
              outCtx.drawImage(currCanvas, 0, 0, W, H);
            }

            if (onProgress) {
              const overall = clamp((elapsedPrev + localElapsed) / Math.max(0.1, totalDur), 0, 0.98);
              const elapsedWall = (performance.now() - startWall) / 1000;
              onProgress(overall, ci + 1, clips.length, elapsedWall);
            }

            if (v.ended || curT >= tEnd - 0.04) {
              finishClip();
              return;
            }
            requestAnimationFrame(drawLoop);
          };
          v.onended = finishClip;
          requestAnimationFrame(drawLoop);
        });

        elapsedPrev += clipDur;
        try { if (mediaNode) mediaNode.disconnect(); if (clipGainNode) clipGainNode.disconnect(); } catch (e) {}
        URL.revokeObjectURL(url);
      }
    } finally {
      try { if (mp3Source) mp3Source.stop(); } catch (e) {}
      try { if (recorder.state !== 'inactive') recorder.stop(); } catch (e) {}
      try { if (actx) actx.close(); } catch (e) {}
      currCanvas.width = 1; currCanvas.height = 1;
      prevCanvas.width = 1; prevCanvas.height = 1;
    }

    if (abortSignal && abortSignal.aborted) throw new Error('Cancelled');
    const result = await stopPromise;
    if (onProgress) onProgress(1, clips.length, clips.length, (performance.now() - startWall) / 1000);
    return result;
  };

  // ========================================================================
  // FAST OFFLINE MP4 STITCHER (No MP3 Audio — Faster-Than-Realtime WebCodecs)
  // ========================================================================
  CF.stitchClipsFastMP4 = async function (opts) {
    const {
      clips, MB, aspect, fitMode, transition, transDur, cleanStar, settings,
      previewCanvas, onProgress, abortSignal
    } = opts;

    const first = clips[0];
    const dims = resolveAspectDims(aspect || 'auto', first.width || 1280, first.height || 720);
    const W = dims.w, H = dims.h;
    const fps = 30;
    const step = 1 / fps;

    const outCanvas = previewCanvas || document.createElement('canvas');
    outCanvas.width = W; outCanvas.height = H;
    const outCtx = outCanvas.getContext('2d', { willReadFrequently: true });

    const currCanvas = document.createElement('canvas');
    currCanvas.width = W; currCanvas.height = H;
    const currCtx = currCanvas.getContext('2d', { willReadFrequently: true });

    const prevCanvas = document.createElement('canvas');
    prevCanvas.width = W; prevCanvas.height = H;
    const prevCtx = prevCanvas.getContext('2d', { willReadFrequently: true });

    const outFmt = new (MB.Mp4OutputFormat || MB.MP4)();
    const target = new MB.BufferTarget();
    const output = new MB.Output({ format: outFmt, target });
    const bps = Math.min(18000000, Math.max(4000000, Math.round(W * H * fps * 0.14)));

    let vs = null;
    for (const cfg of [
      { codec: 'avc', bitrate: bps, width: W, height: H, framerate: fps },
      { codec: 'avc', bitrate: bps, width: W, height: H },
      { codec: 'avc', bitrate: bps }
    ]) {
      try { vs = new MB.VideoSampleSource(cfg); break; } catch (e) {}
    }
    if (!vs) throw new Error('Fast H.264 encoder unavailable');
    try { output.addVideoTrack(vs, { frameRate: fps }); } catch (e) { output.addVideoTrack(vs); }
    await output.start();

    const totalDur = clips.reduce((acc, c) => acc + Math.max(0.2, (c.trimEnd || c.duration) - (c.trimStart || 0)), 0);
    let globalTime = 0;
    let hasPrev = false;
    const startWall = performance.now();

    for (let ci = 0; ci < clips.length; ci++) {
      if (abortSignal && abortSignal.aborted) throw new Error('Cancelled');
      const clip = clips[ci];
      const tStart = clamp(Number(clip.trimStart) || 0, 0, Math.max(0, clip.duration - 0.1));
      const tEnd = (Number(clip.trimEnd) > tStart) ? Math.min(clip.duration, Number(clip.trimEnd)) : clip.duration;

      const input = new MB.Input({
        formats: [MB.MP4, MB.WEBM, MB.QTFF].filter(Boolean),
        source: new MB.BlobSource(clip.file)
      });
      const vTrack = await Promise.resolve(
        input.getPrimaryVideoTrack ? input.getPrimaryVideoTrack() : (input.getVideoTracks ? input.getVideoTracks()[0] : null)
      );
      if (!vTrack) continue;

      let starProc = null;
      if (cleanStar && global.SWCore && typeof global.SWCore.makeVideoProcessor === 'function') {
        starProc = global.SWCore.makeVideoProcessor(W, H, settings || { preset: 'gemini', regionLock: 'auto' });
      }

      const tmpC = document.createElement('canvas');
      tmpC.width = vTrack.displayWidth || vTrack.width || W;
      tmpC.height = vTrack.displayHeight || vTrack.height || H;
      const tmpCtx = tmpC.getContext('2d');

      const sink = new MB.VideoSampleSink(vTrack);
      const iter = sink.samples ? sink.samples() : sink;
      let lastT = -999;
      let firstSampleT = null;

      for await (const sample of iter) {
        if (abortSignal && abortSignal.aborted) { sample.close && sample.close(); throw new Error('Cancelled'); }
        const t = sample.timestamp;
        if (t < tStart) { sample.close && sample.close(); continue; }
        if (t > tEnd) { sample.close && sample.close(); break; }
        if (t - lastT < step - 0.004) { sample.close && sample.close(); continue; }
        lastT = t;
        if (firstSampleT === null) firstSampleT = t;

        let drawn = false;
        try { if (typeof sample.draw === 'function') { sample.draw(tmpCtx, 0, 0, tmpC.width, tmpC.height); drawn = true; } } catch (e) {}
        if (!drawn) try { if (typeof sample.toCanvas === 'function') { tmpCtx.drawImage(sample.toCanvas(), 0, 0, tmpC.width, tmpC.height); drawn = true; } } catch (e) {}
        if (!drawn) try { if (sample.image) { tmpCtx.drawImage(sample.image, 0, 0, tmpC.width, tmpC.height); drawn = true; } } catch (e) {}
        if (!drawn) try { if (typeof sample.toVideoFrame === 'function') { const vf = sample.toVideoFrame(); tmpCtx.drawImage(vf, 0, 0, tmpC.width, tmpC.height); vf.close && vf.close(); drawn = true; } } catch (e) {}
        const dur = sample.duration || step;
        sample.close && sample.close();
        if (!drawn) continue;

        drawFitted(currCtx, tmpC, tmpC.width, tmpC.height, W, H, fitMode || 'cover');
        if (starProc) { try { starProc.process(currCanvas); } catch (e) {} }

        const localT = Math.max(0, t - firstSampleT);
        if (hasPrev && transition && transition !== 'none' && localT < (transDur || 0.5)) {
          renderTransition(outCtx, prevCanvas, currCanvas, W, H, transition, localT / Math.max(0.1, transDur || 0.5));
        } else {
          outCtx.drawImage(currCanvas, 0, 0, W, H);
        }

        let ns = null;
        for (const fn of [
          () => new MB.VideoSample(outCanvas, { timestamp: globalTime, duration: dur }),
          () => new MB.VideoSample(outCanvas, { timestamp: globalTime }),
          () => new MB.VideoSample(outCanvas)
        ]) {
          try { ns = fn(); if (ns) break; } catch (e) {}
        }
        if (ns) {
          await Promise.resolve(vs.add(ns));
          ns.close && ns.close();
        }
        globalTime += dur;
        if (onProgress) onProgress(clamp(globalTime / Math.max(0.1, totalDur), 0, 0.96), ci + 1, clips.length, (performance.now() - startWall) / 1000);
      }
      prevCtx.drawImage(currCanvas, 0, 0, W, H);
      hasPrev = true;
      tmpC.width = 1; tmpC.height = 1;
    }

    await output.finalize();
    currCanvas.width = 1; currCanvas.height = 1;
    prevCanvas.width = 1; prevCanvas.height = 1;
    if (onProgress) onProgress(1, clips.length, clips.length, (performance.now() - startWall) / 1000);
    return { blob: new Blob([target.buffer], { type: 'video/mp4' }), ext: 'mp4', mime: 'video/mp4', width: W, height: H, duration: globalTime };
  };

  CF.fmtTime = fmtTime;
  CF.fmtMB = fmtMB;
  CF.loadVideoMeta = loadVideoMeta;
  CF.seekVideo = seekVideo;
  CF.extractFilmstrip = extractFilmstrip;
  CF.resolveAspectDims = resolveAspectDims;
})(window);
