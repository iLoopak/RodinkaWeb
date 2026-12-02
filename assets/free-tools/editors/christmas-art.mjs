import {t} from './tool-i18n.mjs';
export const motifs = [
  {version: 1, id: 'magic', name: t("Kouzelné Vánoce"), paper: '#fffaf0', ink: '#25372f', sky: '#213b36', light: '#e5c181', land: '#46665b'},
  {version: 1, id: 'nativity', name: t("Betlém a betlémská hvězda"), paper: '#fff7ee', ink: '#4e272d', sky: '#4a2537', light: '#f5cb92', land: '#a65e59'},
  {version: 1, id: 'snow', name: t("Zasněžená krajina"), paper: '#f8fbff', ink: '#233c51', sky: '#2c536d', light: '#f7e5b6', land: '#94bdcd'},
  {version: 1, id: 'storybook', name: t("Pohádková vesnička"), paper: '#fff9f3', ink: '#512b39', sky: '#673e59', light: '#f6c7a2', land: '#b76f78'},
  {version: 1, id: 'elegant', name: t("Elegantní Vánoce"), paper: '#fffcf5', ink: '#303e35', sky: '#243c33', light: '#b08749', land: '#69806d'},
  {version: 1, id: 'ink', name: t("Úsporný domácí tisk"), paper: '#ffffff', ink: '#282828', sky: '#ffffff', light: '#555555', land: '#777777'},
];

export function star(g, x, y, radius, color) {
  const points = Array.from({length: 8}, (_, index) => {
    const angle = index * Math.PI / 4;
    const distance = index % 2 ? radius * 0.22 : radius;
    return [x + Math.sin(angle) * distance, y - Math.cos(angle) * distance];
  });
  g.polygon(points, color);
}

function fir(g, x, y, size, color) {
  g.rect(x - size * 0.035, y - size * 0.25, size * 0.07, size * 0.25, color);
  for (const level of [0, 1, 2]) {
    const top = y - size * (1 - 0.19 * level);
    const side = size * (0.18 + 0.065 * level);
    g.polygon([[x, top], [x + side, top + size * 0.51], [x - side, top + size * 0.51]], color);
  }
}

function cabin(g, x, y, size, walls, roof, light) {
  g.rect(x - size / 2, y - size * 0.65, size, size * 0.65, walls);
  g.polygon([[x, y - size], [x + size * 0.64, y - size * 0.56], [x - size * 0.64, y - size * 0.56]], roof);
  g.rect(x - size * 0.27, y - size * 0.45, size * 0.16, size * 0.19, light);
  g.rect(x + size * 0.11, y - size * 0.45, size * 0.16, size * 0.19, light);
}

export function sprig(g, x, y, length, direction, motif) {
  g.line(x, y, x + direction * length, y - length * 0.35, motif.land, 0.45);
  for (let index = 1; index <= 8; index += 1) {
    const t = index / 9;
    const px = x + direction * length * t;
    const py = y - length * 0.35 * t;
    const tip = px + direction * length * (1 - t) * 0.28;
    g.line(px, py, tip, py - length * 0.22 * (1 - t), motif.land, 0.35);
    g.line(px, py, tip, py + length * 0.18 * (1 - t), motif.land, 0.35);
    if (index % 3 === 1) g.circle(px, py - length * 0.12, length * 0.035, motif.light);
  }
}

export function frame(g, x, y, width, height, color) {
  g.line(x, y, x + width, y, color);
  g.line(x + width, y, x + width, y + height, color);
  g.line(x + width, y + height, x, y + height, color);
  g.line(x, y + height, x, y, color);
}

// Coordinates in the artwork are normalized so the same motifs scale to both editions.
export function winterScene(graphics, left, top, width, height, motif) {
  const g = {
    rect(x, y, w, h, color) { graphics.rect(left + x * width, top + y * height, w * width, h * height, color); },
    polygon(points, color) {
      graphics.polygon(points.map(([x, y]) => [left + x * width, top + y * height]), color);
    },
    circle(x, y, size, color) {
      graphics.circle(left + x * width, top + y * height, size * Math.min(width, height), color);
    },
    line(x, y, xx, yy, color, stroke) {
      graphics.line(left + x * width, top + y * height, left + xx * width, top + yy * height, color, stroke);
    },
  };
  g.rect(0, 0, 1, 1, motif.sky);
  if (motif.id === 'elegant' || motif.id === 'ink') {
    frame(graphics, left, top, width, height, motif.land);
    const size = Math.min(height, width);
    sprig(graphics, left + width * 0.12, top + height * 0.79, size * 0.37, 1, motif);
    sprig(graphics, left + width * 0.88, top + height * 0.79, size * 0.37, -1, motif);
    star(graphics, left + width / 2, top + height * 0.34, size * 0.15, motif.light);
    return;
  }

  for (let index = 0; index < 43; index += 1) {
    const x = 0.025 + ((index * 37) % 97) * 0.0097;
    const y = 0.055 + ((index * 19) % 63) * 0.009;
    g.circle(x, y, index % 5 === 0 ? 0.011 : 0.0045, motif.light);
  }
  star(graphics, left + width * 0.56, top + height * 0.24, height * 0.16, motif.light);
  g.polygon([[0, 0.80], [0.19, 0.47], [0.33, 0.77], [0.52, 0.60], [0.68, 0.81], [0.85, 0.48], [1, 0.69], [1, 1], [0, 1]], motif.land);
  const foreground = motif.id === 'nativity' ? '#743e4a' : motif.paper;
  g.polygon([[0, 0.91], [0.24, 0.83], [0.50, 0.89], [0.75, 0.78], [1, 0.85], [1, 1], [0, 1]], foreground);

  if (motif.id === 'nativity') {
    g.polygon([[0.39, 0.61], [0.50, 0.41], [0.61, 0.61], [0.58, 0.61], [0.50, 0.48], [0.42, 0.61]], motif.light);
    g.rect(0.42, 0.60, 0.012, 0.25, motif.light);
    g.rect(0.568, 0.60, 0.012, 0.25, motif.light);
    for (const [x, y] of [[0.457, 0.65], [0.542, 0.65]]) {
      g.circle(x, y, 0.023, motif.light);
      g.polygon([[x, y + 0.018], [x + 0.019, 0.82], [x - 0.019, 0.82]], motif.light);
    }
    g.polygon([[0.479, 0.77], [0.522, 0.77], [0.508, 0.83], [0.492, 0.83]], motif.light);
    return;
  }
  const trees = motif.id === 'snow' ? '#37657a' : motif.sky;
  for (const [x, y, size] of [[0.07, 0.98, 0.29], [0.135, 0.95, 0.22], [0.205, 0.92, 0.16], [0.83, 0.94, 0.24], [0.91, 0.98, 0.32], [0.966, 0.94, 0.22]]) {
    // Draw the firs in physical coordinates to keep their aspect ratio.
    fir(graphics, left + x * width, top + y * height, size * height, trees);
  }
  const houses = motif.id === 'storybook' ? [[0.33, 0.87, 0.11], [0.48, 0.93, 0.14], [0.61, 0.88, 0.10], [0.70, 0.82, 0.08]] : [[0.65, 0.86, 0.13]];
  for (const [x, y, size] of houses) {
    cabin(graphics, left + x * width, top + y * height, height * size, motif.land, motif.sky, motif.light);
  }
}
