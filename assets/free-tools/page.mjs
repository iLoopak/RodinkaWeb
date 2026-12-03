import {publishTelemetry, receiveEditorMessage} from './telemetry.mjs';
import {syncEditorTheme} from './theme.mjs';

export function markSeasonal(catalog, month = new Date().getMonth() + 1) {
  for (const card of catalog.querySelectorAll('[data-season]')) {
    if (!card.dataset.season.split(',').includes(String(month))) continue;
    const category = card.querySelector('.free-tool-category');
    const label = document.createElement('span');
    label.className = 'free-tool-seasonal';
    label.textContent = catalog.dataset.freeSeasonal;
    category.after(label);
  }
}

function bindShare(panel, canonical, title) {
  const native = panel.querySelector('[data-share-native]');
  const copy = panel.querySelector('[data-share-copy]');
  const status = panel.querySelector('[data-share-status]');
  const input = panel.querySelector('[data-share-url]');
  const data = {url: canonical, title};
  input.value = canonical;
  panel.hidden = false;
  native.hidden = typeof navigator.share !== 'function' || (navigator.canShare && !navigator.canShare(data));

  function showManualLink() {
    status.textContent = status.dataset.manual;
    input.hidden = false;
    input.focus();
    input.select();
  }

  async function copyLink() {
    try {
      await navigator.clipboard.writeText(canonical);
      status.textContent = status.dataset.copied;
    } catch {
      showManualLink();
    }
  }

  copy.addEventListener('click', copyLink);
  native.addEventListener('click', async () => {
    try {
      await navigator.share(data);
    } catch (error) {
      if (error.name !== 'AbortError') showManualLink();
    }
  });
}

if (typeof document !== 'undefined') {
  const catalog = document.querySelector('[data-free-seasonal]');
  if (catalog) markSeasonal(catalog);

  const toolPage = document.querySelector('[data-free-tool]');
  const iframe = toolPage?.querySelector('iframe');
  const app = toolPage?.querySelector('[data-free-tool-app]');
  const locale = document.documentElement.lang;
  const canonical = document.querySelector('link[rel="canonical"]')?.href;
  const share = document.querySelector('[data-free-share]');
  if (share && canonical) bindShare(share, canonical, document.querySelector('h1').textContent);
  if (iframe) {
    syncEditorTheme(iframe);
    const track = (event, details) => publishTelemetry(
      window, toolPage.dataset.freeTool, locale, event, details, toolPage.dataset.freeTemplates.split(' '),
    );
    track('view');
    window.addEventListener('message', (message) => {
      const received = receiveEditorMessage(message, iframe);
      if (!received) return;
      if (received.event === 'resize') {
        iframe.height = received.height;
        return;
      }
      if (received.event === 'export_success') app.hidden = false;
      track(received.event, received.details);
    });
    toolPage.addEventListener('click', (event) => {
      const link = event.target.closest('a');
      if (link?.matches('[data-free-related]')) {
        track('related_click', {related_tool_id: link.dataset.freeRelated});
      } else if (link && app.contains(link)) {
        if (link.dataset.storePlatform) track('store_click', {platform: link.dataset.storePlatform});
        if (link.matches('.web-app-link')) track('web_app_click');
      }
    });
  }
}
