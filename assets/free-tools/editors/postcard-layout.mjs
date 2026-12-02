import {paperSize} from '../document.mjs';
import {frame, motifs, star, winterScene} from './christmas-art.mjs';
import {fitBlock, renderBlock} from './christmas-editor.mjs';

export const postcardDrafts = [
  ['warm', 'Vánoční pozdrav'],
  ['snow', 'Ze zasněžené krajiny'],
  ['short', 'Krátký vzkaz'],
];

export function draftPostcard(variant, name = '') {
  const greetings = {
    warm: 'posílám ti vánoční pozdrav! Přeji ti doma spoustu smíchu, vůni cukroví a chvíle, kdy jste všichni spolu.',
    snow: 'od zasněženého lesa ti posílám kousek vánočního ticha. Ať vám doma zazáří světýlka a je vám všem hezky.',
    short: 'přeji ti kouzelný Štědrý večer a krásné Vánoce.',
  };
  const content = greetings[variant] || greetings.warm;
  const recipient = name.trim().replace(/[,!.]+$/, '');
  return recipient ? `${recipient},\n\n${content}` : content[0].toLocaleUpperCase('cs') + content.slice(1);
}

export function postcardPages({size, motif = motifs[0], name, message, frontText, signed, picture}) {
  const dimensions = paperSize(size, 'landscape');
  const {width, height} = dimensions;
  const margin = 6;

  const front = {
    ...dimensions,
    label: 'Přední strana pohlednice',
    async draw(g, context) {
      const sceneHeight = height * (frontText ? 0.60 : 1) - 2 * margin;
      g.rect(margin, margin, width - 2 * margin, height - 2 * margin, motif.paper);
      if (picture) await picture(g, context, margin, margin, width - 2 * margin, sceneHeight, motif.paper);
      else winterScene(g, margin, margin, width - 2 * margin, sceneHeight, motif);
      frame(g, margin, margin, width - 2 * margin, height - 2 * margin, motif.land);
      if (!frontText) return;
      const titleSize = width * 0.057;
      g.text('Veselé Vánoce', width / 2, height * 0.69, {size: titleSize, color: motif.ink, align: 'center'});
      const recipient = name.trim();
      if (recipient) {
        const block = fitBlock(g, recipient, width * 0.72, height * 0.14, 4.7, 3.2);
        block.lines.forEach((line, index) => {
          g.text(line, width / 2, height * 0.79 + index * block.lineHeight,
            {size: block.size, color: motif.ink, align: 'center'});
        });
      } else {
        star(g, width / 2, height * 0.82, height * 0.05, motif.light);
      }
    },
  };

  const back = {
    ...dimensions,
    label: 'Zadní strana pohlednice',
    draw(g) {
      const panelWidth = width * 0.56;
      const textLeft = margin + 6;
      const baseline = 35;
      const textHeight = height - baseline - (signed ? 23 : 15);
      const block = fitBlock(g, message.trim(), panelWidth - textLeft - 7, textHeight, 4.1, 2.85);
      g.rect(margin, margin, width - 2 * margin, height - 2 * margin, motif.paper);
      frame(g, margin, margin, width - 2 * margin, height - 2 * margin, motif.land);
      g.line(panelWidth, 16, panelWidth, height - 15, motif.land);
      g.text('Pozdrav od Ježíška', textLeft, 23, {size: 5.2, color: motif.ink});
      renderBlock(g, block, textLeft, baseline, motif.ink);
      if (signed) g.text('Tvůj Ježíšek', textLeft, height - 14, {size: 4.7, color: motif.ink});
      const stamp = Math.min(20, height * 0.16);
      const stampX = width - margin - stamp - 6;
      frame(g, stampX, margin + 6, stamp, stamp, motif.land);
      star(g, stampX + stamp / 2, margin + 6 + stamp / 2, stamp / 3, motif.light);
      for (const fraction of [0.58, 0.71, 0.84]) {
        const y = height * fraction;
        g.line(panelWidth + 7, y, width - 13, y, motif.land, 0.2);
      }
    },
  };
  return [front, back];
}

export function postcardOnA4(page) {
  const dimensions = paperSize('a4', 'landscape');
  const x = (dimensions.width - page.width) / 2;
  const y = (dimensions.height - page.height) / 2;
  return {
    ...dimensions,
    label: `${page.label} na A4`,
    draw(g, context) {
      for (const directionX of [-1, 1]) {
        for (const directionY of [-1, 1]) {
          const cornerX = directionX < 0 ? x : x + page.width;
          const cornerY = directionY < 0 ? y : y + page.height;
          g.line(cornerX + directionX * 2, cornerY, cornerX + directionX * 7, cornerY, '#222222');
          g.line(cornerX, cornerY + directionY * 2, cornerX, cornerY + directionY * 7, '#222222');
        }
      }
      return page.draw({
        ...g,
        rect(px, py, width, height, color) { g.rect(x + px, y + py, width, height, color); },
        circle(px, py, radius, color) { g.circle(x + px, y + py, radius, color); },
        line(x1, y1, x2, y2, color, weight) { g.line(x + x1, y + y1, x + x2, y + y2, color, weight); },
        polygon(points, color) { g.polygon(points.map(([px, py]) => [x + px, y + py]), color); },
        text(value, px, py, style) { g.text(value, x + px, y + py, style); },
        image(photo, px, py, width, height) { return g.image(photo, x + px, y + py, width, height); },
      }, context);
    },
  };
}
