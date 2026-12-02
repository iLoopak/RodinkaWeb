import {t} from './tool-i18n.mjs';
import {selectField, templatePicker} from '../controls.mjs';
import {checkboxField, editorButton, mountPrintEditor, textField} from './print-editor.mjs';
import {defaultSchoolYear, scheduleColors, scheduleDays, scheduleMotifs, schedulePage, subjectKey} from './schedule-layout.mjs';

const maxPeriods = 10;
const size = selectField(t("Formát rozvrhu"), [['a4', t("A4 na šířku")], ['a5', t("A5 na šířku")]], 'a4');
const motif = templatePicker('Vzhled rozvrhu', scheduleMotifs, 'notebook');
const person = textField(t("Jméno dítěte"), {limit: 42});
const classroom = textField(t("Třída"), {limit: 15});
const year = textField(t("Školní rok"), {limit: 15, value: defaultSchoolYear()});
const count = selectField(t("Počet vyučovacích hodin"), Array.from({length: maxPeriods}, (_, i) => [i + 1, i + 1]), '7');
const view = selectField(t("Zobrazit v editoru"), [...scheduleDays.map((day, index) => [index, day]), ['all', t("Všechny dny")]], '0');
const blank = checkboxField(t("Prázdný rozvrh k ručnímu vyplnění"));
const showActivities = checkboxField(t("Přidat odpolední aktivity"));
const showNotes = checkboxField(t("Přidat poznámky"), true);
const notes = textField(t("Poznámky k rozvrhu"), {limit: 130, lines: 2});
const subjectColors = new Map();
const subject = selectField(t("Předmět k obarvení"), [], '');
const chooseColor = selectField(t("Barva předmětu"), [['', t("Bez barvy")], ...scheduleColors.map(([id, label]) => [id, label])], '');
const copyFrom = selectField(t("Zdrojová hodina"), [], '');
const copyTo = selectField(t("Cílová hodina"), [], '');
const copy = editorButton(t("Zkopírovat předmět"));
const copyStatus = document.createElement('p');
copyStatus.setAttribute('role', 'status');
const scroll = document.createElement('div');
scroll.className = 'free-tool-schedule-scroll';
scroll.tabIndex = 0;
scroll.setAttribute('role', 'region');
scroll.setAttribute('aria-label', t("Tabulka předmětů a časů"));

const table = document.createElement('table');
table.className = 'free-tool-schedule-table';
const caption = document.createElement('caption');
caption.textContent = t("Předměty a časy vyučování");
table.append(caption);
const headings = table.createTHead().insertRow();
for (const label of [t("Hodina a čas"), ...scheduleDays]) {
  const heading = document.createElement('th');
  heading.scope = 'col';
  heading.textContent = label;
  headings.append(heading);
}
const body = table.createTBody();
scroll.append(table);

function cellInput(label, localType, maxLength) {
  const input = document.createElement('input');
  input.type = localType;
  if (maxLength) input.maxLength = maxLength;
  input.setAttribute('aria-label', label);
  return input;
}

const periods = Array.from({length: maxPeriods}, (_, index) => {
  const number = index + 1;
  const row = body.insertRow();
  const first = document.createElement('th');
  first.scope = 'row';
  const times = document.createElement('div');
  times.className = 'free-tool-schedule-times';
  const start = cellInput(t("{0}. hodina od", number), 'time');
  const end = cellInput(t("{0}. hodina do", number), 'time');
  times.append(start, end);
  first.append(t("{0}. hodina", number), times);
  row.append(first);
  const subjects = scheduleDays.map((day) => {
    const cell = row.insertCell();
    const field = cellInput(t("{0}, {1}. hodina", day, number), 'text', 34);
    cell.append(field);
    field.addEventListener('input', syncSubjects);
    return field;
  });
  return {row, start, end, subjects};
});

const afternoon = body.insertRow();
const afternoonHeader = document.createElement('th');
afternoonHeader.scope = 'row';
afternoonHeader.textContent = t("Odpoledne");
afternoon.append(afternoonHeader);
const activity = scheduleDays.map((day) => {
  const field = cellInput(t("{0}, odpolední aktivita", day), 'text', 32);
  afternoon.insertCell().append(field);
  return field;
});

function section(label, ...fields) {
  const panel = document.createElement('details');
  panel.className = 'free-tool-personal free-tool-schedule-panel';
  const title = document.createElement('summary');
  title.textContent = label;
  panel.append(title, ...fields);
  return panel;
}

function applyOptions(select, options, placeholder) {
  const previous = select.value;
  select.replaceChildren(new Option(placeholder, ''), ...options.map(([id, label]) => new Option(label, id)));
  if (options.some(([id]) => id === previous)) select.value = previous;
}

const copyLocations = new Map();
function syncRows() {
  const selected = view.select.value;
  const active = Number(count.select.value);
  periods.forEach(({row}, index) => { row.hidden = index >= active; });
  afternoon.hidden = !showActivities.input.checked;
  for (const row of [headings, ...periods.map(({row}) => row), afternoon]) {
    [...row.cells].slice(1).forEach((cell, day) => { cell.hidden = selected !== 'all' && Number(selected) !== day; });
  }
  copyLocations.clear();
  periods.slice(0, active).forEach(({subjects}, index) => {
    subjects.forEach((field, day) => copyLocations.set(`${day}-${index}`, field));
  });
  const addresses = [...copyLocations].map(([id, field]) => [id, field.getAttribute('aria-label')]);
  applyOptions(copyFrom.select, addresses, t("Vyberte hodinu"));
  applyOptions(copyTo.select, addresses, t("Vyberte hodinu"));
  notes.wrapper.hidden = !showNotes.input.checked;
  syncSubjects();
}

function syncSubjects() {
  const names = new Map();
  for (const {subjects} of periods.slice(0, Number(count.select.value))) {
    for (const field of subjects) {
      const key = subjectKey(field.value);
      if (key && !names.has(key)) names.set(key, field.value.trim());
      field.dataset.color = subjectColors.get(key) || '';
    }
  }
  applyOptions(subject.select, [...names], t("Vyberte předmět"));
  chooseColor.select.disabled = !subject.select.value;
  chooseColor.select.value = subjectColors.get(subject.select.value) || '';
}

const refreshOptions = () => { syncRows(); };
for (const field of [count.select, showActivities.input, showNotes.input]) {
  field.addEventListener('input', refreshOptions);
}
view.select.addEventListener('input', (event) => {
  event.stopPropagation();
  syncRows();
});
subject.select.addEventListener('input', () => {
  chooseColor.select.disabled = !subject.select.value;
  chooseColor.select.value = subjectColors.get(subject.select.value) || '';
});
chooseColor.select.addEventListener('input', () => {
  subjectColors.set(subject.select.value, chooseColor.select.value);
  syncSubjects();
});
copy.addEventListener('click', () => {
  const source = copyLocations.get(copyFrom.select.value);
  const target = copyLocations.get(copyTo.select.value);
  if (!source || !target || source === target || !source.value.trim()) {
    copyStatus.textContent = t("Vyberte vyplněnou zdrojovou hodinu a jinou cílovou hodinu.");
    return;
  }
  target.value = source.value;
  syncSubjects();
  editor.start();
  editor.refresh();
  copyStatus.textContent = t("Předmět byl zkopírován.");
});

syncRows();
const pages = () => [schedulePage({
  size: size.select.value, motif: scheduleMotifs.find(({id}) => id === motif.select.value),
  person: person.input.value.trim(), classroom: classroom.input.value.trim(), schoolYear: year.input.value.trim(),
  periods: periods.slice(0, Number(count.select.value)).map(({start, end, subjects}) => ({
    start: start.value, end: end.value, subjects: subjects.map(({value}) => value.trim()),
  })),
  activity: showActivities.input.checked ? activity.map(({value}) => value.trim()) : null,
  showNotes: showNotes.input.checked, notes: notes.input.value.trim(), blank: blank.input.checked,
  colors: new Map(subjectColors),
})];
const paper = () => size.select.value;
const editor = mountPrintEditor({
  fields: [size.wrapper, motif.wrapper, blank.wrapper, person.wrapper, classroom.wrapper, year.wrapper, count.wrapper,
    view.wrapper, showActivities.wrapper, scroll, section(t("Barvy předmětů"), subject.wrapper, chooseColor.wrapper),
    section(t("Kopírování předmětu"), copyFrom.wrapper, copyTo.wrapper, copy, copyStatus),
    showNotes.wrapper, notes.wrapper],
  actions: [
    {label: t("Připravit rozvrh v PDF"), filename: t("rozvrh-hodin.pdf"), format: 'pdf', paper, orientation: 'landscape', documents: pages},
    {label: t("Připravit rozvrh jako PNG"), filename: t("rozvrh-hodin.png"), format: 'png', paper, orientation: 'landscape', documents: pages},
  ],
  pages, returnTo: person.input, templateIds: scheduleMotifs.map(({id}) => id),
});
motif.select.addEventListener('change', () => editor.track('template_select', {template_id: motif.select.value}));
