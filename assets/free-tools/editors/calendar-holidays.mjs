import {t} from './tool-i18n.mjs';

// Only add years backed by the sources in the family-tools roadmap.
const czFixed = {
  '01-01': t("Nový rok"), '05-01': t("Svátek práce"), '05-08': t("Den vítězství"),
  '07-05': t("Cyril a Metoděj"), '07-06': t("Upálení Jana Husa"), '09-28': t("Den české státnosti"),
  '10-28': t("Vznik Československa"), '11-17': t("Den boje za svobodu"),
  '12-24': t("Štědrý den"), '12-25': t("1. svátek vánoční"), '12-26': t("2. svátek vánoční"),
};
const goodFriday = t("Velký pátek");
const easterMonday = t("Velikonoční pondělí");
const epiphany = t("Tři králové");
const allSaints = t("Všech svatých");
const dates = {
  CZ: {
    2026: {...czFixed, '04-03': goodFriday, '04-06': easterMonday},
    2027: {...czFixed, '03-26': goodFriday, '03-29': easterMonday},
  },
  SK: {
    2027: {
      '01-01': t("Den vzniku Slovenské republiky"), '01-06': epiphany,
      '03-26': goodFriday, '03-29': easterMonday,
      '05-01': czFixed['05-01'], '05-08': czFixed['05-08'], '07-05': czFixed['07-05'],
      '08-29': t("Výročí Slovenského národního povstání"), '09-15': t("Sedmibolestná Panna Maria"),
      '11-01': allSaints, '12-24': czFixed['12-24'], '12-25': czFixed['12-25'], '12-26': czFixed['12-26'],
    },
  },
  DE: {
    2027: {
      '01-01': czFixed['01-01'], '03-26': goodFriday, '03-29': easterMonday, '05-01': czFixed['05-01'],
      '05-06': t("Nanebevstoupení Páně"), '05-17': t("Svatodušní pondělí"), '10-03': t("Den německé jednoty"),
      '12-25': czFixed['12-25'], '12-26': czFixed['12-26'],
    },
  },
  PL: {
    2027: {
      '01-01': czFixed['01-01'], '01-06': epiphany, '03-28': t("Velikonoční neděle"), '03-29': easterMonday,
      '05-01': czFixed['05-01'], '05-03': t("Svátek ústavy 3. května"), '05-16': t("Letnice"),
      '05-27': t("Boží tělo"), '08-15': t("Nanebevzetí Panny Marie"), '11-01': allSaints,
      '11-11': t("Den nezávislosti Polska"), '12-24': czFixed['12-24'], '12-25': czFixed['12-25'], '12-26': czFixed['12-26'],
    },
  },
  'GB-EAW': {
    2027: {
      '01-01': czFixed['01-01'], '03-26': goodFriday, '03-29': easterMonday,
      '05-03': t("Květnové volno"), '05-31': t("Jarní volno"), '08-30': t("Letní volno"),
      '12-27': t("Náhradní volno za 25. prosinec"), '12-28': t("Náhradní volno za 26. prosinec"),
    },
  },
};

const countries = {
  CZ: t("Česko"), SK: t("Slovensko"), DE: t("Německo (celostátní)"),
  PL: t("Polsko"), 'GB-EAW': t("Spojené království (Anglie a Wales)"),
};

export function holidayCountries(year) {
  return Object.entries(countries).filter(([country]) => Object.hasOwn(dates[country], year));
}

export function calendarHolidays(country, year) {
  const holidays = Object.hasOwn(dates, country) ? dates[country][year] : undefined;
  return new Map(Object.entries(holidays || {}).map(([day, name]) => [`${year}-${day}`, name]));
}
