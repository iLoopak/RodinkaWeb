export const firstYear = 1900;
export const lastYear = 2199;
const dayMs = 86_400_000;

const utcDate = (year, month, day) => new Date(Date.UTC(year, month, day));
const isoDay = (date) => date.getUTCDay() || 7;
const dateKey = (date) => date.toISOString().slice(0, 10);

export function suggestedCalendarYear(now = new Date()) {
  const {year, month} = Object.fromEntries(new Intl.DateTimeFormat('cs-CZ', {
    timeZone: 'Europe/Prague', year: 'numeric', month: 'numeric',
  }).formatToParts(now).map(({type, value}) => [type, value]));
  return Number(year) + (Number(month) >= 10 ? 1 : 0);
}

export function calendarLocale(locale) {
  const language = new Intl.Locale(locale);
  const firstDay = (language.getWeekInfo?.() || language.weekInfo)?.firstDay
    ?? (['US', 'CA', 'JP'].includes(language.maximize().region) ? 7 : 1);
  const monthFormat = new Intl.DateTimeFormat(locale, {month: 'long', timeZone: 'UTC'});
  const weekdayFormat = new Intl.DateTimeFormat(locale, {weekday: 'short', timeZone: 'UTC'});
  const titleCase = (label) => label.charAt(0).toLocaleUpperCase(locale) + label.slice(1);
  return {
    firstDay,
    months: Array.from({length: 12}, (_, month) => titleCase(monthFormat.format(utcDate(2024, month, 1)))),
    weekdays: Array.from({length: 7}, (_, offset) => titleCase(
      weekdayFormat.format(utcDate(2024, 0, firstDay + offset)).replace(/\.$/, ''),
    )),
  };
}

export function isoWeek(date) {
  const thursday = utcDate(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate() + 4 - isoDay(date));
  const year = thursday.getUTCFullYear();
  return {year, number: 1 + Math.floor((thursday - utcDate(year, 0, 1)) / (7 * dayMs))};
}

export function monthGrid(year, month, firstDay = 1) {
  const offset = (isoDay(utcDate(year, month, 1)) - firstDay + 7) % 7;
  return Array.from({length: 6}, (_, row) => {
    const dates = Array.from({length: 7}, (_, column) => utcDate(year, month, row * 7 + column - offset + 1));
    return {
      week: isoWeek(dates[(4 - firstDay + 7) % 7]).number,
      days: dates.map((date) => date.getUTCMonth() !== month ? null : {
        day: date.getUTCDate(), date: dateKey(date), weekend: isoDay(date) >= 6,
      }),
    };
  });
}

// Dates verified against the Czech National Bank's published calendars.
// Names use short Czech print labels, based on sections 1 and 2 of Act No. 245/2000.
const czFixed = {
  '01-01': 'Nový rok',
  '05-01': 'Svátek práce',
  '05-08': 'Den vítězství',
  '07-05': 'Cyril a Metoděj',
  '07-06': 'Upálení Jana Husa',
  '09-28': 'Den české státnosti',
  '10-28': 'Vznik Československa',
  '11-17': 'Den boje za svobodu',
  '12-24': 'Štědrý den',
  '12-25': '1. svátek vánoční',
  '12-26': '2. svátek vánoční',
};
const czMovable = {
  2026: ['04-03', '04-06'],
  2027: ['03-26', '03-29'],
};

export function holidayCountries(year) {
  return Object.hasOwn(czMovable, year) ? [['CZ', 'Česko']] : [];
}

export function calendarHolidays(country, year) {
  if (country !== 'CZ' || !Object.hasOwn(czMovable, year)) return new Map();
  const [friday, monday] = czMovable[year];
  return new Map(Object.entries({
    ...czFixed, [friday]: 'Velký pátek', [monday]: 'Velikonoční pondělí',
  }).map(([day, name]) => [`${year}-${day}`, name]));
}

export function calendarEvents(entries, year) {
  const result = new Map();
  for (const {date, label, yearly} of entries) {
    const key = yearly ? `${year}-${date.slice(5)}` : date;
    if (!key.startsWith(`${year}-`) || !label.trim()) continue;
    const actual = new Date(`${key}T00:00:00Z`);
    if (Number.isNaN(actual.getTime()) || dateKey(actual) !== key) continue;
    const labels = result.get(key) || [];
    labels.push(label.trim());
    result.set(key, labels);
  }
  return result;
}
