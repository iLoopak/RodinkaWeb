import {renderCanvas} from './document.mjs';

export const TEMPLATE_VERSION = 1;

export function selectField(label, options, value) {
  const wrapper = document.createElement('label');
  const select = document.createElement('select');
  for (const [id, name] of options) select.add(new Option(name, id));
  select.value = value;
  wrapper.append(label, select);
  return {wrapper, select};
}

export function templatePicker(label, templates, value) {
  if (templates.some((template) => template.version !== TEMPLATE_VERSION)) throw new Error('template_version');
  return selectField(label, templates.map(({id, name}) => [id, name]), value);
}

export function photoPicker(label, {multiple = false, onFiles} = {}) {
  const wrapper = document.createElement('label');
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = 'image/*';
  input.multiple = multiple;
  input.addEventListener('change', () => {
    const files = Array.from(input.files);
    input.value = '';
    onFiles(files);
  });
  wrapper.append(label, input);
  return {wrapper, input};
}

export function documentPreview(container) {
  let generation = 0;
  return async (pages) => {
    const current = ++generation;
    for (const oldCanvas of container.querySelectorAll('canvas')) oldCanvas.width = oldCanvas.height = 1;
    container.replaceChildren();
    for (const page of pages) {
      const canvas = await renderCanvas(page);
      if (current !== generation) {
        canvas.width = canvas.height = 1;
        return;
      }
      canvas.setAttribute('role', 'img');
      canvas.setAttribute('aria-label', page.label);
      container.append(canvas);
    }
  };
}

export function downloadResult(container, copy, onDownload) {
  const status = document.createElement('p');
  status.setAttribute('role', 'status');
  const link = document.createElement('a');
  link.hidden = true;
  link.className = 'button button-primary';
  link.textContent = copy.download;
  link.addEventListener('click', onDownload);
  const edit = document.createElement('button');
  edit.type = 'button';
  edit.hidden = true;
  edit.textContent = copy.edit;
  edit.addEventListener('click', () => copy.returnTo.focus());
  container.append(status, link, edit);
  let url;

  function clear() {
    if (url) URL.revokeObjectURL(url);
    url = undefined;
    link.removeAttribute('href');
    link.hidden = edit.hidden = true;
    status.textContent = '';
  }

  window.addEventListener('pagehide', (event) => {
    if (!event.persisted) clear();
  });
  return {
    clear,
    show(blob, filename) {
      clear();
      url = URL.createObjectURL(blob);
      link.href = url;
      link.download = filename;
      link.hidden = edit.hidden = false;
      status.textContent = copy.ready;
    },
  };
}
