import {publishTelemetry, receiveEditorMessage} from './telemetry.mjs';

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

if (typeof document !== 'undefined') {
  const catalog = document.querySelector('[data-free-seasonal]');
  if (catalog) markSeasonal(catalog);

  const toolPage = document.querySelector('[data-free-tool]');
  const iframe = toolPage?.querySelector('iframe');
  const app = toolPage?.querySelector('[data-free-tool-app]');
  const locale = document.documentElement.lang;
  if (iframe) {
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
