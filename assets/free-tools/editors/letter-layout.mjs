import {ageUnit, t} from './tool-i18n.mjs';
import {paperSize} from '../document.mjs';
import {fitBlock, renderBlock} from './print-editor.mjs';
import {frame, motifs, sprig, star, winterScene} from './christmas-art.mjs';

export const letterDrafts = [
  ['winter', t("Z tiché zimní krajiny")],
  ['kindness', t("O malých radostech")],
  ['short', t("Krátké vánoční přání")],
];

export function draftLetter({name = '', greeting = '', age = '', praise = '', memory = '', variant = 'winter'} = {}) {
  const opening = [greeting.trim(), name.trim()].filter(Boolean).join(' ').replace(/[,!.]+$/, '');
  const openingLine = opening ? `${opening},` : t("Milé dítě,");
  const ageWord = ageUnit(age);
  const ageText = age ? t("Už je ti {0} {1}. Kolik nových věcí se za tu dobu vešlo do tvého světa!", age, ageWord) : '';
  const drafts = {
    winter: [
      t("venku je ticho a na obloze se pomalu rozsvěcují hvězdy. Jedna mi dnes připomněla tebe, a tak ti posílám pár řádků."),
      t("Přeji ti Vánoce plné smíchu, teplých světýlek a chvil, na které se příjemně vzpomíná."),
    ],
    kindness: [
      t("o Vánocích mám nejraději malé radosti. Třeba když se někdo podělí o poslední kousek cukroví nebo se doma všichni smějí stejnému vtipu."),
      t("Ať si těchhle malých radostí letos užiješ co nejvíc. Přeji ti krásné Vánoce."),
    ],
    short: [
      t("posílám ti vánoční pozdrav a jedno přání. Ať je u vás doma útulno a máte na sebe dost času."),
      t("Krásné Vánoce!"),
    ],
  };
  const [start, end] = drafts[variant] || drafts.winter;
  return [openingLine, start, ageText, praise.trim(), memory.trim(), end].filter(Boolean).join('\n\n');
}

export function letterPage({body, signature, motif = motifs[0], picture}) {
  return {
    ...paperSize('a4'), label: t("Náhled dopisu od Ježíška"),
    async draw(g, context) {
      const bodyBlock = fitBlock(g, body.trim(), 150, 152, 4.65, 3.15);
      const signatureBlock = fitBlock(g, signature.trim(), 150, 18, 5.2, 4.2);
      g.rect(10, 10, 190, 277, motif.paper);
      frame(g, 11, 11, 188, 275, motif.land);
      frame(g, 14, 14, 182, 269, motif.land);
      if (picture) await picture(g, context, 18, 18, 174, 44, motif.paper);
      else winterScene(g, 18, 18, 174, 44, motif);
      const heading = t("Dopis od Ježíška");
      const headingSize = Math.min(9, 9 * 165 / g.measure(heading, 9));
      g.text(heading, 105, 78, {size: headingSize, color: motif.ink, align: 'center'});
      g.line(76, 86, 100, 86, motif.land);
      star(g, 105, 86, 2.8, motif.light);
      g.line(110, 86, 134, 86, motif.land);
      renderBlock(g, bodyBlock, 30, 101, motif.ink);
      if (signature.trim()) {
        const signatureY = Math.min(256, Math.max(145, 109 + bodyBlock.lines.length * bodyBlock.lineHeight));
        renderBlock(g, signatureBlock, 30, signatureY, motif.ink);
      }
      sprig(g, 28, 273, 17, 1, motif);
      sprig(g, 182, 273, 17, -1, motif);
      star(g, 105, 273, 3.8, motif.light);
    },
  };
}
