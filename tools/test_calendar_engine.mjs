import assert from 'node:assert/strict';
import test from 'node:test';
import {
  calendarEventInYear, calendarEvents, calendarHolidays, calendarLocale, holidayCountries, isoWeek, monthGrid, suggestedCalendarYear,
} from '../assets/free-tools/editors/calendar-data.mjs';
import {calendarMotifs, calendarPhotoBox} from '../assets/free-tools/editors/calendar-layout.mjs';
import {paperSize} from '../assets/free-tools/document.mjs';

const dates = (year, month) => monthGrid(year, month).flatMap(({days}) => days.filter(Boolean));

test('calendar grids cover leap years, Sunday openings, six-row months and the year boundary', () => {
  assert.equal(dates(1900, 1).length, 28);
  assert.equal(dates(2000, 1).length, 29);
  assert.equal(dates(2100, 1).length, 28);
  assert.equal(dates(2024, 1).at(-1).date, '2024-02-29');
  assert.equal(monthGrid(2026, 1)[0].days[6].day, 1);
  assert.equal(monthGrid(2026, 1, 7)[0].days[0].day, 1);
  assert.equal(monthGrid(2027, 7)[5].days[1].day, 31);
  assert.equal(dates(2027, 0).filter(({weekend}) => weekend).length, 10);
  assert.deepEqual(isoWeek(new Date('2021-01-03T23:59:59Z')), {year: 2020, number: 53});
  assert.deepEqual(isoWeek(new Date('2018-12-31T00:00:00Z')), {year: 2019, number: 1});
  assert.equal(monthGrid(2021, 0)[0].week, 53);
});

test('locale and suggested year follow Czech calendar conventions and Prague time', () => {
  assert.equal(calendarLocale('cs-CZ').firstDay, 1);
  assert.equal(calendarLocale('cs-CZ').months[1], 'Únor');
  assert.equal(calendarLocale('cs-CZ').weekdays[0], 'Po');
  assert.equal(calendarLocale('en-US').weekdays[0], 'Sun');
  assert.equal(suggestedCalendarYear(new Date('2026-09-30T21:59:59Z')), 2026);
  assert.equal(suggestedCalendarYear(new Date('2026-09-30T22:00:00Z')), 2027);
  assert.equal(suggestedCalendarYear(new Date('2026-12-31T23:00:00Z')), 2027);
});

test('holidays are explicitly scoped by country and verified year', () => {
  assert.deepEqual(holidayCountries(2027).map(([country]) => country), ['CZ', 'SK', 'DE', 'PL', 'GB-EAW']);
  assert.deepEqual(holidayCountries(2028), []);
  const holidays = calendarHolidays('CZ', 2027);
  assert.equal(holidays.size, 13);
  assert.equal(holidays.get('2027-03-26'), 'Velký pátek');
  assert.equal(holidays.get('2027-03-29'), 'Velikonoční pondělí');
  assert.equal(calendarHolidays('CZ', 2026).get('2026-04-06'), 'Velikonoční pondělí');
  assert.equal(calendarHolidays('CZ', 2028).size, 0);
  assert.equal(calendarHolidays('SK', 2026).size, 0);
  assert.equal(calendarHolidays('SK', 2027).has('2027-09-15'), true);
  assert.equal(calendarHolidays('SK', 2027).has('2027-09-01'), false);
  assert.equal(calendarHolidays('DE', 2027).has('2027-10-03'), true);
  assert.equal(calendarHolidays('DE', 2027).has('2027-01-06'), false);
  assert.equal(calendarHolidays('PL', 2027).has('2027-12-24'), true);
  assert.equal(calendarHolidays('PL', 2027).has('2027-05-27'), true);
  assert.equal(calendarHolidays('GB-EAW', 2027).has('2027-12-27'), true);
  assert.equal(calendarHolidays('GB-EAW', 2027).has('2027-12-25'), false);
});

test('custom entries preserve order, repeat by date and skip leap days in ordinary years', () => {
  const entries = [
    {date: '2024-02-29', label: 'Výročí', kind: 'yearly'},
    {date: '2024-03-10', label: 'Rodinná oslava', kind: 'yearly'},
    {date: '2027-03-10', label: 'Rodinný výlet', kind: 'once'},
    {date: '2027-03-12', label: '', kind: 'once'},
  ];
  assert.deepEqual([...calendarEvents(entries, 2027)], [['2027-03-10', ['Rodinná oslava', 'Rodinný výlet']]]);
  assert.equal(calendarEvents(entries, 2028).get('2028-02-29')[0], 'Výročí');
});

test('birthdays use the full date of birth and compute the age for the calendar year', () => {
  const dad = {date: '1989-09-28', label: 'Táta', kind: 'birthday'};
  assert.deepEqual(calendarEventInYear(dad, 2027), {key: '2027-09-28', title: '38. narozeniny: Táta'});
  assert.equal(calendarEventInYear(dad, 2028).title, '39. narozeniny: Táta');
  assert.equal(calendarEventInYear(dad, 1989).title, 'Narození: Táta');
  assert.equal(calendarEventInYear(dad, 1988), null);
  const leap = {date: '2024-02-29', label: 'Ema', kind: 'birthday'};
  assert.equal(calendarEventInYear(leap, 2027), null);
  assert.equal(calendarEventInYear(leap, 2028).title, '4. narozeniny: Ema');
  assert.equal(calendarEventInYear({...dad, kind: 'once'}, 2027), null);
});

test('all photo boxes fit within A4 margins and the bounded print bitmap', () => {
  for (const motif of calendarMotifs) {
    for (const orientation of ['portrait', 'landscape']) {
      for (const binding of [false, true]) {
        for (const notes of [false, true]) {
          for (const cover of [false, true]) {
            const box = calendarPhotoBox({motif, orientation, binding, notes}, cover);
            const paper = paperSize('a4', orientation);
            assert.ok(box.x >= 12 && box.y >= (binding ? 23 : 12));
            assert.ok(box.x + box.width <= paper.width - 12);
            assert.ok(box.y + box.height <= paper.height - 12);
            assert.ok(Math.round(box.width * 300 / 25.4) * Math.round(box.height * 300 / 25.4) <= 6_000_000);
          }
        }
      }
    }
  }
});
