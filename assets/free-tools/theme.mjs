const themeMessage = 'rodinka-free-tool-theme-v1';
const validTheme = (theme) => theme === 'dark' || theme === 'light';

export function syncEditorTheme(iframe) {
  const root = document.documentElement;
  const send = () => {
    const theme = root.dataset.theme;
    if (validTheme(theme)) {
      // The sandbox has an opaque origin, so this message contains only the theme.
      iframe.contentWindow?.postMessage({type: themeMessage, theme}, '*');
    }
  };
  iframe.addEventListener('load', send);
  const observer = new MutationObserver(send);
  observer.observe(root, {attributes: true, attributeFilter: ['data-theme']});
  send();
}

if (typeof document !== 'undefined' && document.body?.classList.contains('free-tool-frame')) {
  window.addEventListener('message', ({source, origin, data}) => {
    if (source !== window.parent || origin !== location.origin ||
        data?.type !== themeMessage || !validTheme(data.theme)) return;
    document.documentElement.dataset.theme = data.theme;
  });
}
