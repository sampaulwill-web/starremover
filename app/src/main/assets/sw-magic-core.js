/* SW StarRemover v3.0 MAGIC CORE Engine — 100% Offline, High-Performance */
(function (global) {
  'use strict';
  const M = (global.SWMagic = {});

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  // Flip RGBA crop (s x s) between any corner and BR orientation
  function extractCornerAsBR(px, w, h, bx, by, s, corner) {
    const out = new Uint8ClampedArray(s * s * 4);
    const flipX = corner === 'BL' || corner === 'TL';
    const flipY = corner === 'TR' || corner === 'TL';
    for (let y = 0; y < s; y++) {
      const sy = by + (flipY ? s - 1 - y : y);
      const rowOff = sy * w;
      const dstRow = y * s;
      for (let x = 0; x < s; x++) {
        const sx = bx + (flipX ? s - 1 - x : x);
        const si = (rowOff + sx) * 4;
        const di = (dstRow + x) * 4;
        out[di] = px[si];
        out[di + 1] = px[si + 1];
        out[di + 2] = px[si + 2];
        out[di + 3] = px[si + 3];
      }
    }
    return out;
  }

  function writeBackFromBR(px, w, h, bx, by, s, corner, crop) {
    const flipX = corner === 'BL' || corner === 'TL';
    const flipY = corner === 'TR' || corner === 'TL';
    for (let y = 0; y < s; y++) {
      const sy = by + (flipY ? s - 1 - y : y);
      const rowOff = sy * w;
      const srcRow = y * s;
      for (let x = 0; x < s; x++) {
        const sx = bx + (flipX ? s - 1 - x : x);
        const di = (rowOff + sx) * 4;
        const si = (srcRow + x) * 4;
        px[di] = crop[si];
        px[di + 1] = crop[si + 1];
        px[di + 2] = crop[si + 2];
      }
    }
  }

  function mapCoordFromBR(bx, by, s, corner, cx, cy) {
    const flipX = corner === 'BL' || corner === 'TL';
    const flipY = corner === 'TR' || corner === 'TL';
    return {
      x: Math.round(bx + (flipX ? s - 1 - cx : cx)),
      y: Math.round(by + (flipY ? s - 1 - cy : cy))
    };
  }

  function mapCoordToBR(bx, by, s, corner, gx, gy) {
    const flipX = corner === 'BL' || corner === 'TL';
    const flipY = corner === 'TR' || corner === 'TL';
    return {
      x: Math.round(flipX ? s - 1 - (gx - bx) : gx - bx),
      y: Math.round(flipY ? s - 1 - (gy - by) : gy - by)
    };
  }

  /**
   * True 4-Corner + Multi-Watermark Auto-Detect & Clean
   * cornerMode: 'auto' | 'multi' | 'BR' | 'BL' | 'TR' | 'TL'
   */
  M.detectAndCleanMultiCorner = function (px, w, h, opts) {
    const t0 = performance.now();
    opts = opts || {};
    const cornerMode = opts.cornerMode || 'auto';
    const lossy = !!opts.lossy;
    const hint = opts.hint || null;
    const settings = opts.settings || {};
    const removeBig = opts.removeBigStar;
    const removeSmall = opts.removeSmallStar;

    const mn = Math.min(w, h);
    const cropSize = Math.min(mn, Math.max(340, Math.round(mn * 0.34), 420));
    const allCorners = [
      { id: 'BR', bx: w - cropSize, by: h - cropSize },
      { id: 'BL', bx: 0, by: h - cropSize },
      { id: 'TR', bx: w - cropSize, by: 0 },
      { id: 'TL', bx: 0, by: 0 }
    ];

    const marks = [];
    const needPresetCore =
      (settings.preset && settings.preset !== 'gemini') ||
      !!settings.customMask ||
      (settings.aiInpaintLevel && settings.aiInpaintLevel > 0);

    // 1. If user tapped a specific hint point, test exact removal around hint first
    if (hint) {
      let bestCorner = allCorners[0];
      let bestDist = 1e18;
      for (let i = 0; i < allCorners.length; i++) {
        const c = allCorners[i];
        const d = Math.hypot(hint.x - (c.bx + cropSize / 2), hint.y - (c.by + cropSize / 2));
        if (d < bestDist) {
          bestDist = d;
          bestCorner = c;
        }
      }
      if (bestCorner.id === 'BR') {
        let r = null;
        if (typeof removeBig === 'function') r = removeBig(px, w, h, hint, lossy);
        if ((!r || !r.ok) && typeof removeSmall === 'function') r = removeSmall(px, w, h, hint, lossy);
        if (r && r.ok) {
          marks.push({ corner: 'BR', x: r.x, y: r.y, size: r.size, exact: !!r.exact, method: r.exact ? 'exact' : 'fill' });
          return { ok: true, marks: marks, exact: !!r.exact, x: r.x, y: r.y, size: r.size, timeMs: Math.round(performance.now() - t0) };
        }
      } else {
        const crop = extractCornerAsBR(px, w, h, bestCorner.bx, bestCorner.by, cropSize, bestCorner.id);
        const hBR = mapCoordToBR(bestCorner.bx, bestCorner.by, cropSize, bestCorner.id, hint.x, hint.y);
        let r = null;
        if (typeof removeSmall === 'function') r = removeSmall(crop, cropSize, cropSize, hBR, lossy);
        if (r && r.ok) {
          writeBackFromBR(px, w, h, bestCorner.bx, bestCorner.by, cropSize, bestCorner.id, crop);
          const pt = mapCoordFromBR(bestCorner.bx, bestCorner.by, cropSize, bestCorner.id, r.x, r.y);
          marks.push({ corner: bestCorner.id, x: pt.x, y: pt.y, size: r.size, exact: !!r.exact, method: r.exact ? 'exact' : 'fill' });
          return { ok: true, marks: marks, exact: !!r.exact, x: pt.x, y: pt.y, size: r.size, timeMs: Math.round(performance.now() - t0) };
        }
      }
      return { ok: false, marks: [], timeMs: Math.round(performance.now() - t0) };
    }

    // 2. Non-Gemini presets or custom mask -> delegate to SWCore first
    if (needPresetCore && global.SWCore && typeof global.SWCore.removeStarPixels === 'function') {
      const sCopy = Object.assign({}, settings);
      if (cornerMode !== 'auto' && cornerMode !== 'multi') sCopy.regionLock = cornerMode;
      const rCore = global.SWCore.removeStarPixels(px, w, h, null, lossy, sCopy);
      if (rCore && rCore.ok) {
        const cid = cornerMode !== 'auto' && cornerMode !== 'multi' ? cornerMode : 'BR';
        marks.push({ corner: cid, x: rCore.x, y: rCore.y, size: rCore.size, exact: rCore.method === 'exact', method: rCore.method || 'fill' });
        return { ok: true, marks: marks, exact: rCore.method === 'exact', x: rCore.x, y: rCore.y, size: rCore.size, timeMs: Math.round(performance.now() - t0) };
      }
    }

    // 3. Determine which corners to scan
    let scanList = allCorners;
    if (cornerMode === 'BR' || cornerMode === 'BL' || cornerMode === 'TR' || cornerMode === 'TL') {
      scanList = allCorners.filter(function (c) { return c.id === cornerMode; });
    }

    for (let i = 0; i < scanList.length; i++) {
      const c = scanList[i];
      let res = null;

      if (c.id === 'BR') {
        // Full-image native check for BR (handles both 2K big star & standard small star)
        if (typeof removeBig === 'function') {
          res = removeBig(px, w, h, null, lossy);
        }
        if ((!res || !res.ok) && typeof removeSmall === 'function') {
          res = removeSmall(px, w, h, null, lossy);
        }
        if (res && res.ok) {
          marks.push({
            corner: 'BR',
            x: res.x,
            y: res.y,
            size: res.size,
            exact: !!res.exact,
            method: res.exact ? 'exact' : 'fill'
          });
          if (cornerMode !== 'multi') break;
        }
      } else {
        // Extract corner in BR orientation -> run exact Gemini math -> write back cleanly!
        const crop = extractCornerAsBR(px, w, h, c.bx, c.by, cropSize, c.id);
        let rCrop = null;
        if (typeof removeSmall === 'function') {
          rCrop = removeSmall(crop, cropSize, cropSize, null, lossy);
        }
        // Only accept high-confidence exact or strong symmetrical match on non-BR corners to avoid false positives
        if (rCrop && rCrop.ok && (rCrop.exact || cornerMode === c.id)) {
          writeBackFromBR(px, w, h, c.bx, c.by, cropSize, c.id, crop);
          const pt = mapCoordFromBR(c.bx, c.by, cropSize, c.id, rCrop.x, rCrop.y);
          marks.push({
            corner: c.id,
            x: pt.x,
            y: pt.y,
            size: rCrop.size,
            exact: !!rCrop.exact,
            method: rCrop.exact ? 'exact' : 'fill'
          });
          if (cornerMode !== 'multi') break;
        }
      }
    }

    if (!marks.length) {
      return { ok: false, marks: [], timeMs: Math.round(performance.now() - t0) };
    }
    const primary = marks[0];
    return {
      ok: true,
      marks: marks,
      exact: marks.every(function (m) { return m.exact; }),
      x: primary.x,
      y: primary.y,
      size: primary.size,
      timeMs: Math.round(performance.now() - t0)
    };
  };

  /**
   * High-Speed Offline Magic Brush Pro Inpainting Engine
   * Works on tight padded local ROI around painted strokes -> <120ms even on 12MP photos!
   * mode: 'fast' (Weighted Diffusion + Harmonic Smooth + Film-Grain Match + Feather)
   *     | 'texture' (Exemplar Patch-Match Texture Synthesis + Seam Feather)
   */
  M.inpaintBrushMask = function (px, w, h, fullMask, bbox, mode) {
    const t0 = performance.now();
    if (!bbox) return { ok: false, timeMs: 0 };

    const pad = mode === 'texture' ? 42 : 28;
    const rx0 = Math.max(0, bbox.x0 - pad);
    const ry0 = Math.max(0, bbox.y0 - pad);
    const rx1 = Math.min(w - 1, bbox.x1 + pad);
    const ry1 = Math.min(h - 1, bbox.y1 + pad);
    const rw = rx1 - rx0 + 1;
    const rh = ry1 - ry0 + 1;
    const N = rw * rh;
    if (rw < 3 || rh < 3) return { ok: false, timeMs: 0 };

    const tile = new Float32Array(N * 3);
    const origTile = new Float32Array(N * 3);
    const mask = new Uint8Array(N);
    let maskedCount = 0;

    for (let y = 0; y < rh; y++) {
      const gy = ry0 + y;
      for (let x = 0; x < rw; x++) {
        const gx = rx0 + x;
        const gi = gy * w + gx;
        const ti = y * rw + x;
        const p = gi * 4;
        const t3 = ti * 3;
        tile[t3] = origTile[t3] = px[p];
        tile[t3 + 1] = origTile[t3 + 1] = px[p + 1];
        tile[t3 + 2] = origTile[t3 + 2] = px[p + 2];
        if (fullMask[gi]) {
          mask[ti] = 1;
          maskedCount++;
        }
      }
    }
    if (!maskedCount) return { ok: false, timeMs: 0 };

    // Keep original mask copy for feathering & smoothing
    const origMask = new Uint8Array(mask);

    // Measure surrounding film grain standard deviation (ring 4..14px outside mask)
    const lum = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      lum[i] = 0.299 * origTile[i * 3] + 0.587 * origTile[i * 3 + 1] + 0.114 * origTile[i * 3 + 2];
    }
    let gSum = 0, gSum2 = 0, gCnt = 0;
    for (let y = 2; y < rh - 2; y++) {
      for (let x = 2; x < rw - 2; x++) {
        const ti = y * rw + x;
        if (origMask[ti]) continue;
        // High-pass residual against 4-neighbors
        const avg = 0.25 * (lum[ti - 1] + lum[ti + 1] + lum[ti - rw] + lum[ti + rw]);
        const hp = lum[ti] - avg;
        gSum += hp;
        gSum2 += hp * hp;
        gCnt++;
      }
    }
    const grainSd = gCnt > 16 ? clamp(Math.sqrt(Math.max(0, gSum2 / gCnt - (gSum / gCnt) * (gSum / gCnt))) * 0.85, 0, 14) : 0;

    if (mode === 'texture') {
      // Criminisi-inspired Exemplar Patch-Match with strict time budget (max 1400ms on mobile)
      const patchR = maskedCount > 6000 ? 4 : 3;
      const searchStep = maskedCount > 5000 ? 3 : 2;
      let left = maskedCount;
      let iter = 0;
      const maxIter = Math.min(2400, maskedCount + 200);
      const workMask = new Uint8Array(mask);
      const deadline = performance.now() + 1400;

      while (left > 0 && iter++ < maxIter && performance.now() < deadline) {
        let bestIdx = -1;
        let bestPri = -1;
        for (let y = patchR; y < rh - patchR; y++) {
          for (let x = patchR; x < rw - patchR; x++) {
            const idx = y * rw + x;
            if (!workMask[idx]) continue;
            if (workMask[idx - 1] && workMask[idx + 1] && workMask[idx - rw] && workMask[idx + rw]) continue;
            let known = 0;
            for (let dy = -patchR; dy <= patchR; dy++) {
              const row = (y + dy) * rw;
              for (let dx = -patchR; dx <= patchR; dx++) {
                if (!workMask[row + x + dx]) known++;
              }
            }
            if (known > bestPri) {
              bestPri = known;
              bestIdx = idx;
            }
          }
        }
        if (bestIdx < 0) break;
        const bx = bestIdx % rw;
        const by = (bestIdx / rw) | 0;

        let bestScore = 1e18;
        let bestSX = -1, bestSY = -1;
        for (let sy = patchR; sy < rh - patchR; sy += searchStep) {
          for (let sx = patchR; sx < rw - patchR; sx += searchStep) {
            let valid = true;
            for (let dy = -patchR; dy <= patchR && valid; dy++) {
              const row = (sy + dy) * rw;
              for (let dx = -patchR; dx <= patchR; dx++) {
                if (origMask[row + sx + dx]) { valid = false; break; }
              }
            }
            if (!valid) continue;
            let score = 0;
            for (let dy = -patchR; dy <= patchR; dy++) {
              const r1 = (by + dy) * rw;
              const r2 = (sy + dy) * rw;
              for (let dx = -patchR; dx <= patchR; dx++) {
                const i1 = r1 + bx + dx;
                if (workMask[i1]) continue;
                const i2 = r2 + sx + dx;
                const d0 = tile[i1 * 3] - origTile[i2 * 3];
                const d1 = tile[i1 * 3 + 1] - origTile[i2 * 3 + 1];
                const d2 = tile[i1 * 3 + 2] - origTile[i2 * 3 + 2];
                score += d0 * d0 + d1 * d1 + d2 * d2;
                if (score >= bestScore) break;
              }
              if (score >= bestScore) break;
            }
            if (score < bestScore) {
              bestScore = score;
              bestSX = sx;
              bestSY = sy;
            }
          }
        }

        if (bestSX < 0) break;
        for (let dy = -patchR; dy <= patchR; dy++) {
          const r1 = (by + dy) * rw;
          const r2 = (bestSY + dy) * rw;
          for (let dx = -patchR; dx <= patchR; dx++) {
            const i1 = r1 + bx + dx;
            if (!workMask[i1]) continue;
            const i2 = r2 + bestSX + dx;
            tile[i1 * 3] = origTile[i2 * 3];
            tile[i1 * 3 + 1] = origTile[i2 * 3 + 1];
            tile[i1 * 3 + 2] = origTile[i2 * 3 + 2];
            workMask[i1] = 0;
            left--;
          }
        }
      }

      // If any pixels remained (e.g. near edges or time budget), cleanly finish with diffusion
      if (left > 0) {
        fillDiffusionInPlace(tile, rw, rh, workMask, 14);
      }
      // Subtle 3-pass seam polish along mask boundary
      for (let pass = 0; pass < 3; pass++) {
        for (let y = 1; y < rh - 1; y++) {
          for (let x = 1; x < rw - 1; x++) {
            const i = y * rw + x;
            if (!origMask[i]) continue;
            if (origMask[i - 1] && origMask[i + 1] && origMask[i - rw] && origMask[i + rw]) continue;
            const t3 = i * 3;
            for (let c = 0; c < 3; c++) {
              tile[t3 + c] = 0.25 * (tile[(i - 1) * 3 + c] + tile[(i + 1) * 3 + c] + tile[(i - rw) * 3 + c] + tile[(i + rw) * 3 + c]);
            }
          }
        }
      }
    } else {
      // Fast Smart Harmonic Diffusion + Matched Film Grain
      const workMask = new Uint8Array(mask);
      fillDiffusionInPlace(tile, rw, rh, workMask, 36);

      // Add subtle matched film grain inside mask so it blends naturally with real sensor noise
      if (grainSd > 0.35) {
        let seed = (rw * 73856093 ^ rh * 19349663 ^ maskedCount * 83492791) >>> 0;
        const rnd = function () {
          seed = (seed * 1664525 + 1013904223) >>> 0;
          return (seed / 4294967296) || 1e-9;
        };
        for (let i = 0; i < N; i++) {
          if (!origMask[i]) continue;
          const u1 = rnd(), u2 = rnd();
          const g = Math.sqrt(-2 * Math.log(u1)) * Math.cos(6.2831853 * u2) * grainSd;
          tile[i * 3] = clamp(tile[i * 3] + g, 0, 255);
          tile[i * 3 + 1] = clamp(tile[i * 3 + 1] + g, 0, 255);
          tile[i * 3 + 2] = clamp(tile[i * 3 + 2] + g, 0, 255);
        }
      }
    }

    // Feathered 2px alpha blend back into full RGBA pixel array for invisible edges
    const alpha = new Float32Array(N);
    for (let i = 0; i < N; i++) alpha[i] = origMask[i] ? 1.0 : 0.0;
    const soft = new Float32Array(N);
    for (let y = 1; y < rh - 1; y++) {
      for (let x = 1; x < rw - 1; x++) {
        const i = y * rw + x;
        if (!origMask[i]) continue;
        soft[i] = (
          alpha[i] * 4 +
          alpha[i - 1] + alpha[i + 1] + alpha[i - rw] + alpha[i + rw] +
          0.5 * (alpha[i - rw - 1] + alpha[i - rw + 1] + alpha[i + rw - 1] + alpha[i + rw + 1])
        ) / 10.0;
      }
    }

    for (let y = 0; y < rh; y++) {
      const gy = ry0 + y;
      for (let x = 0; x < rw; x++) {
        const ti = y * rw + x;
        if (!origMask[ti]) continue;
        const a = soft[ti] > 0 ? Math.min(1, soft[ti] * 1.15) : 1.0;
        const gx = rx0 + x;
        const p = (gy * w + gx) * 4;
        const t3 = ti * 3;
        px[p] = clamp(Math.round(origTile[t3] * (1 - a) + tile[t3] * a), 0, 255);
        px[p + 1] = clamp(Math.round(origTile[t3 + 1] * (1 - a) + tile[t3 + 1] * a), 0, 255);
        px[p + 2] = clamp(Math.round(origTile[t3 + 2] * (1 - a) + tile[t3 + 2] * a), 0, 255);
      }
    }

    return { ok: true, timeMs: Math.round(performance.now() - t0), pixelsFixed: maskedCount };
  };

  function fillDiffusionInPlace(tile, rw, rh, workMask, smoothPasses) {
    const N = rw * rh;
    let left = 0;
    const maskedIdx = [];
    for (let i = 0; i < N; i++) {
      if (workMask[i]) {
        left++;
        maskedIdx.push(i);
      }
    }
    let guard = 0;
    while (left > 0 && guard++ < 600) {
      const front = [];
      for (let m = 0; m < maskedIdx.length; m++) {
        const i = maskedIdx[m];
        if (!workMask[i]) continue;
        const x = i % rw;
        const y = (i / rw) | 0;
        let s0 = 0, s1 = 0, s2 = 0, ws = 0;
        for (let dy = -1; dy <= 1; dy++) {
          const yy = y + dy;
          if (yy < 0 || yy >= rh) continue;
          const row = yy * rw;
          for (let dx = -1; dx <= 1; dx++) {
            if (!dx && !dy) continue;
            const xx = x + dx;
            if (xx < 0 || xx >= rw) continue;
            const k = row + xx;
            if (workMask[k]) continue;
            const wt = dx && dy ? 0.707 : 1.0;
            ws += wt;
            s0 += tile[k * 3] * wt;
            s1 += tile[k * 3 + 1] * wt;
            s2 += tile[k * 3 + 2] * wt;
          }
        }
        if (ws > 0) front.push(i, s0 / ws, s1 / ws, s2 / ws);
      }
      if (!front.length) break;
      for (let f = 0; f < front.length; f += 4) {
        const i = front[f];
        tile[i * 3] = front[f + 1];
        tile[i * 3 + 1] = front[f + 2];
        tile[i * 3 + 2] = front[f + 3];
        workMask[i] = 0;
        left--;
      }
    }
    // Gauss-Seidel harmonic relaxation for buttery gradients
    for (let it = 0; it < smoothPasses; it++) {
      for (let m = 0; m < maskedIdx.length; m++) {
        const i = maskedIdx[m];
        const x = i % rw;
        const y = (i / rw) | 0;
        let v0 = 0, v1 = 0, v2 = 0, k = 0;
        if (x > 0) { const j = (i - 1) * 3; v0 += tile[j]; v1 += tile[j + 1]; v2 += tile[j + 2]; k++; }
        if (x < rw - 1) { const j = (i + 1) * 3; v0 += tile[j]; v1 += tile[j + 1]; v2 += tile[j + 2]; k++; }
        if (y > 0) { const j = (i - rw) * 3; v0 += tile[j]; v1 += tile[j + 1]; v2 += tile[j + 2]; k++; }
        if (y < rh - 1) { const j = (i + rw) * 3; v0 += tile[j]; v1 += tile[j + 1]; v2 += tile[j + 2]; k++; }
        if (k > 0) {
          tile[i * 3] = v0 / k;
          tile[i * 3 + 1] = v1 / k;
          tile[i * 3 + 2] = v2 / k;
        }
      }
    }
  }
})(window);
