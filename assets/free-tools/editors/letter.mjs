import {selectField, templatePicker} from '../controls.mjs';
import {motifs} from './christmas-art.mjs';
import {christmasPictureField, editorButton, mountChristmasEditor, textField} from './christmas-editor.mjs';
import {draftLetter, letterDrafts, letterPage} from './letter-layout.mjs';

const template = templatePicker('Vánoční motiv', motifs, 'magic');
const picture = christmasPictureField(() => editor.refresh());
const variant = selectField('Textová předloha', letterDrafts, 'winter');
const name = textField('Jméno dítěte', {limit: 60});
const greeting = textField('Oslovení před jménem', {limit: 45});
greeting.input.placeholder = 'Například Milá';
const age = textField('Věk (volitelné)', {type: 'number'});
age.input.min = '1';
age.input.max = '120';
const praise = textField('Pochvala (volitelné)', {limit: 220, lines: 2});
praise.input.placeholder = 'Mám radost, jak pomáháš mladšímu bráškovi.';
const memory = textField('Přání nebo zážitek (volitelné)', {limit: 220, lines: 2});
memory.input.placeholder = 'Pořád si pamatuju váš výlet do zasněženého lesa.';
const body = textField('Výsledný text dopisu', {limit: 1400, lines: 8});
const signature = textField('Podpis', {limit: 66, value: 'Tvůj Ježíšek'});
const regenerate = editorButton('Sestavit text z údajů');
const personal = document.createElement('details');
const summary = document.createElement('summary');
summary.textContent = 'Přidat věk, pochvalu nebo zážitek';
personal.className = 'free-tool-personal';
personal.append(summary, age.wrapper, praise.wrapper, memory.wrapper);
let customized = false;

function regenerateDraft() {
  const years = Number(age.input.value);
  body.input.value = draftLetter({
    name: name.input.value, greeting: greeting.input.value,
    age: Number.isInteger(years) && years >= 1 && years <= 120 ? years : '',
    praise: praise.input.value, memory: memory.input.value, variant: variant.select.value,
  });
}

regenerateDraft();
body.input.addEventListener('input', () => { customized = true; });
for (const input of [name.input, greeting.input, age.input, praise.input, memory.input, variant.select]) {
  input.addEventListener('input', () => { if (!customized) regenerateDraft(); });
}
const pages = () => [letterPage({
  body: body.input.value,
  signature: signature.input.value,
  motif: motifs.find(({id}) => id === template.select.value),
  picture: picture.current(),
})];
const editor = mountChristmasEditor({
  fields: [template.wrapper, ...picture.fields, variant.wrapper, name.wrapper, greeting.wrapper, personal,
    body.wrapper, regenerate, signature.wrapper],
  actions: [{label: 'Připravit PDF A4', filename: 'dopis-od-jeziska.pdf', format: 'pdf', orientation: 'portrait',
    paper: () => 'a4', documents: pages}],
  pages, returnTo: body.input, templateIds: motifs.map(({id}) => id),
});
regenerate.addEventListener('click', () => {
  customized = false;
  regenerateDraft();
  editor.refresh();
});
template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
