// Screen-space HUD for science quiz Shorts: question board, answer choices, 3·2·1 countdown, info cards.
// All items are children of the camera (camera space: z=-3, visible half-height ≈1.56, half-width ≈0.88).
// Captions are drawn by compose_story.py around screen y≈0.62 (camera-space y≈-0.36) — keep HUD above y≈-0.05.
import { THREE, textCanvas, FONT } from '/lib.js';
function card(w, h, pxW = 1024){
  const pxH = Math.round(pxW * h / w); const { c, g, t } = textCanvas(pxW, pxH);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }));
  m.renderOrder = 50; m.userData = { c, g, t, pxW, pxH, last: null }; return m;
}
function fit(g, txt, max, size, weight = 900){ let fs = size; g.font = `${weight} ${fs}px ${FONT}`; while (g.measureText(txt).width > max && fs > 20){ fs -= 2; g.font = `${weight} ${fs}px ${FONT}`; } return fs; }
// draw rounded panel with lines [{t, col, size}]
function draw(m, key, bg, lines, border){
  const u = m.userData; if (u.last === key) return; u.last = key; const { g, pxW: W, pxH: H } = u;
  g.clearRect(0, 0, W, H); g.fillStyle = bg; g.beginPath(); g.roundRect(8, 8, W - 16, H - 16, Math.min(60, H / 4)); g.fill();
  if (border){ g.lineWidth = 14; g.strokeStyle = border; g.stroke(); }
  const tot = lines.reduce((s, l) => s + l.size * 1.22, 0); let y = H / 2 - tot / 2;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const l of lines){ const fs = fit(g, l.t, W - 70, l.size); y += l.size * 0.61; g.lineWidth = fs / 7; g.strokeStyle = 'rgba(0,0,0,.55)'; if (l.stroke) g.strokeText(l.t, W / 2, y); g.fillStyle = l.col || '#fff'; g.fillText(l.t, W / 2, y); y += l.size * 0.61; }
  u.t.needsUpdate = true;
}
export function makeHud(camera, scene){
  scene.add(camera);
  const root = new THREE.Group(); root.position.z = -3; camera.add(root);
  const board = card(1.66, 0.62); board.position.set(0, 1.0, 0); root.add(board);
  const choices = [0, 1, 2].map(i => { const m = card(0.52, 0.34, 400); m.position.set(-0.57 + i * 0.57, 0.42, 0); root.add(m); return m; });
  const count = card(0.78, 0.78, 512); count.position.set(0, -0.1, 0.01); root.add(count);
  const info = card(1.66, 0.5); info.position.set(0, 0.42, 0); root.add(info);
  const all = [board, ...choices, count, info];
  const H = {
    reset(){ all.forEach(m => m.visible = false); },
    // q: array of lines (first line big)
    question(lines, col = '#ffffff', bg = 'rgba(16,22,54,.86)', y = 1.0){ board.visible = true; board.position.y = y;
      draw(board, 'q' + lines.join('|') + bg, bg, lines.map((t, i) => ({ t, col: i === 0 ? col : '#ffd84a', size: i === 0 ? 92 : 76 })), '#ffd84a'); },
    // labels: ['A 42번', ...]; state: -1 none, or index of correct (others dimmed); pop: 0..1 entry scale
    choices(labels, correct = -1, pop = 1){ labels.forEach((l, i) => { const m = choices[i]; m.visible = true; const ok = correct === i, dim = correct >= 0 && !ok;
        const s = (0.6 + 0.4 * Math.min(1, Math.max(0, pop * 3 - i))) * (ok ? 1.12 : 1); m.scale.setScalar(s); m.position.y = ok ? 0.46 : 0.42; m.position.x = (i - (labels.length - 1) / 2) * (labels.length === 2 ? 0.7 : 0.57);
        const [a, b] = l.split(' ');
        draw(m, l + correct, ok ? 'rgba(40,170,80,.95)' : dim ? 'rgba(40,40,50,.6)' : 'rgba(255,255,255,.93)',
          [{ t: a, col: ok ? '#fff' : dim ? '#888' : '#e0403a', size: 84 }, { t: b, col: ok ? '#fff' : dim ? '#999' : '#1a1f3a', size: 92 }], ok ? '#ffffff' : null); }); },
    // n: 3,2,1 ; f: fraction of the current second elapsed (for the pop)
    countdown(n, f){ count.visible = true; const s = 1.15 - 0.25 * Math.min(1, f * 4); count.scale.setScalar(s);
      const u = count.userData; const key = 'c' + n; if (u.last !== key){ u.last = key; const { g, pxW: W } = u; g.clearRect(0, 0, W, W);
        g.fillStyle = 'rgba(230,50,60,.95)'; g.beginPath(); g.arc(W / 2, W / 2, W / 2 - 14, 0, Math.PI * 2); g.fill(); g.lineWidth = 18; g.strokeStyle = '#fff'; g.stroke();
        g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 330px ${FONT}`; g.fillText(String(n), W / 2, W / 2 + 18); u.t.needsUpdate = true; } },
    // info card: big number line + small line
    info(big, small, y = 0.42, bg = 'rgba(255,255,255,.93)', col = '#e0403a'){ info.visible = true; info.position.y = y;
      draw(info, 'i' + big + small + y + bg, bg, small ? [{ t: big, col, size: 110 }, { t: small, col: bg.startsWith('rgba(255') ? '#1a1f3a' : '#ffffff', size: 74 }] : [{ t: big, col, size: 120 }]); },
  };
  return H;
}
