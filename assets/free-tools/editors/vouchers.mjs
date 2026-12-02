import {selectField, templatePicker} from '../controls.mjs';
import {checkboxField, editorButton, mountPrintEditor, pictureField, textField} from './print-editor.mjs';
import {voucherMotifs, voucherPage, voucherPresets, voucherSheets} from './voucher-layout.mjs';

const cards = [];
const list = document.createElement('div');
list.className = 'free-tool-items';
list.tabIndex = -1;
const add = editorButton('Přidat další poukázku');
const marks = checkboxField('Ořezové značky v PDF', true);
const png = selectField('Poukázka pro samostatné PNG', [], '0');
const maxCards = 12;

function updateList() {
  const selected = Math.min(Number(png.select.value) || 0, cards.length - 1);
  png.select.replaceChildren();
  for (const [index, item] of cards.entries()) {
    const label = `Poukázka ${index + 1}${item.title.value.trim() ? `: ${item.title.value.trim()}` : ''}`;
    item.summary.textContent = label;
    item.remove.disabled = cards.length === 1;
    png.select.add(new Option(label, index));
  }
  png.select.value = selected;
  add.disabled = cards.length >= maxCards;
}

function addVoucher() {
  const defaults = voucherPresets[cards.length];
  const preset = selectField('Předloha poukázky', voucherPresets.map(([id, name]) => [id, name]), defaults[0]);
  const template = templatePicker('Vzhled poukázky', voucherMotifs, 'botanical');
  const title = textField('Název poukázky', {limit: 60, value: defaults[1]});
  const description = textField('Popis poukázky', {limit: 160, lines: 2, value: defaults[2]});
  const from = textField('Od koho (volitelné)', {limit: 30});
  const to = textField('Pro koho (volitelné)', {limit: 30});
  const valid = textField('Platnost do (volitelné)', {type: 'date'});
  const terms = textField('Podmínky (volitelné)', {limit: 54});
  const picture = pictureField(() => editor.refresh());
  const group = document.createElement('details');
  group.className = 'free-tool-personal';
  const summary = document.createElement('summary');
  const remove = editorButton('Odebrat poukázku');
  group.append(summary, preset.wrapper, template.wrapper, title.wrapper, description.wrapper,
    from.wrapper, to.wrapper, valid.wrapper, terms.wrapper, ...picture.fields, remove);
  for (const existing of cards) existing.group.open = false;
  group.open = true;
  const item = {
    group, summary, title: title.input, remove,
    page(index) {
      const date = valid.input.valueAsDate;
      return voucherPage({
        title: title.input.value, description: description.input.value, from: from.input.value,
        to: to.input.value, terms: terms.input.value, picture: picture.current(),
        valid: date ? new Intl.DateTimeFormat('cs-CZ', {timeZone: 'UTC'}).format(date) : '',
        motif: voucherMotifs.find(({id}) => id === template.select.value),
      }, index);
    },
  };
  preset.select.addEventListener('input', () => {
    const [id, name, text] = voucherPresets.find(([key]) => key === preset.select.value);
    title.input.value = id === 'custom' ? '' : name;
    description.input.value = text;
    updateList();
  });
  title.input.addEventListener('input', updateList);
  template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
  remove.addEventListener('click', () => {
    if (cards.length < 2) return;
    cards.splice(cards.indexOf(item), 1);
    group.remove();
    updateList();
    editor.refresh();
    add.focus();
  });
  cards.push(item);
  list.append(group);
  updateList();
  return summary;
}

addVoucher();
const pages = () => voucherSheets(cards.map((item, index) => item.page(index)), marks.input.checked);
const editor = mountPrintEditor({
  fields: [list, add, marks.wrapper, png.wrapper],
  actions: [
    {label: 'Připravit sadu v PDF A4', filename: 'rodinne-poukazky.pdf', format: 'pdf', orientation: 'portrait',
      paper: () => 'a4', documents: pages},
    {label: 'Připravit vybranou poukázku jako PNG', filename: 'rodinna-poukazka.png', format: 'png', orientation: 'landscape',
      paper: () => 'custom', documents: () => [cards[Number(png.select.value)].page(Number(png.select.value))]},
  ],
  pages, returnTo: list, templateIds: voucherMotifs.map(({id}) => id),
});
add.addEventListener('click', () => {
  editor.start();
  const summary = addVoucher();
  editor.refresh();
  summary.focus();
});
