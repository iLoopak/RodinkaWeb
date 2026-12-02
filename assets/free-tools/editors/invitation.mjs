import {selectField, templatePicker} from '../controls.mjs';
import {invitationMotifs} from './invitation-art.mjs';
import {invitationPage} from './invitation-layout.mjs';
import {mountPrintEditor, pictureField, textField} from './print-editor.mjs';

const template = templatePicker('Motiv pozvánky', invitationMotifs, 'balloons');
const size = selectField('Formát pozvánky', [['a6', 'A6 (105 × 148 mm)'], ['a5', 'A5 (148 × 210 mm)']], 'a6');
const name = textField('Jméno oslavence', {limit: 45});
const age = textField('Věk (volitelné)', {type: 'number'});
age.input.min = 1;
age.input.max = 120;
const date = textField('Datum oslavy', {type: 'date'});
const time = textField('Čas oslavy', {type: 'time'});
const place = textField('Místo oslavy', {limit: 90});
const message = textField('Vlastní text pozvánky', {limit: 200, lines: 4, value: 'Těšíme se, že oslavíme narozeniny společně!'});
const contact = textField('Kontakt pro potvrzení účasti (volitelné)', {limit: 60});
const picture = pictureField(() => editor.refresh());

const pages = () => {
  const years = Number(age.input.value);
  return [invitationPage({
    size: size.select.value, motif: invitationMotifs.find(({id}) => id === template.select.value),
    name: name.input.value.trim(), age: Number.isInteger(years) && years > 0 && years <= 120 ? years : 0,
    date: date.input.valueAsDate, time: time.input.value, place: place.input.value.trim(),
    message: message.input.value.trim(), contact: contact.input.value.trim(), picture: picture.current(),
  })];
};
const paper = () => size.select.value;
const editor = mountPrintEditor({
  fields: [template.wrapper, size.wrapper, name.wrapper, age.wrapper, date.wrapper, time.wrapper,
    place.wrapper, message.wrapper, contact.wrapper, ...picture.fields],
  actions: [
    {label: 'Připravit pozvánku v PDF', filename: 'narozeninova-pozvanka.pdf', format: 'pdf', paper, orientation: 'portrait', documents: pages},
    {label: 'Připravit pozvánku jako PNG', filename: 'narozeninova-pozvanka.png', format: 'png', paper, orientation: 'portrait', documents: pages},
  ],
  pages, returnTo: name.input, templateIds: invitationMotifs.map(({id}) => id),
});
template.select.addEventListener('change', () => editor.track('template_select', {template_id: template.select.value}));
