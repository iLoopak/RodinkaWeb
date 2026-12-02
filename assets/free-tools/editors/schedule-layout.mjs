import {t, toolLocale, toolTimeZone} from './tool-i18n.mjs';
import {paperSize, wrapText} from '../document.mjs';

export const scheduleDays = [t("Pondělí"), t("Úterý"), t("Středa"), t("Čtvrtek"), t("Pátek")];
export const scheduleColors = [
  ['green', t("Zelená"), '#e3efe3'],
  ['blue', t("Modrá"), '#e3edf6'],
  ['pink', t("Růžová"), '#f8e6e9'],
  ['yellow', t("Žlutá"), '#fbf1ce'],
  ['purple', t("Fialová"), '#eee7f6'],
];
export const scheduleMotifs = [
  {version: 1, id: 'notebook', name: t("Školní sešit"), paper: '#fffefa', ink: '#253747', header: '#e5edf6', accent: '#4d6985', rule: '#a3b6ca'},
  {version: 1, id: 'pastel', name: t("Pastelové dny"), paper: '#fffaf3', ink: '#2c3b37', header: '#e7eee6', accent: '#526b5c', rule: '#a7b9aa'},
  {version: 1, id: 'ink', name: t("Úsporný domácí tisk"), paper: '#ffffff', ink: '#242424', header: '#ffffff', accent: '#444444', rule: '#8b8b8b'},
];

export const subjectKey = (name) => name.trim().normalize('NFC').toLocaleLowerCase(toolLocale);

export function defaultSchoolYear(now = new Date()) {
  const {year, month} = Object.fromEntries(new Intl.DateTimeFormat(toolLocale, {
    timeZone: toolTimeZone, year: 'numeric', month: 'numeric',
  }).formatToParts(now).map(({type, value}) => [type, value]));
  const start = Number(year) - (Number(month) < 9 ? 1 : 0);
  return `${start}/${start + 1}`;
}

function visibleLines(g, value, width, font, maxLines) {
  if (!value) return [];
  const lines = wrapText(g, value, font, width);
  if (lines.length > maxLines) {
    let tail = lines[maxLines - 1];
    while (tail && g.measure(tail + '…', font) > width) tail = tail.slice(0, -1);
    lines[maxLines - 1] = tail + '…';
  }
  return lines.slice(0, maxLines);
}

function centerCell(g, value, x, y, width, height, size, color) {
  const lineHeight = size * 1.17;
  const lines = visibleLines(g, value, width - 2, size, Math.max(1, Math.floor((height - 0.8) / lineHeight)));
  const first = y + (height - (lines.length - 1) * lineHeight) / 2 + size * 0.34;
  for (const [index, line] of lines.entries()) {
    g.text(line, x + width / 2, first + index * lineHeight, {size, color, align: 'center'});
  }
}

export function scheduleGeometry(size, count, activities, notes) {
  const {width, height} = paperSize(size, 'landscape');
  const x = 9;
  const y = 33;
  const gridWidth = width - 2 * x;
  const header = 8;
  const timeWidth = size === 'a4' ? 34 : 29;
  const activityHeight = activities ? 13 : 0;
  const notesHeight = notes ? 17 : 0;
  const row = Math.min(20, (height - y - 10 - header - activityHeight - notesHeight) / count);
  return {width, height, x, y, gridWidth, header, timeWidth, row, activityHeight};
}

export function schedulePage({size, motif = scheduleMotifs[0], person, classroom, schoolYear,
  periods, activity, notes, showNotes, blank, colors}) {
  const {width, height, x, y, gridWidth, header, timeWidth, row, activityHeight} = scheduleGeometry(
    size, periods.length, Boolean(activity), showNotes,
  );
  const dayWidth = (gridWidth - timeWidth) / scheduleDays.length;
  const gridHeight = header + row * periods.length + activityHeight;
  const colorFills = new Map(scheduleColors.map(([id, , color]) => [id, color]));
  return {
    width, height, label: t("Rozvrh hodin k tisku"),
    draw(g) {
      g.rect(5, 5, width - 10, height - 10, motif.paper);
      g.text(t("Rozvrh hodin"), x, 18, {size: 8.5, color: motif.ink});
      g.line(x, 21, width - x, 21, motif.rule, 0.3);
      const line = blank ? t("Jméno: __________________   Třída: __________   Školní rok: ______________")
        : [person && t("Jméno: {0}", person), classroom && t("Třída: {0}", classroom), schoolYear && t("Školní rok: {0}", schoolYear)]
          .filter(Boolean).join('     |     ');
      for (const [index, text] of visibleLines(g, line, gridWidth, 3.2, 2).entries()) {
        g.text(text, x, 26 + index * 3.7, {size: 3.2, color: motif.ink});
      }
      g.rect(x, y, gridWidth, header, motif.header);
      centerCell(g, t("Hodina / Čas"), x, y, timeWidth, header, 3.1, motif.ink);
      scheduleDays.forEach((day, index) => {
        centerCell(g, day, x + timeWidth + dayWidth * index, y, dayWidth, header, 3.2, motif.ink);
      });
      for (const [index, period] of periods.entries()) {
        const top = y + header + index * row;
        const time = blank ? '' : [period.start, period.end].filter(Boolean).join('–');
        const label = time ? `${index + 1}. ${time}` : `${index + 1}.`;
        g.rect(x, top, timeWidth, row, motif.header);
        centerCell(g, label, x, top, timeWidth, row, time ? 2.75 : 3.2, motif.ink);
        if (blank) continue;
        period.subjects.forEach((subject, day) => {
          const left = x + timeWidth + day * dayWidth;
          const fill = motif.id !== 'ink' && colorFills.get(colors.get(subjectKey(subject)));
          if (fill) g.rect(left, top, dayWidth, row, fill);
          const font = size === 'a4' ? 3.65 : row >= 8.5 ? 3.05 : 2.45;
          centerCell(g, subject, left, top, dayWidth, row, font, motif.ink);
        });
      }
      const activityTop = y + header + periods.length * row;
      if (activity) {
        g.rect(x, activityTop, timeWidth, activityHeight, motif.header);
        centerCell(g, t("Odpoledne"), x, activityTop, timeWidth, activityHeight, 3.1, motif.ink);
        activity.forEach((entry, day) => {
          if (!blank) centerCell(g, entry, x + timeWidth + day * dayWidth, activityTop, dayWidth, activityHeight, 3.15, motif.ink);
        });
      }
      for (const lineY of [y, y + gridHeight, ...periods.map((_, index) => y + header + index * row)]) {
        g.line(x, lineY, x + gridWidth, lineY, motif.rule);
      }
      if (activity) g.line(x, activityTop, x + gridWidth, activityTop, motif.rule);
      for (const lineX of [x, ...Array.from({length: 6}, (_, i) => x + timeWidth + dayWidth * i)]) {
        g.line(lineX, y, lineX, y + gridHeight, motif.rule);
      }
      if (showNotes) {
        const notesTop = y + gridHeight + 5.5;
        g.text(t("Poznámky"), x, notesTop, {size: 3, color: motif.accent});
        for (const offset of [4.5, 9.5]) g.line(x, notesTop + offset, x + gridWidth, notesTop + offset, motif.rule, 0.14);
        if (!blank) {
          visibleLines(g, notes, gridWidth, 3, 2).forEach((value, index) => {
            g.text(value, x, notesTop + 3.6 + index * 5, {size: 3, color: motif.ink});
          });
        }
      }
    },
  };
}
