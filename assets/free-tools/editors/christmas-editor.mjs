import {downloadResult, documentPreview} from '../controls.mjs';
import {exportPdf, exportPng, wrapText} from '../document.mjs';
import {emitEditorEvent, observeEditorSize} from '../telemetry.mjs';

export function textField(label, {limit, value = '', lines, type = 'text'} = {}) {
  const wrapper = document.createElement('label');
  const input = document.createElement(lines ? 'textarea' : 'input');
  if (lines) input.rows = lines;
  else input.type = type;
  if (limit) input.maxLength = limit;
  input.value = value;
  wrapper.append(label, input);
  return {wrapper, input};
}

export function editorButton(label, primary = false) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = primary ? 'button button-primary' : 'button button-secondary';
  button.textContent = label;
  return button;
}

export function fitBlock(graphics, value, width, height, size, minimum) {
  for (let current = size; current >= minimum; current -= 0.25) {
    const lines = wrapText(graphics, value, current, width);
    const lineHeight = current * 1.65;
    if (lines.length * lineHeight <= height) return {lines, size: current, lineHeight};
  }
  throw new Error('text_overflow');
}

export function renderBlock(graphics, block, x, y, color) {
  block.lines.forEach((line, index) => {
    graphics.text(line, x, y + index * block.lineHeight, {size: block.size, color});
  });
}

const errorCopy = {
  text_overflow: 'Text je pro vybraný formát příliš dlouhý. Zkraťte ho nebo uberte prázdné řádky.',
  unsupported_text: 'Některý znak v textu tiskové písmo neumí. Zkuste odstranit emoji nebo zvláštní symbol.',
  export_failed: 'Soubor se nepodařilo vytvořit. Zkuste export znovu.',
};

export function mountChristmasEditor({fields, actions, pages, returnTo, templateIds}) {
  const editor = document.querySelector('#editor');
  const workspace = document.createElement('div');
  workspace.className = 'free-tool-workspace';
  const controls = document.createElement('div');
  controls.className = 'free-tool-controls';
  controls.append(...fields);
  const previewColumn = document.createElement('section');
  const previewTitle = document.createElement('h2');
  previewTitle.textContent = 'Náhled k tisku';
  const preview = document.createElement('div');
  preview.className = 'free-tool-preview';
  const previewError = document.createElement('p');
  previewError.setAttribute('role', 'status');
  previewColumn.append(previewTitle, preview, previewError);
  workspace.append(controls, previewColumn);

  const result = document.createElement('div');
  result.className = 'free-tool-result';
  const exportButtons = document.createElement('div');
  exportButtons.className = 'free-tool-actions';
  const exportStatus = document.createElement('p');
  exportStatus.setAttribute('role', 'status');
  let lastExport;
  let revision = 0;
  let previewTimer;
  const track = (event, details) => emitEditorEvent(event, details, templateIds);
  const download = downloadResult(result, {
    ready: 'Soubor je připravený ke stažení.',
    download: 'Stáhnout soubor',
    edit: 'Vrátit se k úpravám',
    returnTo,
  }, () => track('download', lastExport));

  const buttons = actions.map(({label, filename, format, paper, orientation, documents}, index) => {
    const button = editorButton(label, index === 0);
    button.addEventListener('click', async () => {
      const current = revision;
      const details = {format, paper_size: paper(), orientation};
      const snapshot = documents();
      download.clear();
      buttons.forEach((control) => { control.disabled = true; });
      exportStatus.textContent = 'Připravuji soubor…';
      track('export_start', details);
      try {
        const blob = format === 'pdf' ? await exportPdf(snapshot) : await exportPng(snapshot[0]);
        if (current !== revision) return;
        lastExport = details;
        download.show(blob, filename);
        track('export_success', details);
      } catch (error) {
        if (current !== revision) return;
        exportStatus.textContent = errorCopy[error.message] || errorCopy.export_failed;
        track('export_error', {...details, error_code: Object.hasOwn(errorCopy, error.message) ? error.message : 'export_failed'});
        return;
      } finally {
        buttons.forEach((control) => { control.disabled = false; });
        if (exportStatus.textContent === 'Připravuji soubor…') exportStatus.textContent = '';
      }
    });
    exportButtons.append(button);
    return button;
  });

  result.querySelector('button').className = 'button button-secondary';
  editor.append(workspace, exportButtons, exportStatus, result);
  observeEditorSize(editor);
  const display = documentPreview(preview);
  const refresh = () => {
    const current = ++revision;
    download.clear();
    exportStatus.textContent = '';
    clearTimeout(previewTimer);
    previewTimer = setTimeout(async () => {
      try {
        await display(pages());
        if (current === revision) previewError.textContent = '';
      } catch (error) {
        if (current === revision) previewError.textContent = errorCopy[error.message] || 'Náhled se nepodařilo vytvořit.';
      }
    }, 140);
  };
  controls.addEventListener('input', refresh);
  controls.addEventListener('input', () => track('start'), {once: true});
  refresh();
  return {refresh, track};
}
