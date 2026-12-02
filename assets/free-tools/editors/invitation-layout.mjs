import {paperSize} from '../document.mjs';
import {invitationArt, invitationMotifs} from './invitation-art.mjs';
import {fitBlock} from './print-editor.mjs';

const dateFormat = new Intl.DateTimeFormat('cs-CZ', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});

function centered(g, value, box, color, size, minimum) {
  if (!value) return 0;
  const block = fitBlock(g, value, box.width, box.height, size, minimum);
  block.lines.forEach((line, index) => {
    g.text(line, box.x, box.y + index * block.lineHeight, {size: block.size, color, align: 'center'});
  });
  return block.lines.length * block.lineHeight;
}

export function invitationPage({size, motif = invitationMotifs[0], name, age, date, time, place, message, contact, picture}) {
  const {width, height} = paperSize(size);
  const art = {x: 8, y: 8, width: width - 16, height: height * 0.29};
  const center = width / 2;
  const textWidth = width - 24;
  const dateLine = [date && dateFormat.format(date), time].filter(Boolean).join(' v ');
  const ageWord = age === 1 ? 'rok' : age < 5 ? 'roky' : 'let';
  return {
    width, height, label: 'Narozeninová pozvánka k tisku',
    async draw(g, context) {
      g.rect(4, 4, width - 8, height - 8, motif.paper);
      if (picture) await picture(g, context, art.x, art.y, art.width, art.height, motif.paper);
      else invitationArt(g, art, motif);
      let y = art.y + art.height + 11;
      g.text('Pozvánka na narozeniny', center, y, {size: 5.5, color: motif.ink, align: 'center'});
      y += 12;
      y += centered(g, name, {x: center, y, width: textWidth, height: 23}, motif.ink, 8, 4.75);
      if (age) {
        g.text(`Slavíme ${age} ${ageWord}`, center, y, {size: 4, color: motif.ink, align: 'center'});
        y += 8;
      }
      if (dateLine || place) {
        y += centered(g, [dateLine, place].filter(Boolean).join('\n'),
          {x: center, y, width: textWidth, height: 23}, motif.ink, 4.4, 3.1) + 2;
      }
      const footer = height - 16;
      centered(g, message, {x: center, y, width: textWidth, height: footer - y + (contact ? -1 : 7)},
        motif.ink, 3.65, 2.7);
      if (contact) centered(g, `Potvrzení účasti: ${contact}`,
        {x: center, y: footer, width: textWidth, height: 12}, motif.ink, 3.2, 2.65);
      const rule = Math.min(width - 30, 67);
      g.line(center - rule / 2, height - 7, center + rule / 2, height - 7, motif.color, 0.3);
    },
  };
}
