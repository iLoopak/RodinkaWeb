import {downloadResult} from '../controls.mjs';
import {emitEditorEvent, observeEditorSize} from '../telemetry.mjs';
import {t} from './tool-i18n.mjs';
import {paperHeight, paperWidth, pigments, watercolor} from './watercolor.mjs';

const editor = document.querySelector('#editor');
editor.classList.add('paint-studio');

function node(tag, className, parent) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function button(parent, label, className = 'button button-secondary') {
  const element = node('button', className, parent);
  element.type = 'button';
  element.textContent = label;
  return element;
}

function group(parent, className, label) {
  const element = node('div', className, parent);
  element.setAttribute('role', 'group');
  element.setAttribute('aria-label', label);
  return element;
}

const palette = group(editor, 'paint-palette', t('Barvy'));
const sheet = node('div', 'paint-sheet', editor);
const canvas = node('canvas', 'paint-paper', sheet);
canvas.width = paperWidth;
canvas.height = paperHeight;
canvas.tabIndex = 0;
canvas.setAttribute('aria-label', t('Papír na malování'));
canvas.setAttribute('aria-describedby', 'paint-keyboard-help');
const keyboardCursor = node('span', 'paint-cursor', sheet);
keyboardCursor.hidden = true;
keyboardCursor.setAttribute('aria-hidden', 'true');
const settings = node('div', 'paint-settings', editor);
const brushes = group(settings, 'paint-brushes', t('Malířské nástroje'));
const tip = node('p', 'paint-tip', settings);
const actions = group(editor, 'paint-actions', t('Úpravy obrázku'));
const undoButton = button(actions, t('Zpět'));
const redoButton = button(actions, t('Znovu'));
const clearButton = button(actions, t('Čistý papír'));
const saveButton = button(actions, t('Uložit obrázek'), 'button button-primary');
const result = node('div', 'paint-result', editor);
const keyboardHelp = node('p', 'paint-visually-hidden', editor);
keyboardHelp.id = 'paint-keyboard-help';
keyboardHelp.textContent = t('Šipky posouvají štětec. Mezerníkem štětec položíš a zvedneš. Escape tah ukončí.');

const model = watercolor();
const graphics = canvas.getContext('2d', {alpha: false});
const pixels = graphics.createImageData(paperWidth, paperHeight);
const history = [];
const future = [];
const historyLimit = 6;
const cursor = {x: paperWidth / 2, y: paperHeight / 2, pressure: 1};
let color = 'blue';
let mode = 'paint';
let activePointer = null;
let stroke;
let current;
let spacingLeft;
let keyboardStroke = false;
let animation = 0;
let lastStep = 0;
let hasMarks = false;
let started = false;
let revision = 0;

const colors = {
  red: t('Červená'), orange: t('Oranžová'), yellow: t('Žlutá'), green: t('Zelená'),
  blue: t('Modrá'), violet: t('Fialová'), brown: t('Hnědá'), black: t('Černá'),
};
const swatches = Object.entries(colors).map(([id, name]) => {
  const swatch = button(palette, '', `paint-swatch paint-swatch-${id}`);
  swatch.setAttribute('aria-label', name);
  swatch.title = name;
  swatch.addEventListener('click', () => select('paint', id));
  return [id, swatch];
});

const modes = {
  paint: [t('Štětec'), t('Zkus překrýt dva mokré tahy. Barvy se na papíře smíchají.')],
  water: [t('Čistá voda'), t('Přetři barvu čistou vodou a sleduj, jak se rozpíjí.')],
  blot: [t('Houbička'), t('Houbičkou odsaješ vodu a zesvětlíš barvu.')],
};
const brushButtons = Object.entries(modes).map(([id, [label]]) => {
  const control = button(brushes, label);
  control.addEventListener('click', () => select(id));
  return [id, control];
});

function select(nextMode, nextColor = color) {
  mode = nextMode;
  color = nextColor;
  for (const [id, control] of swatches) control.setAttribute('aria-pressed', id === color && mode === 'paint');
  for (const [id, control] of brushButtons) control.setAttribute('aria-pressed', id === mode);
  wetness.disabled = mode !== 'paint';
  tip.textContent = modes[mode][1];
}

function slider(label, min, max, value) {
  const field = node('label', 'paint-slider', settings);
  node('span', '', field).textContent = label;
  const input = node('input', '', field);
  input.type = 'range';
  input.min = min;
  input.max = max;
  input.value = value;
  return input;
}

const size = slider(t('Velikost štětce'), 4, 60, 25);
const wetness = slider(t('Voda ve štětci'), 0, 100, 72);
const download = downloadResult(result, {
  download: t('Stáhnout soubor'), edit: t('Pokračovat v malování'),
  ready: t('Obrázek je připravený ke stažení.'), returnTo: canvas,
}, () => emitEditorEvent('download', {format: 'png'}));

function render() {
  const bounds = model.render(pixels.data);
  if (bounds) {
    const {left, top, right, bottom} = bounds;
    graphics.putImageData(pixels, 0, 0, left, top, right - left, bottom - top);
  }
}

function animate(now) {
  animation = 0;
  if (now - lastStep < 38) {
    schedule();
    return;
  }
  lastStep = now;
  const wet = model.step();
  render();
  if (wet || stroke) schedule();
}

function schedule() {
  if (!animation) animation = requestAnimationFrame(animate);
}

function snapshot() {
  return {paper: model.snapshot(), hasMarks};
}

function remember() {
  history.push(snapshot());
  if (history.length > historyLimit) history.shift();
  future.length = 0;
}

function updateButtons() {
  undoButton.disabled = !history.length || Boolean(stroke);
  redoButton.disabled = !future.length || Boolean(stroke);
  clearButton.disabled = !hasMarks || Boolean(stroke);
  saveButton.disabled = !hasMarks || Boolean(stroke);
}

function resetDownload() {
  revision++;
  download.clear();
}

function restore(from, to) {
  if (stroke || !from.length) return;
  to.push(snapshot());
  const previous = from.pop();
  model.restore(previous.paper);
  hasMarks = previous.hasMarks;
  resetDownload();
  render();
  schedule();
  updateButtons();
}

function dab(point) {
  const pressure = point.pressure;
  model.stamp(point.x, point.y, {
    ...stroke, radius: stroke.radius * (0.68 + pressure * 0.32), pressure: 0.42 + pressure * 0.58,
  });
}

function begin(point) {
  if (stroke || (!hasMarks && mode === 'blot')) return false;
  remember();
  resetDownload();
  stroke = {
    radius: Number(size.value), wetness: mode === 'water' ? 1 : Number(wetness.value) / 100,
    pigment: pigments[color], mode,
  };
  current = point;
  spacingLeft = Math.max(1.3, stroke.radius * 0.32);
  dab(point);
  if (mode === 'paint') hasMarks = true;
  if (!started) {
    emitEditorEvent('start');
    started = true;
  }
  updateButtons();
  render();
  schedule();
  return true;
}

function move(point) {
  const dx = point.x - current.x;
  const dy = point.y - current.y;
  const distance = Math.hypot(dx, dy);
  const spacing = Math.max(1.3, stroke.radius * 0.32);
  while (spacingLeft <= distance) {
    const fraction = spacingLeft / distance;
    dab({
      x: current.x + dx * fraction, y: current.y + dy * fraction,
      pressure: current.pressure + (point.pressure - current.pressure) * fraction,
    });
    spacingLeft += spacing;
  }
  spacingLeft -= distance;
  current = point;
}

function finish() {
  stroke = undefined;
  keyboardStroke = false;
  activePointer = null;
  updateButtons();
}

function pointerPoint(event, bounds) {
  return {
    x: Math.max(0, Math.min(paperWidth - 1, (event.clientX - bounds.left) * paperWidth / bounds.width)),
    y: Math.max(0, Math.min(paperHeight - 1, (event.clientY - bounds.top) * paperHeight / bounds.height)),
    pressure: event.pointerType === 'pen' && event.pressure > 0 ? event.pressure : 1,
  };
}

canvas.addEventListener('pointerdown', (event) => {
  if (!event.isPrimary || event.button !== 0 || stroke) return;
  const point = pointerPoint(event, canvas.getBoundingClientRect());
  if (!begin(point)) return;
  Object.assign(cursor, point);
  activePointer = event.pointerId;
  keyboardCursor.hidden = true;
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener('pointermove', (event) => {
  if (event.pointerId !== activePointer) return;
  const bounds = canvas.getBoundingClientRect();
  const points = event.getCoalescedEvents?.();
  for (const sample of points?.length ? points : [event]) move(pointerPoint(sample, bounds));
  Object.assign(cursor, current);
});
canvas.addEventListener('pointerup', (event) => {
  if (event.pointerId !== activePointer) return;
  move(pointerPoint(event, canvas.getBoundingClientRect()));
  finish();
});
for (const name of ['pointercancel', 'lostpointercapture']) {
  canvas.addEventListener(name, (event) => {
    if (event.pointerId === activePointer) finish();
  });
}
window.addEventListener('blur', finish);

function showCursor() {
  keyboardCursor.style.left = `${cursor.x / paperWidth * 100}%`;
  keyboardCursor.style.top = `${cursor.y / paperHeight * 100}%`;
  keyboardCursor.hidden = false;
}

const directions = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]};
canvas.addEventListener('keydown', (event) => {
  if (activePointer !== null) return;
  if (event.key === 'Escape' && keyboardStroke) {
    finish();
  } else if (event.key === ' ') {
    if (!event.repeat) {
      showCursor();
      if (keyboardStroke) finish();
      else keyboardStroke = begin({...cursor, pressure: 1});
    }
  } else if (Object.hasOwn(directions, event.key)) {
    const [dx, dy] = directions[event.key];
    const step = event.shiftKey ? 20 : 6;
    cursor.x = Math.max(0, Math.min(paperWidth - 1, cursor.x + dx * step));
    cursor.y = Math.max(0, Math.min(paperHeight - 1, cursor.y + dy * step));
    showCursor();
    if (keyboardStroke) move({...cursor, pressure: 1});
  } else {
    return;
  }
  event.preventDefault();
});
canvas.addEventListener('blur', () => {
  if (keyboardStroke) finish();
  keyboardCursor.hidden = true;
});

undoButton.addEventListener('click', () => restore(history, future));
redoButton.addEventListener('click', () => restore(future, history));
clearButton.addEventListener('click', () => {
  remember();
  model.clear();
  hasMarks = false;
  resetDownload();
  render();
  updateButtons();
});
saveButton.addEventListener('click', () => {
  const version = revision;
  emitEditorEvent('export_start', {format: 'png'});
  render();
  canvas.toBlob((blob) => {
    if (version !== revision) return;
    if (!blob) {
      result.querySelector('[role="status"]').textContent = t('Obrázek se nepodařilo uložit. Zkus to znovu.');
      emitEditorEvent('export_error', {format: 'png', error_code: 'export_failed'});
      return;
    }
    download.show(blob, t('moje-malovani.png'));
    emitEditorEvent('export_success', {format: 'png'});
  }, 'image/png');
});

select(mode);
render();
updateButtons();
observeEditorSize(editor);
