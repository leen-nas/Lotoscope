const pad = n => String(n).padStart(2, "0");
const colors = ["b-ox", "b-gold", "b-teal", "b-red", "b-cream", "b-gold"];
const el = id => document.getElementById(id);

const state = { roll: 0, mode: "advised", current: [] };

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

// Advised set: one number from each sixth of the range, so the six are spread
// out and always include one number from 29-35 and one from 36-42. This is the only
// honest "edge": it does not improve the odds, it just avoids the clustered,
// birthday-heavy tickets most players use, so a win is shared with fewer people.
function advisedPick(seed) {
  const rnd = mulberry32(seed || 1);
  const bands = [[1, 7], [8, 14], [15, 21], [22, 28], [29, 35], [36, 42]];
  let set = [];
  for (let tries = 0; tries < 40; tries++) {
    set = bands.map(([lo, hi]) => lo + Math.floor(rnd() * (hi - lo + 1)));
    set.sort((a, b) => a - b);
    let adjacent = false;
    for (let i = 1; i < set.length; i++) if (set[i] - set[i - 1] === 1) { adjacent = true; break; }
    if (!adjacent) break;
  }
  return set;
}

// Quick pick: a plain, even random six. No data, no claims.
function quickPick(seed) {
  const rnd = mulberry32(seed || 1);
  const set = new Set();
  while (set.size < 6) set.add(1 + Math.floor(rnd() * 42));
  return [...set].sort((a, b) => a - b);
}

function ballsHTML(nums) {
  return nums.map((n, i) =>
    `<span class="ball big ${colors[i % colors.length]}" style="--i:${i}">${pad(n)}</span>`
  ).join("");
}

function generate() {
  state.roll++;
  // Fresh random seed per click; a seed derived from the click count gave every
  // visitor the same sequence of tickets.
  const seed = crypto.getRandomValues(new Uint32Array(1))[0] || 1;
  const nums = state.mode === "advised" ? advisedPick(seed) : quickPick(seed);
  state.current = nums;
  el("balls").innerHTML = ballsHTML(nums);
}

function flashCopy() {
  const label = el("copy").querySelector("span");
  const old = label.textContent;
  label.textContent = "Copied";
  setTimeout(() => { label.textContent = old; }, 1200);
}

function copy() {
  if (!state.current.length) return;
  const text = state.current.map(pad).join(" ");
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(flashCopy).catch(flashCopy);
  } else {
    flashCopy();
  }
}

// Floating balls rising from the bottom, faint numbers drifting from the top.
function buildBackground() {
  const bg = el("bg");
  if (!bg) return;
  const cols = ["b-ox", "b-gold", "b-teal", "b-red", "b-cream"];
  let html = "";
  for (let i = 0; i < 14; i++) {
    const left = (Math.random() * 100).toFixed(1);
    const dur = (14 + Math.random() * 14).toFixed(1);
    const delay = (-Math.random() * dur).toFixed(1);
    const dx = (Math.random() * 120 - 60).toFixed(0);
    const sc = (0.55 + Math.random() * 0.7).toFixed(2);
    const col = cols[Math.floor(Math.random() * cols.length)];
    const num = pad(1 + Math.floor(Math.random() * 42));
    html += `<span class="bg-ball ball sm ${col}" style="left:${left}%;--dur:${dur}s;--delay:${delay}s;--dx:${dx}px;--sc:${sc}">${num}</span>`;
  }
  for (let i = 0; i < 7; i++) {
    const left = (Math.random() * 100).toFixed(1);
    const dur = (22 + Math.random() * 16).toFixed(1);
    const delay = (-Math.random() * dur).toFixed(1);
    const size = (70 + Math.random() * 120).toFixed(0);
    const num = pad(1 + Math.floor(Math.random() * 42));
    html += `<span class="bg-num anton" style="left:${left}%;font-size:${size}px;--dur:${dur}s;--delay:${delay}s">${num}</span>`;
  }
  bg.innerHTML = html;
}

el("generate").addEventListener("click", generate);
el("copy").addEventListener("click", copy);
el("modes").addEventListener("click", e => {
  const b = e.target.closest(".mode");
  if (!b) return;
  document.querySelectorAll(".mode").forEach(m => m.classList.toggle("active", m === b));
  state.mode = b.dataset.mode;
  generate();
});

buildBackground();
generate();
