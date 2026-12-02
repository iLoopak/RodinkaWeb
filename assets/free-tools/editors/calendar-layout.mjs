import {t} from './tool-i18n.mjs';
import {paperSize, wrapText} from '../document.mjs';
import {monthGrid} from './calendar-data.mjs';

export const calendarMotifs = [
  {version: 1, id: 'minimal', name: t("Čistá mřížka"), paper: '#ffffff', ink: '#27362f', accent: '#4c6455', rule: '#aeb8af', weekend: '#eef2ed', fill: '#d9e3da', land: '#719584', photo: 118},
  {version: 1, id: 'family', name: t("Rodinné album"), paper: '#fffaf1', ink: '#412d25', accent: '#864637', rule: '#bd9e8d', weekend: '#f9eae0', fill: '#f0d7bc', land: '#ba7d69', photo: 108},
  {version: 1, id: 'play', name: t("Hravé barvy"), paper: '#fffcf5', ink: '#352e51', accent: '#514174', rule: '#aaa0c0', weekend: '#eee8f6', fill: '#e8dff6', land: '#a888b7', photo: 103},
  {version: 1, id: 'notes', name: t("Místo na poznámky"), paper: '#f6f9fc', ink: '#23364a', accent: '#386184', rule: '#9eafbf', weekend: '#e6edf5', fill: '#d9e9ee', land: '#7398ac', photo: 96},
  {version: 1, id: 'ink', name: t("Úsporný domácí tisk"), paper: '#ffffff', ink: '#262626', accent: '#3e3e3e', rule: '#929292', weekend: '#ffffff', fill: '#ffffff', land: '#777777', photo: 104},
  {version: 1, id: 'hero', name: t("Fotografie v hlavní roli"), paper: '#ffffff', ink: '#253842', accent: '#385a65', rule: '#a2b6bb', weekend: '#edf3f3', fill: '#dfedeb', land: '#7fa7a1', photo: 138},
];

export function calendarPhotoBox({orientation, binding, motif, notes}, cover) {
  const {width, height} = paperSize('a4', orientation);
  const margin = 12;
  const top = binding ? 23 : margin;
  if (cover) return {x: margin, y: top + 37, width: width - 2 * margin, height: height - top - 59};
  if (orientation === 'landscape' && motif.id !== 'hero') {
    return {x: margin, y: top, width: motif.id === 'notes' ? 114 : 127, height: height - top - margin};
  }
  const portraitHeight = notes ? Math.min(motif.photo, 112) : motif.photo;
  return {
    x: margin, y: top + 16, width: width - 2 * margin,
    height: orientation === 'portrait' ? portraitHeight : (notes ? 61 : 73),
  };
}

function frame(g, box, color) {
  const {x, y, width, height} = box;
  g.line(x, y, x + width, y, color);
  g.line(x, y + height, x + width, y + height, color);
  g.line(x, y, x, y + height, color);
  g.line(x + width, y, x + width, y + height, color);
}

function drawPlaceholder(g, box, motif) {
  const {x, y, width: w, height: h} = box;
  if (motif.id === 'ink') {
    frame(g, box, motif.rule);
    g.line(x + w * 0.42, y + h * 0.5, x + w * 0.58, y + h * 0.5, motif.rule);
    return;
  }
  g.rect(x, y, w, h, motif.fill);
  g.circle(x + w * 0.71, y + h * 0.31, Math.min(h, w) * 0.09, motif.paper);
  g.polygon([[x, y + h], [x, y + h * 0.65], [x + w * 0.34, y + h * 0.31],
    [x + w * 0.66, y + h * 0.74], [x + w, y + h * 0.48], [x + w, y + h]], motif.land);
  if (motif.id === 'play') {
    for (const [px, py, radius] of [[0.15, 0.23, 3], [0.26, 0.31, 2], [0.82, 0.43, 2], [0.88, 0.24, 4]]) {
      g.circle(x + w * px, y + h * py, radius, motif.accent);
    }
  }
}

function ellipsis(g, content, width, font) {
  let visible = content;
  while (visible.length && g.measure(visible + '…', font) > width) visible = visible.slice(0, -1);
  return visible + '…';
}

function drawGrid(g, opts, month, grid) {
  const {motif, year, locale, weeks, weekends, holidays, events} = opts;
  const rows = monthGrid(year, month, locale.firstDay);
  const weekWidth = weeks ? 9 : 0;
  const column = (grid.width - weekWidth) / 7;
  const rowHeight = (grid.height - 8) / 6;
  const font = column > 26 ? 2.65 : 2.45;
  const lineHeight = font * 1.24;
  if (weeks) g.text(t("Týd."), grid.x + 0.8, grid.y + 5.2, {size: 2.8, color: motif.accent});
  for (const [dayIndex, label] of locale.weekdays.entries()) {
    g.text(label, grid.x + weekWidth + column * (dayIndex + 0.5), grid.y + 5.2,
      {size: 3.25, color: motif.ink, align: 'center'});
  }
  for (const [index, row] of rows.entries()) {
    const top = grid.y + 8 + rowHeight * index;
    if (weeks && row.days.some(Boolean)) {
      g.text(String(row.week), grid.x + 1, top + 5, {size: 2.9, color: motif.accent});
    }
    for (const [col, day] of row.days.entries()) {
      if (!day) continue;
      const left = grid.x + weekWidth + col * column;
      const holiday = holidays.get(day.date);
      const occasion = events.get(day.date) || [];
      if (weekends && day.weekend) g.rect(left, top, column, rowHeight, motif.weekend);
      g.text(String(day.day), left + 1.6, top + 4.65, {
        size: 3.6, color: holiday || occasion.length || (weekends && day.weekend) ? motif.accent : motif.ink,
      });
      if (occasion.length) g.circle(left + column - 2.2, top + 3.3, 0.85, motif.accent);
      const labels = [...occasion, ...(holiday ? [holiday] : [])];
      if (!labels.length) continue;
      const maxLines = Math.max(1, Math.floor((rowHeight - 6) / lineHeight));
      const lines = wrapText(g, labels.join('\n'), font, column - 3.2);
      if (lines.length > maxLines) lines[maxLines - 1] = ellipsis(g, lines[maxLines - 1], column - 3.2, font);
      lines.slice(0, maxLines).forEach((line, lineIndex) => {
        g.text(line, left + 1.6, top + 7.8 + lineIndex * lineHeight, {size: font, color: motif.ink});
      });
    }
    g.line(grid.x, top, grid.x + grid.width, top, motif.rule, 0.16);
  }
  for (let col = 0; col <= 7; col += 1) {
    const x = grid.x + weekWidth + col * column;
    g.line(x, grid.y + 8, x, grid.y + grid.height, motif.rule, 0.15);
  }
  g.line(grid.x, grid.y + grid.height, grid.x + grid.width, grid.y + grid.height, motif.rule, 0.16);
}

function drawNotes(g, grid, motif) {
  const top = grid.y + grid.height + 5.3;
  g.text(t("Poznámky"), grid.x, top, {size: 3.1, color: motif.accent});
  for (const offset of [4, 9.5, 15]) {
    g.line(grid.x, top + offset, grid.x + grid.width, top + offset, motif.rule, 0.16);
  }
}

export function calendarPage(opts, month, picture) {
  const dimensions = paperSize('a4', opts.orientation);
  const {width, height} = dimensions;
  const {motif, binding, notes, year, locale} = opts;
  const isCover = month === 12;
  const photo = calendarPhotoBox(opts, isCover);
  const top = binding ? 23 : 12;
  return {
    ...dimensions,
    label: isCover ? t("Titulní strana") : `${locale.months[month]} ${year}`,
    async draw(g, context) {
      g.rect(8, top - 3, width - 16, height - top - 5, motif.paper);
      if (picture) await picture(g, context, photo);
      else drawPlaceholder(g, photo, motif);
      if (isCover) {
        g.text(t("Rodinný fotokalendář"), width / 2, top + 12, {size: 9, color: motif.accent, align: 'center'});
        g.text(String(year), width / 2, top + 31, {size: 15, color: motif.ink, align: 'center'});
        return;
      }
      const split = opts.orientation === 'landscape' && motif.id !== 'hero';
      const x = split ? photo.x + photo.width + 10 : 12;
      const y = split ? top + 19 : photo.y + photo.height + 5;
      g.text(locale.months[month], x, top + 9.5, {size: 8, color: motif.ink});
      g.text(String(year), width - 12, top + 8.5, {size: 4.3, color: motif.accent, align: 'right'});
      const grid = {x, y, width: width - x - 12, height: height - y - (notes ? 34 : 12)};
      drawGrid(g, opts, month, grid);
      if (notes) drawNotes(g, grid, motif);
    },
  };
}
