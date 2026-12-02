import {toolLocale, toolTimeZone} from './tool-i18n.mjs';
export {calendarHolidays, holidayCountries} from './calendar-holidays.mjs';
export const firstYear = 1900;
export const lastYear = 2199;
const dayMs = 86_400_000;

const utcDate = (year, month, day) => new Date(Date.UTC(year, month, day));
const isoDay = (date) => date.getUTCDay() || 7;
const dateKey = (date) => date.toISOString().slice(0, 10);

export function suggestedCalendarYear(now = new Date()) {
  const {year, month} = Object.fromEntries(new Intl.DateTimeFormat(toolLocale, {
    timeZone: toolTimeZone, year: 'numeric', month: 'numeric',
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
