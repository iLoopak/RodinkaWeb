export const channel = 'rodinka-free-tool-v1';

const editorEvents = new Set([
  'start', 'template_select', 'export_start', 'export_success', 'export_error', 'download',
]);
const pageEvents = new Set(['view', 'store_click', 'web_app_click', 'related_click']);
const tools = new Set(['letter', 'postcard', 'calendar', 'vouchers', 'greeting', 'invitation', 'schedule', 'painting']);
const locales = new Set(['cs', 'sk', 'en', 'de', 'pl']);
const formats = new Set(['pdf', 'png']);
const sizes = new Set(['a4', 'a5', 'a6', 'square', 'custom']);
const orientations = new Set(['portrait', 'landscape']);
const errors = new Set(['image_decode', 'unsupported_text', 'text_overflow', 'invalid_year', 'calendar_year', 'too_large', 'export_failed']);

export function publishTelemetry(target, tool, locale, event, details = {}, templates = []) {
  if (target.rodinkaConsent?.analytics !== 'granted' || !tools.has(tool) || !locales.has(locale)) return;
  if (!editorEvents.has(event) && !pageEvents.has(event)) return;
  const payload = {event: `free_tool_${event}`, tool_id: tool, locale, ...editorDetails(event, details, templates)};
  if (event === 'store_click' && ['ios', 'android'].includes(details.platform)) payload.platform = details.platform;
  if (event === 'related_click' && tools.has(details.related_tool_id)) payload.related_tool_id = details.related_tool_id;
  target.dataLayer?.push(payload);
}

function editorDetails(event, details, templates) {
  const safe = {};
  if (details.template_id && templates.includes(details.template_id)) safe.template_id = details.template_id;
  if (formats.has(details.format)) safe.format = details.format;
  if (sizes.has(details.paper_size)) safe.paper_size = details.paper_size;
  if (orientations.has(details.orientation)) safe.orientation = details.orientation;
  if (event === 'export_error' && errors.has(details.error_code)) safe.error_code = details.error_code;
  return safe;
}

export function receiveEditorMessage(message, iframe) {
  const data = message.data;
  if (message.source !== iframe.contentWindow || message.origin !== 'null' || data?.channel !== channel) return null;
  if (data.event === 'resize' && Number.isInteger(data.height) && data.height > 0 && data.height <= 20000) {
    return {event: 'resize', height: data.height};
  }
  if (editorEvents.has(data.event)) return {event: data.event, details: data.details ?? {}};
  return null;
}

export function emitEditorEvent(event, details = {}, templates = []) {
  if (editorEvents.has(event)) {
    window.parent.postMessage({channel, event, details: editorDetails(event, details, templates)}, '*');
  }
}

export function observeEditorSize(element) {
  const observer = new ResizeObserver(() => {
    const height = Math.ceil(element.getBoundingClientRect().height);
    window.parent.postMessage({channel, event: 'resize', height}, '*');
  });
  observer.observe(element);
  return () => observer.disconnect();
}
