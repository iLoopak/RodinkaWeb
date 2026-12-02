import {t} from './tool-i18n.mjs';
import {downloadResult, documentPreview, photoPicker, selectField} from '../controls.mjs';
import {exportPdf, exportPng, wrapText} from '../document.mjs';
import {cropPhoto} from '../photos.mjs';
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

export function checkboxField(label, checked = false) {
  const wrapper = document.createElement('label');
  const input = document.createElement('input');
  input.type = 'checkbox';
  input.checked = checked;
  wrapper.append(input, label);
  return {wrapper, input};
}

export function pictureField(refresh, label = t("Vlastní fotka nebo obrázek (volitelné)")) {
  const placement = selectField(t("Umístění vlastního obrázku"), [
    ['contain', t("Zobrazit celý obrázek")],
    ['cover', t("Vyplnit plochu")],
  ], 'contain');
  const remove = editorButton(t("Odebrat vlastní obrázek"));
  const group = document.createElement('div');
  const selected = document.createElement('p');
  selected.setAttribute('role', 'status');
  group.className = 'free-tool-picture-options';
  group.hidden = true;
  group.append(selected, placement.wrapper, remove);
  let file;
  let preview;
  const upload = photoPicker(label, {onFiles(files) {
    if (!files.length) return;
    file = files[0];
    selected.textContent = file.name;
    preview = undefined;
    group.hidden = false;
    refresh();
  }});
  remove.addEventListener('click', () => {
    file = undefined;
    selected.textContent = '';
    preview = undefined;
    group.hidden = true;
    refresh();
    upload.input.focus();
  });
  return {
    fields: [upload.wrapper, group],
    current() {
      if (!file) return undefined;
      const image = file;
      const fit = placement.select.value;
      return async (graphics, {dpi}, x, y, width, height, background) => {
        const pixelWidth = Math.round(width * dpi / 25.4);
        const pixelHeight = Math.round(height * dpi / 25.4);
        const prepare = () => cropPhoto(image, pixelWidth, pixelHeight, {fit, background});
        if (dpi === 96) {
          const key = `${fit}/${pixelWidth}/${pixelHeight}/${background}`;
          if (preview?.image !== image || preview.key !== key) preview = {image, key, prepared: prepare()};
          const {canvas} = await preview.prepared;
          await graphics.image(canvas, x, y, width, height);
          return;
        }
        const {canvas} = await prepare();
        try {
          await graphics.image(canvas, x, y, width, height);
        } finally {
          canvas.width = canvas.height = 1;
        }
      };
    },
  };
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
  calendar_year: t("Zadejte rok od 1900 do 2199."),
  invalid_year: t("Zadejte rok PF jako čtyřmístné číslo."),
  image_decode: t("Tento obrázek se nepodařilo otevřít. Zkuste třeba soubor JPG, PNG nebo WebP."),
  too_large: t("Obrázek je příliš velký. Vyberte menší soubor (nejvýše 32 MB a 50 megapixelů)."),
  text_overflow: t("Text je pro vybraný formát příliš dlouhý. Zkraťte ho nebo uberte prázdné řádky."),
  unsupported_text: t("Některý znak v textu tiskové písmo neumí. Zkuste odstranit emoji nebo zvláštní symbol."),
  export_failed: t("Soubor se nepodařilo vytvořit. Zkuste export znovu."),
};

export function mountPrintEditor({fields, actions, pages, returnTo, templateIds, previewControls = [], cancellable = false}) {
  const editor = document.querySelector('#editor');
  const workspace = document.createElement('div');
  workspace.className = 'free-tool-workspace';
  const controls = document.createElement('div');
  controls.className = 'free-tool-controls';
  controls.append(...fields);
  const previewColumn = document.createElement('section');
  const previewTitle = document.createElement('h2');
  previewTitle.textContent = t("Náhled k tisku");
  const preview = document.createElement('div');
  preview.className = 'free-tool-preview';
  const previewError = document.createElement('p');
  previewError.setAttribute('role', 'status');
  previewColumn.append(previewTitle, ...previewControls, preview, previewError);
  workspace.append(controls, previewColumn);

  const result = document.createElement('div');
  result.className = 'free-tool-result';
  const exportButtons = document.createElement('div');
  exportButtons.className = 'free-tool-actions';
  const exportStatus = document.createElement('p');
  exportStatus.setAttribute('role', 'status');
  const cancel = editorButton(t("Zrušit export"));
  cancel.hidden = true;
  const progress = document.createElement('progress');
  progress.setAttribute('aria-label', t("Průběh exportu"));
  progress.hidden = true;
  let controller;
  cancel.addEventListener('click', () => controller?.abort());
  let lastExport;
  let revision = 0;
  let previewRevision = 0;
  let previewTimer;
  let started = false;
  const track = (event, details) => emitEditorEvent(event, details, templateIds);
  const start = () => {
    if (started) return;
    started = true;
    track('start');
  };
  const download = downloadResult(result, {
    ready: t("Soubor je připravený ke stažení."),
    download: t("Stáhnout soubor"),
    edit: t("Vrátit se k úpravám"),
    returnTo,
  }, () => track('download', lastExport));

  const buttons = actions.map(({label, filename, format, paper, orientation, documents}, index) => {
    const button = editorButton(label, index === 0);
    button.addEventListener('click', async () => {
      const current = revision;
      const details = {format, paper_size: paper(), orientation: typeof orientation === 'function' ? orientation() : orientation};
      download.clear();
      buttons.forEach((control) => { control.disabled = true; });
      exportStatus.textContent = t("Připravuji soubor…");
      track('export_start', details);
      try {
        const snapshot = documents();
        controller = cancellable ? new AbortController() : undefined;
        if (controller) {
          cancel.hidden = progress.hidden = false;
          progress.value = 0;
          progress.max = snapshot.length;
        }
        const blob = format === 'pdf' ? await exportPdf(snapshot, {
          signal: controller?.signal,
          onProgress(completed, total) {
            if (!controller || controller.signal.aborted) return;
            progress.value = completed;
            exportStatus.textContent = t("Připraveno {0} z {1} stran.", completed, total);
          },
        }) : await exportPng(snapshot[0]);
        if (current !== revision) return;
        exportStatus.textContent = '';
        lastExport = details;
        download.show(blob, filename);
        track('export_success', details);
      } catch (error) {
        if (current !== revision) return;
        if (error.name === 'AbortError') {
          exportStatus.textContent = t("Export byl zrušen.");
          return;
        }
        const message = errorCopy[error.message] || errorCopy.export_failed;
        exportStatus.textContent = error.pageLabel ? `${error.pageLabel}: ${message}` : message;
        track('export_error', {...details, error_code: Object.hasOwn(errorCopy, error.message) ? error.message : 'export_failed'});
        return;
      } finally {
        controller = undefined;
        cancel.hidden = progress.hidden = true;
        buttons.forEach((control) => { control.disabled = false; });
        if (exportStatus.textContent === t("Připravuji soubor…")) exportStatus.textContent = '';
      }
    });
    exportButtons.append(button);
    return button;
  });

  if (cancellable) exportButtons.append(cancel);
  result.querySelector('button').className = 'button button-secondary';
  editor.append(workspace, exportButtons, progress, exportStatus, result);
  observeEditorSize(editor);
  const display = documentPreview(preview);
  const refresh = ({invalidate = true} = {}) => {
    const current = ++previewRevision;
    if (invalidate) {
      revision += 1;
      controller?.abort();
      download.clear();
      exportStatus.textContent = '';
    }
    clearTimeout(previewTimer);
    previewTimer = setTimeout(async () => {
      try {
        await display(pages());
        if (current === previewRevision) previewError.textContent = '';
      } catch (error) {
        if (current === previewRevision) previewError.textContent = errorCopy[error.message] || t("Náhled se nepodařilo vytvořit.");
      }
    }, 140);
  };
  controls.addEventListener('input', refresh);
  controls.addEventListener('input', start, {once: true});
  refresh();
  return {refresh, start, track};
}
