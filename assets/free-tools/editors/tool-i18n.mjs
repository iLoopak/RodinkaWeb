const locales = {
  cs: ['cs-CZ', 'Europe/Prague'],
  sk: ['sk-SK', 'Europe/Bratislava'],
  en: ['en-GB', 'Europe/London'],
  de: ['de-DE', 'Europe/Berlin'],
  pl: ['pl-PL', 'Europe/Warsaw'],
};

const language = globalThis.document?.documentElement.lang;
export const toolLanguage = Object.hasOwn(locales, language) ? language : 'cs';
export const [toolLocale, toolTimeZone] = locales[toolLanguage];
// Each sandbox fetches only its own dictionary as a same-origin script module.
const copy = toolLanguage === 'cs' ? {} : (await import(`./tool-copy-${toolLanguage}.mjs`)).default;

export function t(source, ...values) {
  const text = Object.hasOwn(copy, source) ? copy[source] : source;
  return text.replace(/\{(\d+)\}/g, (_, index) => values[index] ?? '');
}

export function ageUnit(age) {
  if (toolLanguage === 'pl') {
    if (age === 1) return t('rok');
    const last = age % 10;
    return last >= 2 && last <= 4 && ![12, 13, 14].includes(age % 100) ? t('roky') : t('let');
  }
  return age === 1 ? t('rok') : age < 5 ? t('roky') : t('let');
}
