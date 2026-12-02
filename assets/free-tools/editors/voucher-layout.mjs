import {t} from './tool-i18n.mjs';
import {paperSize, translatedGraphics, trimMarks} from '../document.mjs';
import {frame, sprig, star} from './christmas-art.mjs';
import {fitBlock, renderBlock} from './print-editor.mjs';

export const voucherPresets = [
  ['hug', t("Velké objetí"), t("Jedno dlouhé objetí, kdykoli budeš chtít.")],
  ['trip', t("Společný výlet"), t("Vyber místo, kam se spolu vydáme. Svačinu zabalíme.")],
  ['board-games', t("Večer deskových her"), t("Dnes vybíráš hru ty. Na stole uděláme místo.")],
  ['video-game', t("Společné hraní videohry"), t("Vyber hru a zahrajeme si spolu.")],
  ['movie', t("Filmový večer"), t("Film podle tvého výběru a velká mísa popcornu.")],
  ['breakfast', t("Snídaně do postele"), t("Pomalé ráno se snídaní, kterou ti přineseme až do postele.")],
  ['lunch', t("Výběr dnešního oběda"), t("Naplánuj, co dnes budeme mít k obědu.")],
  ['chores', t("Den bez domácích povinností"), t("Dnes máš doma volno. O běžné povinnosti se postaráme.")],
  ['mom', t("Čas jen s mámou"), t("Chvíle jen pro nás dva. Co podnikneme, vybereš ty.")],
  ['dad', t("Čas jen s tátou"), t("Chvíle jen pro nás dva. Co podnikneme, vybereš ty.")],
  ['baking', t("Společné pečení"), t("Upečeme něco dobrého podle receptu, který vybereš.")],
  ['cinema', t("Návštěva kina"), t("Vstupenka na společnou návštěvu kina a film podle tvého výběru.")],
  ['afternoon', t("Odpoledne podle tvého přání"), t("Jedno odpoledne máme vyhrazené jen pro tvůj nápad.")],
  ['custom', t("Vlastní poukázka"), ''],
];

export const voucherMotifs = [
  {version: 1, id: 'botanical', name: t("Lístky a snítky"), paper: '#f5f4e8', ink: '#253c32', land: '#557761', light: '#b67c39', accent: '#e5ecd9'},
  {version: 1, id: 'confetti', name: t("Barevné konfety"), paper: '#fff5e8', ink: '#563033', land: '#ac5859', light: '#c88a29', accent: '#f6ddd7'},
  {version: 1, id: 'classic', name: t("Elegantní poukázka"), paper: '#f7f4ff', ink: '#312a50', land: '#6a5a85', light: '#9b753c', accent: '#eae2f5'},
  {version: 1, id: 'ink', name: t("Úsporný domácí tisk"), paper: '#ffffff', ink: '#252525', land: '#616161', light: '#616161', accent: '#ffffff'},
];

const width = 174;
const height = 72;

function ornament(g, motif) {
  if (motif.id === 'botanical') {
    sprig(g, 150, 47, 19, -1, motif);
    sprig(g, 149, 51, 15, 1, motif);
    star(g, 146, 24, 5, motif.light);
    return;
  }
  if (motif.id === 'confetti') {
    for (const [x, y, size] of [[139, 20, 4], [151, 15, 2], [155, 32, 7], [140, 47, 5], [158, 53, 3]]) {
      star(g, x, y, size, size % 2 ? motif.land : motif.light);
      g.circle(x + 5, y + 4, 0.9, motif.light);
    }
    return;
  }
  frame(g, 138, 30, 22, 18, motif.land);
  g.rect(137, 27, 24, 5, motif.accent);
  frame(g, 137, 27, 24, 5, motif.land);
  g.line(149, 27, 149, 48, motif.land, 0.55);
  for (const direction of [-1, 1]) {
    const side = 149 + direction * 7;
    g.line(149, 27, side, 24, motif.land, 0.55);
    g.line(side, 24, side, 20, motif.land, 0.55);
    g.line(side, 20, 149 + direction * 3, 21, motif.land, 0.55);
    g.line(149 + direction * 3, 21, 149, 27, motif.land, 0.55);
  }
}

export function voucherPage({title, description, from, to, valid, terms, picture, motif = voucherMotifs[0]}, index) {
  return {
    width, height, label: t("Rodinná poukázka {0}", index + 1),
    async draw(g, context) {
      const titleBlock = fitBlock(g, title.trim() || t("Rodinná poukázka"), 110, 17, 7.2, 4.7);
      const titleY = 21;
      const descriptionY = 21 + titleBlock.lines.length * titleBlock.lineHeight + 1.5;
      const descriptionBlock = fitBlock(g, description.trim(), 110, 54 - descriptionY, 3.65, 2.85);
      g.rect(0, 0, width, height, motif.paper);
      g.rect(127, 2, 45, 68, motif.accent);
      frame(g, 2, 2, 170, 68, motif.land);
      g.line(127, 2, 127, 70, motif.land);
      g.text(t("Rodinná poukázka"), 10, 10.5, {size: 3.3, color: motif.land});
      renderBlock(g, titleBlock, 10, titleY, motif.ink);
      renderBlock(g, descriptionBlock, 10, descriptionY, motif.ink);
      g.line(10, 53, 118, 53, motif.land);
      const people = [from.trim() && t("Od {0}", from.trim()), to.trim() && t("Pro {0}", to.trim())].filter(Boolean).join(' | ');
      const details = [valid && t("Platí do {0}", valid), terms.trim()].filter(Boolean).join(' | ');
      if (people) renderBlock(g, fitBlock(g, people, 109, 6, 3.5, 2.75), 10, 59, motif.ink);
      if (details) renderBlock(g, fitBlock(g, details, 109, 7, 3.5, 2.75), 10, 65, motif.ink);
      if (picture) await picture(g, context, 132, 9, 35, 54, motif.paper);
      else ornament(g, motif);
    },
  };
}

export function voucherSheets(vouchers, marks) {
  const paper = paperSize('a4');
  const pages = [];
  for (let first = 0; first < vouchers.length; first += 3) {
    const sheet = vouchers.slice(first, first + 3);
    pages.push({
      ...paper,
      label: t("Tisková strana {0}", pages.length + 1),
      async draw(g, context) {
        const x = (paper.width - width) / 2;
        for (const [index, voucher] of sheet.entries()) {
          const y = 18 + index * (height + 12);
          if (marks) trimMarks(g, x, y, width, height);
          await voucher.draw(translatedGraphics(g, x, y), context);
        }
      },
    });
  }
  return pages;
}
