export const paperWidth = 768;
export const paperHeight = 576;

// Optical density by channel. Mixing adds absorption as layers of pigment overlap.
export const pigments = {
  red: [0.07, 2.45, 1.75],
  orange: [0.02, 0.94, 2.7],
  yellow: [0.01, 0.13, 3.2],
  green: [2.4, 0.24, 1.9],
  blue: [2.65, 0.65, 0.06],
  violet: [1.32, 2.55, 0.34],
  brown: [0.58, 1.48, 2.55],
  black: [1.9, 1.84, 1.77],
};

const absorption = Float32Array.from({length: 4096}, (_, i) => Math.exp(-i / 512));

export function watercolor(width = paperWidth, height = paperHeight) {
  const length = width * height;
  const moisture = new Float32Array(length);
  const colors = new Float32Array(length * 3);
  const grain = new Float32Array(length);
  let seed = 74631;
  const random = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  const fibers = new Float32Array(width * Math.ceil(height / 4)).map(random);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const fiber = fibers[Math.floor(y / 4) * width + x];
      const ripple = Math.sin(x * 0.49 + y * 0.21) * Math.sin(y * 0.81);
      grain[y * width + x] = 0.16 + random() * 0.50 + fiber * 0.25 + ripple * 0.09;
    }
  }

  const paper = [251, 247, 235];
  const full = {left: 0, top: 0, right: width, bottom: height};
  let wetBounds = null;
  let dirty = full;
  let reverse = false;

  function union(a, b) {
    if (!a) return b;
    return {
      left: Math.min(a.left, b.left), top: Math.min(a.top, b.top),
      right: Math.max(a.right, b.right), bottom: Math.max(a.bottom, b.bottom),
    };
  }

  function expand(bounds, pixels) {
    return {
      left: Math.max(0, bounds.left - pixels), top: Math.max(0, bounds.top - pixels),
      right: Math.min(width, bounds.right + pixels), bottom: Math.min(height, bounds.bottom + pixels),
    };
  }

  function stamp(x, y, {radius, wetness, pigment, mode, pressure = 1}) {
    const reach = radius * 1.08;
    const bounds = {
      left: Math.max(0, Math.floor(x - reach)), top: Math.max(0, Math.floor(y - reach)),
      right: Math.min(width, Math.ceil(x + reach)), bottom: Math.min(height, Math.ceil(y + reach)),
    };
    for (let row = bounds.top; row < bounds.bottom; row++) {
      for (let col = bounds.left; col < bounds.right; col++) {
        const i = row * width + col;
        const texture = grain[i];
        const distance = Math.sqrt((col - x) ** 2 + (row - y) ** 2) / radius;
        const edge = Math.max(0, Math.min(1, (1 - distance + (texture - 0.5) * 0.18) * 4.5));
        if (!edge) continue;
        const coverage = edge * pressure;
        const p = i * 3;
        if (mode === 'blot') {
          const remaining = 1 - coverage * 0.44;
          moisture[i] *= remaining;
          for (let c = 0; c < 3; c++) colors[p + c] *= remaining;
          continue;
        }
        moisture[i] = Math.min(1.35, moisture[i] + coverage * wetness * (0.32 + texture * 0.32));
        if (mode === 'water') continue;
        const tooth = 1 - (1 - texture) * (1 - wetness) * 0.8;
        const load = coverage * tooth * (0.29 - wetness * 0.14);
        for (let c = 0; c < 3; c++) colors[p + c] = Math.min(7.99, colors[p + c] + pigment[c] * load);
      }
    }
    wetBounds = union(wetBounds, bounds);
    dirty = union(dirty, bounds);
  }

  function flow(a, b) {
    const sharedWater = Math.min(moisture[a], moisture[b]);
    const difference = moisture[a] - moisture[b];
    if (Math.abs(difference) < 0.008 && sharedWater < 0.045) return;
    const from = difference > 0 ? a : b;
    const to = difference > 0 ? b : a;
    const moved = Math.abs(difference) * (0.10 + grain[to] * 0.20);
    const loose = Math.min(0.65, moisture[from] * 0.75) * (1 - grain[from] * 0.58);
    const carried = loose * moved / moisture[from];
    // Pigments also diffuse along a wet seam when water levels are equal.
    const spread = Math.max(0, sharedWater - 0.045) * 0.16;
    moisture[from] -= moved;
    moisture[to] += moved;
    for (let c = 0; c < 3; c++) {
      const source = from * 3 + c;
      const target = to * 3 + c;
      const transfer = colors[source] * carried + (colors[source] - colors[target]) * spread;
      colors[source] -= transfer;
      colors[target] += transfer;
    }
  }

  function step() {
    if (!wetBounds) return false;
    const bounds = expand(wetBounds, 1);
    const {left, top, right, bottom} = bounds;
    // Alternate sweep direction to prevent a persistent drift across the sheet.
    const stride = reverse ? -1 : 1;
    const firstX = reverse ? right - 1 : left;
    const firstY = reverse ? bottom - 1 : top;
    for (let row = firstY; row >= top && row < bottom; row += stride) {
      for (let col = firstX; col >= left && col < right; col += stride) {
        const i = row * width + col;
        if (col + 1 < right) flow(i, i + 1);
        if (row + 1 < bottom) flow(i, i + width);
      }
    }
    reverse = !reverse;
    let next = {left: right, top: bottom, right: left, bottom: top};
    for (let row = top; row < bottom; row++) {
      for (let col = left; col < right; col++) {
        const i = row * width + col;
        if (!moisture[i]) continue;
        moisture[i] = Math.max(0, moisture[i] * 0.975 - (0.003 + grain[i] * 0.004));
        if (!moisture[i]) continue;
        next.left = Math.min(next.left, col);
        next.top = Math.min(next.top, row);
        next.right = Math.max(next.right, col + 1);
        next.bottom = Math.max(next.bottom, row + 1);
      }
    }
    wetBounds = next.left < next.right ? next : null;
    dirty = union(dirty, bounds);
    return Boolean(wetBounds);
  }

  function render(pixels) {
    if (!dirty) return null;
    const bounds = dirty;
    dirty = null;
    for (let row = bounds.top; row < bounds.bottom; row++) {
      for (let col = bounds.left; col < bounds.right; col++) {
        const i = row * width + col;
        const texture = grain[i];
        const damp = Math.min(1, moisture[i]);
        const tooth = 0.94 + texture * 0.22 + damp * 0.06;
        for (let c = 0; c < 3; c++) {
          const tint = absorption[Math.min(4095, Math.floor(colors[i * 3 + c] * tooth * 512))];
          pixels[i * 4 + c] = (paper[c] - texture * 10 - damp * (5 + texture * 6)) * tint;
        }
        pixels[i * 4 + 3] = 255;
      }
    }
    return bounds;
  }

  function dry() {
    moisture.fill(0);
    wetBounds = null;
    dirty = full;
  }

  return {
    stamp, step, render, dry,
    snapshot: () => ({moisture: moisture.slice(), colors: colors.slice(), wetBounds, reverse}),
    restore(snapshot) {
      moisture.set(snapshot.moisture);
      colors.set(snapshot.colors);
      wetBounds = snapshot.wetBounds;
      reverse = snapshot.reverse;
      dirty = full;
    },
    clear() {
      colors.fill(0);
      dry();
    },
  };
}
