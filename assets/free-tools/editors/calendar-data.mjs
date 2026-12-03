import {t, toolLanguage, toolLocale, toolTimeZone} from './tool-i18n.mjs';
export {calendarHolidays, holidayCountries} from './calendar-holidays.mjs';
export const firstYear = 1900;
export const lastYear = 2199;
const dayMs = 86_400_000;

const utcDate = (year, month, day) => new Date(Date.UTC(year, month, day));
const isoDay = (date) => date.getUTCDay() || 7;
const dateKey = (date) => date.toISOString().slice(0, 10);
const ordinalRules = new Intl.PluralRules('en', {type: 'ordinal'});
const ordinalSuffix = {one: 'st', two: 'nd', few: 'rd', other: 'th'};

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

export function calendarEventInYear({date, label, kind}, year) {
  const birthYear = Number(date.slice(0, 4));
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !label.trim() || (kind === 'birthday' && year < birthYear)) return null;
  const key = kind === 'once' ? date : `${year}-${date.slice(5)}`;
  if (!key.startsWith(`${year}-`)) return null;
  const actual = new Date(`${key}T00:00:00Z`);
  if (Number.isNaN(actual.getTime()) || dateKey(actual) !== key) return null;
  const name = label.trim();
  const age = year - birthYear;
  const ordinal = toolLanguage === 'en' ? age + ordinalSuffix[ordinalRules.select(age)] : age;
  const title = kind === 'birthday'
    ? (age ? t("{0}. narozeniny: {1}", ordinal, name) : t("Narození: {0}", name))
    : name;
  return {key, title};
}

export function calendarEvents(entries, year) {
  const result = new Map();
  for (const entry of entries) {
    const occurrence = calendarEventInYear(entry, year);
    if (!occurrence) continue;
    const {key, title} = occurrence;
    const labels = result.get(key) || [];
    labels.push(title);
    result.set(key, labels);
  }
  return result;
}
