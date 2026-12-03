import {t, toolLocale} from './tool-i18n.mjs';
import {photoPicker, selectField, templatePicker} from '../controls.mjs';
import {calendarEventInYear, calendarEvents, calendarHolidays, calendarLocale, firstYear, holidayCountries, lastYear, suggestedCalendarYear} from './calendar-data.mjs';
import {calendarMotifs, calendarPage} from './calendar-layout.mjs';
import {calendarPhotoRenderer} from './calendar-photos.mjs';
import {checkboxField, editorButton, mountPrintEditor, textField} from './print-editor.mjs';

const locale = calendarLocale(toolLocale);
const labels = [...locale.months, t("Titulní strana")];
const coverIndex = 12;
const monthIndexes = locale.months.map((_, index) => index);
const photos = Array(labels.length).fill(null);
const events = [];
const state = {selected: 0};
const slotTransfer = 'application/x-rodinka-calendar-slot';
const year = textField(t("Rok kalendáře"), {type: 'number', value: String(suggestedCalendarYear())});
year.input.min = firstYear;
year.input.max = lastYear;
const orientation = selectField(t("Orientace A4"), [['portrait', t("Na výšku")], ['landscape', t("Na šířku")]], 'portrait');
const template = templatePicker(t("Vzhled fotokalendáře"), calendarMotifs, 'minimal');
const cover = checkboxField(t("Přidat titulní stranu"));
const binding = checkboxField(t("Nechat místo na vazbu nebo zavěšení"));
const notes = checkboxField(t("Přidat místo na poznámky"));
const weekends = checkboxField(t("Zvýraznit víkendy"), true);
const weeks = checkboxField(t("Přidat čísla týdnů (ISO)"));
const country = selectField(t("Svátky podle země"), [], '');
const photoList = document.createElement('div');
photoList.className = 'free-tool-calendar-months';
const bulkState = document.createElement('p');
bulkState.setAttribute('role', 'status');
const quality = document.createElement('p');
quality.setAttribute('role', 'status');
const renderer = calendarPhotoRenderer((dpi) => {
  quality.textContent = dpi < 220 ? t("Tento výřez má pro tisk nízké rozlišení (asi {0} DPI). Zmenšete přiblížení nebo vyberte větší fotku.", dpi) : '';
});

function settingGroup(label, ...fields) {
  const details = document.createElement('details');
  details.className = 'free-tool-personal';
  const summary = document.createElement('summary');
  summary.textContent = label;
  details.append(summary, ...fields);
  return details;
}

function updateCountries() {
  const previous = country.select.value;
  const options = holidayCountries(Number(year.input.value));
  country.select.replaceChildren(new Option(t("Bez zobrazení svátků"), ''),
    ...options.map(([id, name]) => new Option(name, id)));
  country.select.value = options.some(([id]) => id === previous) ? previous : '';
}

function createPhoto(file) {
  return {file, zoom: 1, x: 0.5, y: 0.5};
}

function assignBatch(files) {
  if (!files.length) return;
  const available = photos.flatMap((photo, index) => photo ? [] : [index]);
  const count = Math.min(available.length, files.length);
  for (let index = 0; index < count; index += 1) photos[available[index]] = createPhoto(files[index]);
  if (available.slice(0, count).includes(coverIndex)) cover.input.checked = true;
  bulkState.textContent = count ? t("Přiřazeno {0} z {1} vybraných fotek. Obsazené měsíce můžete upravit jednotlivě.", count, files.length)
    : t("Všechna místa jsou obsazená. Vyberte měsíc a nahraďte jeho fotku.");
  if (count) applyChange();
}

const batch = photoPicker(t("Vybrat více fotek"), {multiple: true, onFiles: assignBatch});
batch.wrapper.classList.add('free-tool-drop-target');
const batchHint = document.createElement('p');
batchHint.textContent = t("Vyberte soubory nebo je sem přetáhněte. Prvních 12 volných míst patří měsícům, další fotka může být na titulní straně.");
batch.wrapper.append(batchHint);
batch.wrapper.addEventListener('dragover', (event) => {
  if (event.dataTransfer.types.includes('Files')) event.preventDefault();
});
batch.wrapper.addEventListener('drop', (event) => {
  if (!event.dataTransfer.files.length) return;
  event.preventDefault();
  assignBatch([...event.dataTransfer.files]);
});

const selectedTitle = document.createElement('h3');
const filename = document.createElement('p');
filename.className = 'free-tool-calendar-filename';
const replace = photoPicker(t("Vybrat nebo nahradit fotku pro tuto stranu"), {onFiles(files) {
  if (files.length) setPhoto(state.selected, files[0]);
}});
const move = selectField(t("Přesunout nebo vyměnit fotku s"), [], '');
const swap = editorButton(t("Přesunout fotku"));
const remove = editorButton(t("Odebrat fotku"));
const photoSettings = document.createElement('div');
photoSettings.className = 'free-tool-items';
const cropChoices = [
  ['zoom', t("Přiblížení"), 100, 300],
  ['x', t("Vodorovná pozice"), 0, 100],
  ['y', t("Svislá pozice"), 0, 100],
].map(([key, label, min, max]) => {
  const field = textField(label, {type: 'range', value: key === 'zoom' ? 100 : 50});
  field.input.min = min;
  field.input.max = max;
  field.input.step = key === 'zoom' ? 5 : 1;
  field.input.addEventListener('input', () => {
    if (photos[state.selected]) photos[state.selected][key] = Number(field.input.value) / 100;
  });
  return {key, ...field};
});
photoSettings.append(filename, ...cropChoices.map(({wrapper}) => wrapper), move.wrapper, swap, remove, quality);

function activeIndexes() {
  return cover.input.checked ? [coverIndex, ...monthIndexes] : monthIndexes;
}

const previous = editorButton(t("Předchozí strana"));
const next = editorButton(t("Další strana"));
const position = document.createElement('p');
position.setAttribute('role', 'status');
const pagination = document.createElement('div');
pagination.className = 'free-tool-calendar-pagination';
pagination.append(previous, position, next);
previous.addEventListener('click', () => changePage(-1));
next.addEventListener('click', () => changePage(1));

function changePage(delta) {
  const pages = activeIndexes();
  selectPage(pages[pages.indexOf(state.selected) + delta]);
}

function selectPage(index) {
  state.selected = index;
  syncPageControls();
  editor.refresh({invalidate: false});
}

function setPhoto(index, file) {
  photos[index] = createPhoto(file);
  if (index === coverIndex) cover.input.checked = true;
  state.selected = index;
  applyChange();
}

function movePhoto(from, to) {
  if (from === to || !photos[from] || !labels[to]) return;
  [photos[from], photos[to]] = [photos[to], photos[from]];
  if (to === coverIndex) cover.input.checked = true;
  state.selected = to;
  applyChange();
}

swap.addEventListener('click', () => {
  if (move.select.value) movePhoto(state.selected, Number(move.select.value));
});
remove.addEventListener('click', () => {
  photos[state.selected] = null;
  applyChange();
  replace.input.focus();
});

const slots = labels.map((label, index) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'free-tool-calendar-slot';
  const status = document.createElement('span');
  button.append(label, status);
  button.addEventListener('click', () => selectPage(index));
  button.addEventListener('dragstart', (event) => {
    if (!photos[index]) return;
    event.dataTransfer.setData(slotTransfer, String(index));
    event.dataTransfer.effectAllowed = 'move';
  });
  button.addEventListener('dragover', (event) => {
    if (event.dataTransfer.types.includes('Files') || event.dataTransfer.types.includes(slotTransfer)) event.preventDefault();
  });
  button.addEventListener('drop', (event) => {
    event.preventDefault();
    const [file] = event.dataTransfer.files;
    if (file) setPhoto(index, file);
    else {
      const from = event.dataTransfer.getData(slotTransfer);
      if (from !== '') movePhoto(Number(from), index);
    }
  });
  photoList.append(button);
  return {button, status};
});

function syncPageControls() {
  const active = activeIndexes();
  if (!active.includes(state.selected)) state.selected = 0;
  for (const [index, {button, status}] of slots.entries()) {
    button.hidden = !active.includes(index);
    status.textContent = photos[index] ? t("S fotkou") : t("Bez fotky");
    button.draggable = Boolean(photos[index]);
    button.setAttribute('aria-pressed', String(index === state.selected));
  }
  const current = active.indexOf(state.selected);
  previous.disabled = current === 0;
  next.disabled = current === active.length - 1;
  position.textContent = t("{0} ({1} z {2})", labels[state.selected], current + 1, active.length);
  selectedTitle.textContent = t("Fotka pro stranu: {0}", labels[state.selected]);
  const photo = photos[state.selected];
  photoSettings.hidden = !photo;
  filename.textContent = photo?.file.name || '';
  quality.textContent = '';
  if (!photo) renderer.releasePreview();
  for (const {key, input} of cropChoices) input.value = 100 * (photo?.[key] ?? (key === 'zoom' ? 1 : 0.5));
  move.select.replaceChildren(new Option(t("Vyberte cílovou stranu"), ''),
    ...labels.flatMap((label, index) => index === state.selected ? [] : [new Option(label, index)]));
}

function applyChange() {
  editor.start();
  syncPageControls();
  editor.refresh();
}

const eventKind = selectField(t("Typ významného dne"), [
  ['birthday', t("Narozeniny s výpočtem věku")],
  ['yearly', t("Výročí nebo jiná každoroční událost")],
  ['once', t("Jednorázová událost")],
], 'birthday');
const date = textField(t("Datum narození"), {type: 'date'});
const eventName = textField(t("Název dne"), {limit: 32});
const addEvent = editorButton(t("Přidat významný den"));
const eventList = document.createElement('ul');
eventList.className = 'free-tool-calendar-events';
const eventStatus = document.createElement('p');
eventStatus.setAttribute('role', 'status');
const eventFormat = new Intl.DateTimeFormat(toolLocale, {timeZone: 'UTC', dateStyle: 'medium'});
const monthDayFormat = new Intl.DateTimeFormat(toolLocale, {timeZone: 'UTC', month: 'long', day: 'numeric'});

function syncEventFields() {
  const birthday = eventKind.select.value === 'birthday';
  date.wrapper.firstChild.textContent = birthday ? t("Datum narození") : t("Datum významného dne");
  eventName.wrapper.firstChild.textContent = birthday ? t("Jméno oslavence") : t("Název dne");
  eventName.input.placeholder = birthday ? t("Například Táta") : t("Například Výročí svatby");
  eventStatus.textContent = '';
}

function refreshEventLabels() {
  const value = Number(year.input.value);
  for (const item of events) {
    const occurrence = calendarEventInYear(item, value);
    const display = new Date(`${occurrence?.key || item.date}T00:00:00Z`);
    const format = item.kind === 'once' ? eventFormat : monthDayFormat;
    const suffix = occurrence ? '' : t(" (v tomto roce se nezobrazí)");
    item.summary.textContent = t("{0} – {1}{2}", format.format(display), occurrence?.title || item.label, suffix);
  }
}

eventKind.select.addEventListener('input', syncEventFields);
syncEventFields();
addEvent.addEventListener('click', () => {
  const enteredDate = date.input.valueAsDate;
  const validDate = enteredDate && enteredDate.getUTCFullYear() <= 9999;
  if (!validDate || !eventName.input.value.trim()) {
    eventStatus.textContent = t("Vyplňte datum a název významného dne.");
    (validDate ? eventName.input : date.input).focus();
    return;
  }
  const calendarYear = Number(year.input.value);
  if (!Number.isInteger(calendarYear) || calendarYear < firstYear || calendarYear > lastYear) {
    eventStatus.textContent = t("Zadejte rok od 1900 do 2199.");
    year.input.focus();
    return;
  }
  const kind = eventKind.select.value;
  if (kind === 'once' && enteredDate.getUTCFullYear() !== calendarYear) {
    eventStatus.textContent = t("Jednorázovou událost zadejte v roce {0}, nebo vyberte jiný typ.", calendarYear);
    date.input.focus();
    return;
  }
  const item = document.createElement('li');
  const summary = document.createElement('span');
  const event = {date: date.input.value, label: eventName.input.value.trim(), kind, summary};
  events.push(event);
  refreshEventLabels();
  const remove = editorButton(t("Odebrat"));
  remove.setAttribute('aria-label', t("Odebrat významný den: {0}", event.label));
  remove.addEventListener('click', () => {
    events.splice(events.indexOf(event), 1);
    item.remove();
    editor.refresh();
    addEvent.focus();
  });
  item.append(summary, remove);
  eventList.append(item);
  eventName.input.value = '';
  if (calendarEventInYear(event, calendarYear)) {
    eventStatus.textContent = t("Významný den byl přidán.");
    state.selected = enteredDate.getUTCMonth();
  } else {
    eventStatus.textContent = t("Významný den byl uložen. V tomto roce se nezobrazí.");
  }
  applyChange();
});

let latestPreview = 0;

function options() {
  const value = Number(year.input.value);
  if (!Number.isInteger(value) || value < firstYear || value > lastYear) throw new Error('calendar_year');
  return {
    year: value, locale, orientation: orientation.select.value,
    motif: calendarMotifs.find(({id}) => id === template.select.value),
    binding: binding.input.checked, notes: notes.input.checked, weekends: weekends.input.checked,
    weeks: weeks.input.checked, holidays: calendarHolidays(country.select.value, value),
    events: calendarEvents(events, value),
  };
}

function buildPreview() {
  const current = ++latestPreview;
  const selected = state.selected;
  const photo = photos[selected];
  const picture = renderer.picture(photo, {
    label: labels[selected], isCurrent: () => current === latestPreview && state.selected === selected && photos[selected] === photo,
  });
  return [calendarPage(options(), selected, picture)];
}

function buildPdf() {
  const snapshot = options();
  return activeIndexes().map((index) => calendarPage(snapshot, index, renderer.picture(photos[index], {label: labels[index]})));
}

year.input.addEventListener('input', () => {
  updateCountries();
  eventStatus.textContent = '';
  refreshEventLabels();
});
cover.input.addEventListener('input', syncPageControls);
template.select.addEventListener('input', () => { if (template.select.value === 'notes') notes.input.checked = true; });
template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
updateCountries();
syncPageControls();

const editor = mountPrintEditor({
  fields: [
    year.wrapper, orientation.wrapper, template.wrapper, cover.wrapper,
    batch.wrapper, bulkState, photoList, selectedTitle, replace.wrapper, photoSettings,
    settingGroup(t("Volby tisku a kalendáře"), binding.wrapper, notes.wrapper, weekends.wrapper, weeks.wrapper, country.wrapper),
    settingGroup(t("Narozeniny, výročí a další významné dny"), eventKind.wrapper, date.wrapper, eventName.wrapper,
      addEvent, eventStatus, eventList),
  ],
  previewControls: [pagination],
  actions: [{
    label: t("Připravit fotokalendář v PDF"), filename: t("rodinny-fotokalendar.pdf"), format: 'pdf',
    paper: () => 'a4', orientation: () => orientation.select.value, documents: buildPdf,
  }],
  pages: buildPreview, returnTo: year.input, templateIds: calendarMotifs.map(({id}) => id),
  cancellable: true,
});
