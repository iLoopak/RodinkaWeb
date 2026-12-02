import {t} from './tool-i18n.mjs';
import {selectField, templatePicker} from '../controls.mjs';
import {motifs} from './christmas-art.mjs';
import {pictureField, editorButton, mountPrintEditor, textField} from './print-editor.mjs';
import {draftPostcard, postcardDrafts, postcardOnA4, postcardPages} from './postcard-layout.mjs';

function checkbox(text, checked) {
  const wrapper = document.createElement('label');
  const input = document.createElement('input');
  input.type = 'checkbox';
  input.checked = checked;
  wrapper.append(input, text);
  return {wrapper, input};
}

const template = templatePicker(t("Přední ilustrace"), motifs, 'nativity');
const picture = pictureField(() => editor.refresh());
const size = selectField(t("Formát pohlednice"), [['a6', 'A6 (148 × 105 mm)'], ['a5', 'A5 (210 × 148 mm)']], 'a6');
const variant = selectField(t("Textová předloha"), postcardDrafts, 'warm');
const name = textField(t("Jméno dítěte (volitelné)"), {limit: 60});
const message = textField(t("Vzkaz na zadní straně"), {limit: 460, lines: 6, value: draftPostcard('warm')});
const regenerate = editorButton(t("Použít text předlohy"));
const frontText = checkbox(t("Vánoční pozdrav na přední straně"), true);
const signed = checkbox(t("Podpis Ježíška na zadní straně"), true);
const cropMarks = checkbox(t("PDF na A4 s ořezovými značkami"), false);
let customized = false;

function regenerateDraft() {
  message.input.value = draftPostcard(variant.select.value, name.input.value);
}

message.input.addEventListener('input', () => { customized = true; });
for (const input of [name.input, variant.select]) {
  input.addEventListener('input', () => { if (!customized) regenerateDraft(); });
}
const cards = () => postcardPages({
  size: size.select.value,
  motif: motifs.find(({id}) => id === template.select.value),
  name: name.input.value,
  message: message.input.value,
  frontText: frontText.input.checked,
  signed: signed.input.checked,
  picture: picture.current(),
});
const printPages = () => cropMarks.input.checked ? cards().map(postcardOnA4) : cards();
const editor = mountPrintEditor({
  fields: [template.wrapper, ...picture.fields, size.wrapper, name.wrapper, frontText.wrapper, variant.wrapper, message.wrapper,
    regenerate, signed.wrapper, cropMarks.wrapper],
  actions: [
    {label: t("Připravit PDF k tisku"), filename: t("pohled-od-jeziska.pdf"), format: 'pdf', orientation: 'landscape',
      paper: () => cropMarks.input.checked ? 'a4' : size.select.value, documents: printPages},
    {label: t("Připravit přední PNG"), filename: t("pohled-od-jeziska-predni.png"), format: 'png', orientation: 'landscape',
      paper: () => size.select.value, documents: () => cards().slice(0, 1)},
    {label: t("Připravit zadní PNG"), filename: t("pohled-od-jeziska-zadni.png"), format: 'png', orientation: 'landscape',
      paper: () => size.select.value, documents: () => cards().slice(1)},
  ],
  pages: printPages, returnTo: message.input, templateIds: motifs.map(({id}) => id),
});
regenerate.addEventListener('click', () => {
  customized = false;
  regenerateDraft();
  editor.refresh();
});
template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
