import {t} from './tool-i18n.mjs';
export const invitationMotifs = [
  {version: 1, id: 'space', name: t("Vesmír"), paper: '#f5f2ff', ink: '#282143', sky: '#2c2657', color: '#afa7ee', light: '#ffce86'},
  {version: 1, id: 'dinos', name: t("Dinosauři"), paper: '#f3f5e7', ink: '#2a3c30', sky: '#d8e6bf', color: '#477953', light: '#ce873c'},
  {version: 1, id: 'racing', name: t("Auta a závody"), paper: '#fff3e7', ink: '#4c2724', sky: '#f5cc9d', color: '#b6513e', light: '#fff9e9'},
  {version: 1, id: 'animals', name: t("Zvířátka"), paper: '#fff6e8', ink: '#472c27', sky: '#eed9bd', color: '#c7764b', light: '#fff2de'},
  {version: 1, id: 'forest', name: t("Kouzelný les"), paper: '#eff5ec', ink: '#213b32', sky: '#cadfd1', color: '#487463', light: '#f9df92'},
  {version: 1, id: 'sports', name: t("Sport"), paper: '#f0f7ef', ink: '#253b32', sky: '#b8d5b9', color: '#356455', light: '#fffdf1'},
  {version: 1, id: 'adventure', name: t("Dobrodružství"), paper: '#fdf6e8', ink: '#3e362e', sky: '#ecd6ac', color: '#927051', light: '#e99255'},
  {version: 1, id: 'balloons', name: t("Balónky a konfety"), paper: '#fff5f2', ink: '#4a2d42', sky: '#f0d7e4', color: '#b76a94', light: '#f5a751'},
  {version: 1, id: 'elegant', name: t("Elegantní pozvánka"), paper: '#fffcf3', ink: '#343b35', sky: '#ece9da', color: '#62705e', light: '#b78352'},
];

const designs = {
  space(g, {color, light}) {
    g.line(23, 28, 76, 11, light, 1.15);
    g.circle(50, 20, 12, color);
    g.line(30, 30, 71, 16, light, 1.1);
    for (const [x, y] of [[15, 16], [25, 8], [73, 28], [83, 10], [87, 22], [15, 30]]) g.circle(x, y, 0.85, light);
  },
  dinos(g, {ink, color, light}) {
    g.polygon([[18, 30], [31, 26], [37, 17], [56, 18], [63, 9], [76, 8], [82, 13], [78, 17],
      [69, 17], [64, 24], [55, 27], [54, 33], [48, 33], [47, 28], [37, 28], [35, 33], [30, 33], [30, 29]], color);
    for (const x of [37, 43, 49, 55]) g.polygon([[x, 18], [x + 2.5, 14], [x + 5, 18]], light);
    g.circle(74, 11, 0.9, ink);
    g.line(14, 34, 86, 34, ink, 0.3);
  },
  racing(g, {ink, color, light}) {
    g.line(16, 33, 86, 33, ink, 0.5);
    g.polygon([[21, 28], [24, 21], [38, 19], [49, 13], [61, 13], [69, 19], [79, 21], [82, 28]], color);
    g.polygon([[43, 19], [50, 15], [60, 15], [65, 19]], light);
    for (const x of [34, 69]) {
      g.circle(x, 28, 5, ink);
      g.circle(x, 28, 2, light);
    }
    g.line(23, 8, 41, 8, light, 1);
    g.line(15, 13, 30, 13, light, 1);
  },
  animals(g, {ink, color, light}) {
    g.polygon([[33, 10], [42, 15], [58, 15], [67, 10], [68, 23], [61, 31], [50, 34], [39, 31], [32, 23]], color);
    g.polygon([[34, 24], [45, 25], [50, 30], [55, 25], [66, 24], [61, 31], [50, 34], [39, 31]], light);
    g.circle(43, 23, 1, ink);
    g.circle(57, 23, 1, ink);
    g.circle(50, 29, 1.1, ink);
    for (const x of [22, 77]) g.circle(x, 27, 1.1, color);
  },
  forest(g, {sky, color, light}) {
    g.circle(67, 12, 6, light);
    g.line(12, 34, 88, 34, color, 0.45);
    for (const [x, y, w] of [[30, 8, 14], [50, 12, 12], [72, 17, 10]]) {
      g.polygon([[x, y], [x + w, 31], [x - w, 31]], color);
      g.line(x, 28, x, 34, color, 0.9);
      g.line(x - 3, 25, x + 3, 25, sky, 0.45);
    }
  },
  sports(g, {color, light}) {
    g.rect(15, 7, 70, 27, color);
    g.line(50, 7, 50, 34, light, 0.7);
    g.line(23, 13, 23, 28, light, 0.7);
    g.line(77, 13, 77, 28, light, 0.7);
    g.circle(50, 20.5, 10, light);
    g.polygon([[50, 14], [56, 18], [54, 24], [46, 24], [44, 18]], color);
    for (const [x, y, xx, yy] of [[50, 14, 50, 11], [56, 18, 59, 17], [54, 24, 56, 28], [46, 24, 44, 28], [44, 18, 41, 17]]) {
      g.line(x, y, xx, yy, color, 0.7);
    }
  },
  adventure(g, {color, light, paper}) {
    g.circle(69, 11, 5, light);
    g.polygon([[15, 33], [40, 9], [55, 24], [66, 16], [85, 33]], color);
    g.polygon([[34, 15], [40, 9], [47, 16], [42, 15], [39, 17]], paper);
    g.line(42, 32, 51, 29, paper, 0.6);
    g.line(54, 28, 61, 26, paper, 0.6);
  },
  balloons(g, {ink, color, light}) {
    for (const [x, y, r, shade] of [[35, 15, 6.5, color], [50, 12, 7.5, light], [65, 16, 6, ink]]) {
      g.circle(x, y, r, shade);
      g.line(x, y + r, 50, 35, shade, 0.45);
    }
    for (const [x, y] of [[19, 13], [25, 25], [75, 7], [81, 24], [72, 28], [15, 29]]) g.circle(x, y, 0.85, color);
  },
  elegant(g, {color, light, paper}) {
    g.rect(33, 10, 34, 21, paper);
    for (const [x, y, xx, yy] of [[33, 10, 67, 10], [67, 10, 67, 31], [33, 31, 67, 31], [33, 10, 33, 31],
      [33, 10, 50, 23], [50, 23, 67, 10], [33, 31, 45, 20], [67, 31, 55, 20]]) g.line(x, y, xx, yy, color, 0.55);
    g.circle(50, 23, 2.3, light);
    g.line(22, 20, 29, 20, color, 0.45);
    g.line(71, 20, 78, 20, color, 0.45);
  },
};

export function invitationArt(g, box, motif) {
  const {x, y, width, height} = box;
  const scale = Math.min(width / 100, height / 40);
  const left = x + (width - 100 * scale) / 2;
  const top = y + (height - 40 * scale) / 2;
  g.rect(x, y, width, height, motif.sky);
  designs[motif.id]({
    rect(x, y, w, h, color) { g.rect(left + x * scale, top + y * scale, w * scale, h * scale, color); },
    line(x, y, xx, yy, color, weight) {
      g.line(left + x * scale, top + y * scale, left + xx * scale, top + yy * scale, color, weight * scale);
    },
    circle(x, y, r, color) { g.circle(left + x * scale, top + y * scale, r * scale, color); },
    polygon(points, color) { g.polygon(points.map(([x, y]) => [left + x * scale, top + y * scale]), color); },
  }, motif);
}
