import {t} from './tool-i18n.mjs';
import {selectField, templatePicker} from '../controls.mjs';
import {checkboxField, editorButton, mountPrintEditor, pictureField, textField} from './print-editor.mjs';
import {foldedGreeting, greetingFormats, greetingMotifs, greetingPage, greetingTypes, suggestedPfYear} from './greeting-layout.mjs';

const type = selectField(t("Typ přání"), greetingTypes.map(([id, label]) => [id, label]), 'combined');
const template = templatePicker(t("Vánoční motiv"), greetingMotifs, 'magic');
const format = selectField(t("Formát přání"), greetingFormats, 'square');
const year = textField(t("Rok PF"), {limit: 4, value: String(suggestedPfYear())});
year.input.inputMode = 'numeric';
const message = textField(t("Text přání"), {limit: 180, lines: 4, value: greetingTypes[2][2]});
const signature = textField(t("Podpis (volitelné)"), {limit: 46});
const restore = editorButton(t("Použít text předlohy"));
const collage = checkboxField(t("Vytvořit koláž z více fotek"));
const fold = checkboxField(t("Připravit skládací PDF na A4"));
const pictures = [
  pictureField(() => editor.refresh(), t("První fotka nebo obrázek (volitelné)")),
  pictureField(() => editor.refresh(), t("Druhá fotka nebo obrázek (volitelné)")),
  pictureField(() => editor.refresh(), t("Třetí fotka nebo obrázek (volitelné)")),
];
const collageFields = document.createElement('div');
collageFields.className = 'free-tool-items';
collageFields.hidden = true;
collageFields.append(...pictures.slice(1).flatMap(({fields}) => fields));
let customized = false;

function resetMessage() {
  message.input.value = greetingTypes.find(([id]) => id === type.select.value)[2];
}

type.select.addEventListener('input', () => {
  year.wrapper.hidden = type.select.value === 'christmas';
  if (!customized) resetMessage();
});
message.input.addEventListener('input', () => { customized = true; });
collage.input.addEventListener('input', () => { collageFields.hidden = !collage.input.checked; });

const card = () => greetingPage({
  type: type.select.value, format: format.select.value, message: message.input.value,
  signature: signature.input.value, year: year.input.value,
  motif: greetingMotifs.find(({id}) => id === template.select.value),
  pictures: (collage.input.checked ? pictures : pictures.slice(0, 1)).map((item) => item.current()).filter(Boolean),
});
const pages = () => [fold.input.checked ? foldedGreeting(card()) : card()];
const paper = () => format.select.value === 'square' ? 'square' : 'a6';
const editor = mountPrintEditor({
  fields: [type.wrapper, template.wrapper, format.wrapper, year.wrapper, message.wrapper, restore,
    signature.wrapper, ...pictures[0].fields, collage.wrapper, collageFields, fold.wrapper],
  actions: [
    {label: t("Připravit přání jako PNG"), filename: t("vanocni-prani-pf.png"), format: 'png',
      paper, documents: () => [card()]},
    {label: t("Připravit PDF k tisku"), filename: t("vanocni-prani-pf.pdf"), format: 'pdf',
      paper: () => fold.input.checked ? 'a4' : paper(), documents: pages},
  ],
  pages, returnTo: message.input, templateIds: greetingMotifs.map(({id}) => id),
});
restore.addEventListener('click', () => {
  customized = false;
  resetMessage();
  editor.refresh();
});
template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
