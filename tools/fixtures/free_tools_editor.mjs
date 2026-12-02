import {downloadResult, documentPreview, photoPicker, templatePicker} from '../controls.mjs';
import {exportPdf, exportPng, paperSize, wrapText} from '../document.mjs';
import {cropPhoto} from '../photos.mjs';
import {emitEditorEvent, observeEditorSize} from '../telemetry.mjs';

const editor = document.querySelector('#editor');
const name = document.createElement('textarea');
name.setAttribute('aria-label', 'Text dopisu');
const preview = document.createElement('div');
preview.className = 'free-tool-preview';
const result = document.createElement('div');
result.className = 'free-tool-result';
const pdf = document.createElement('button');
pdf.textContent = 'Vytvořit PDF';
const png = document.createElement('button');
png.textContent = 'Vytvořit PNG';
const cancel = document.createElement('button');
cancel.textContent = 'Zrušit PDF';
const template = templatePicker('Motiv', [{version: 1, id: 'stars', name: 'Hvězdy'}], 'stars');
const photos = photoPicker('Fotografie', {onFiles(files) {
  file = files[0];
  refresh();
}});
const display = documentPreview(preview);
let file;
let format;
let controller;
const download = downloadResult(result, {
  ready: 'Soubor je připravený', download: 'Stáhnout', edit: 'Upravit', returnTo: name,
}, () => emitEditorEvent('download', {format}));
editor.append(name, template.wrapper, photos.wrapper, preview, pdf, png, cancel, result);
observeEditorSize(editor);

function pages() {
  const text = name.value;
  const photo = file;
  return [
    {
      ...paperSize('a4'), label: 'Náhled dopisu',
      async draw(graphics, {dpi}) {
        graphics.rect(8, 8, 194, 281, '#fff3dc');
        graphics.line(16, 20, 194, 20, '#723629');
        for (const [index, line] of wrapText(graphics, text, 5, 170).entries()) {
          graphics.text(line, 16, 38 + 8 * index, {size: 5, color: '#283124'});
        }
        if (photo) {
          const {canvas} = await cropPhoto(photo, dpi, dpi, {zoom: 1.25, x: 0.8, y: 1});
          try {
            await graphics.image(canvas, 16, 200, 25.4, 25.4);
          } finally {
            canvas.width = canvas.height = 1;
          }
        }
      },
    },
    {...paperSize('a6', 'landscape'), label: 'Náhled pohledu', draw() {}},
  ];
}

function refresh() {
  void display(pages().slice(0, 1));
}
name.addEventListener('input', () => {
  emitEditorEvent('start', {personal_text: name.value, template_id: name.value}, ['stars']);
  refresh();
}, {once: true});
name.addEventListener('input', refresh);
cancel.addEventListener('click', () => controller?.abort());

async function save(kind) {
  download.clear();
  delete editor.dataset.error;
  delete editor.dataset.progress;
  format = kind;
  controller = new AbortController();
  emitEditorEvent('export_start', {format, paper_size: 'a4'});
  try {
    const blob = kind === 'pdf'
      ? await exportPdf(pages(), {
        signal: controller.signal,
        onProgress: (completed) => {
          editor.dataset.progress = completed;
          if (pdf.dataset.abort === 'true') controller.abort();
        },
      })
      : await exportPng(pages()[0], 144);
    download.show(blob, `rodinka.${format}`);
    emitEditorEvent('export_success', {format});
  } catch (error) {
    editor.dataset.error = error.name === 'AbortError' ? 'cancelled' : error.message;
    emitEditorEvent('export_error', {error_code: error.message, personal_text: name.value});
  }
}
pdf.addEventListener('click', () => save('pdf'));
png.addEventListener('click', () => save('png'));
