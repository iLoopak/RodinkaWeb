import {t, toolLocale, toolTimeZone} from './tool-i18n.mjs';
import {paperSize, translatedGraphics} from '../document.mjs';
import {frame, motifs, star, winterScene} from './christmas-art.mjs';
import {fitBlock} from './print-editor.mjs';

export const greetingTypes = [
  ['christmas', t("Vánoční přání"), t("Přejeme vám klidné Vánoce plné společných chvil.")],
  ['new-year', t("Novoroční PF"), t("Do nového roku přejeme zdraví, radost a čas na to, co máte rádi.")],
  ['combined', t("Vánoce a nový rok"), t("Krásné Vánoce a do nového roku spoustu dnů, na které budete rádi vzpomínat.")],
];

export const greetingMotifs = motifs.filter(({id}) => id !== 'nativity');
export const greetingFormats = [
  ['postcard', t("Klasická pohlednice (148 × 105 mm)")],
  ['square', t("Čtverec (140 × 140 mm)")],
  ['portrait', t("Na výšku (105 × 148 mm)")],
];

export function suggestedPfYear(now = new Date()) {
  const {year, month} = Object.fromEntries(new Intl.DateTimeFormat(toolLocale, {
    timeZone: toolTimeZone, year: 'numeric', month: 'numeric',
  }).formatToParts(now).map(({type, value}) => [type, value]));
  return Number(year) + (Number(month) >= 7 ? 1 : 0);
}

function centered(g, value, x, y, width, maxHeight, size, minimum, color) {
  const block = fitBlock(g, value.trim(), width, maxHeight, size, minimum);
  block.lines.forEach((line, index) => {
    g.text(line, x, y + index * block.lineHeight, {size: block.size, color, align: 'center'});
  });
  return block.lines.length * block.lineHeight;
}

async function artwork(g, context, pictures, x, y, width, height, motif) {
  if (!pictures.length) {
    winterScene(g, x, y, width, height, motif);
    return;
  }
  if (pictures.length === 1) {
    await pictures[0](g, context, x, y, width, height, motif.paper);
    return;
  }
  const gap = 2;
  const halfWidth = (width - gap) / 2;
  const right = x + halfWidth + gap;
  await pictures[0](g, context, x, y, halfWidth, height, motif.paper);
  if (pictures.length === 2) {
    await pictures[1](g, context, right, y, halfWidth, height, motif.paper);
    return;
  }
  const halfHeight = (height - gap) / 2;
  await pictures[1](g, context, right, y, halfWidth, halfHeight, motif.paper);
  await pictures[2](g, context, right, y + halfHeight + gap, halfWidth, halfHeight, motif.paper);
}

export function greetingPage({type, format, message, signature, year, motif = greetingMotifs[0], pictures = []}) {
  const size = format === 'square' ? {width: 140, height: 140}
    : paperSize('a6', format === 'portrait' ? 'portrait' : 'landscape');
  const {width, height} = size;
  return {
    ...size, label: t("Náhled vánočního přání a PF"),
    async draw(g, context) {
      if (type !== 'christmas' && !/^\d{4}$/.test(year)) throw new Error('invalid_year');
      const artHeight = height * (width > height ? 0.40 : 0.46);
      const start = 6 + artHeight;
      const title = type === 'christmas' ? t("Krásné Vánoce") : type === 'new-year' ? t("PF {0}", year) : t("Krásné Vánoce a PF {0}", year);
      g.rect(5, 5, width - 10, height - 10, motif.paper);
      frame(g, 5, 5, width - 10, height - 10, motif.land);
      await artwork(g, context, pictures, 8, 8, width - 16, artHeight - 2, motif);
      star(g, width / 2, start + 5, 2.8, motif.light);
      const titleSpace = centered(g, title, width / 2, start + 14, width - 20, 19, 7.4, 5, motif.ink);
      const messageStart = start + 13 + titleSpace;
      const signatureStart = height - 12;
      if (message.trim()) centered(g, message, width / 2, messageStart, width - 22,
        signatureStart - messageStart + (signature.trim() ? 0 : 5), 4, 2.85, motif.ink);
      if (signature.trim()) centered(g, signature, width / 2, signatureStart, width - 20, 9.5, 4.1, 2.85, motif.ink);
    },
  };
}

export function foldedGreeting(card) {
  const paper = paperSize('a4', 'landscape');
  const fold = paper.width / 2;
  return {
    ...paper, label: t("Vnější strana skládacího přání na A4"),
    draw(g, context) {
      g.line(fold, 7, fold, 11, '#555555', 0.18);
      g.line(fold, paper.height - 11, fold, paper.height - 7, '#555555', 0.18);
      const x = fold + (fold - card.width) / 2;
      return card.draw(translatedGraphics(g, x, (paper.height - card.height) / 2), context);
    },
  };
}
