import assert from 'node:assert/strict';
import test from 'node:test';
import {invitationMotifs} from '../assets/free-tools/editors/invitation-art.mjs';
import {invitationPage} from '../assets/free-tools/editors/invitation-layout.mjs';
import {defaultSchoolYear, scheduleGeometry, schedulePage, subjectKey} from '../assets/free-tools/editors/schedule-layout.mjs';

function graphics() {
  const text = [];
  const g = {
    rect() {}, polygon() {}, circle() {}, line() {},
    measure: (value, size) => Array.from(value).length * size * 0.48,
    text: (value) => text.push(value),
  };
  return {g, text};
}

test('all nine invitation motifs render at their print size with Czech date, age and contact', async () => {
  assert.equal(new Set(invitationMotifs.map(({id}) => id)).size, 9);
  for (const motif of invitationMotifs) {
    const {g, text} = graphics();
    const page = invitationPage({
      size: 'a6', motif, name: 'Žofie', age: 4, date: new Date('2027-05-04'), time: '15:30',
      place: 'Zahrada u knihovny', message: 'Těšíme se na oslavu!', contact: 'rodina@example.invalid',
    });
    assert.deepEqual([page.width, page.height], [105, 148]);
    await page.draw(g, {});
    assert.ok(text.includes('4. května 2027 v 15:30'));
    assert.ok(text.includes('Slavíme 4 roky'));
    assert.ok(text.join(' ').includes('rodina@example.invalid'));
  }
});

test('Prague school year starts in September and subject keys preserve diacritics', () => {
  assert.equal(defaultSchoolYear(new Date('2026-08-31T21:59:59Z')), '2025/2026');
  assert.equal(defaultSchoolYear(new Date('2026-08-31T22:00:00Z')), '2026/2027');
  assert.equal(defaultSchoolYear(new Date('2027-01-01T00:00:00Z')), '2026/2027');
  assert.equal(subjectKey('  ČEŠTINA  '), 'čeština');
});

test('schedule with ten periods and extras has safe A4 and A5 print margins', () => {
  for (const size of ['a4', 'a5']) {
    const {height, y, header, row, activityHeight} = scheduleGeometry(size, 10, true, true);
    assert.ok(row >= 6.7);
    assert.ok(y + header + 10 * row + activityHeight + 15 <= height - 10);
  }
});

test('blank template preserves grid and omits entered school data from print', () => {
  const options = {
    size: 'a5', person: 'Žofie Žitná', classroom: '3.B', schoolYear: '2026/2027',
    periods: [{start: '08:00', end: '08:45', subjects: ['Geometrie', '', '', '', '']}],
    activity: ['Kroužek keramiky', '', '', '', ''],
    showNotes: true, notes: 'S sebou pastelky', colors: new Map([['geometrie', 'yellow']]),
  };
  for (const blank of [false, true]) {
    const {g, text} = graphics();
    const document = schedulePage({...options, blank});
    document.draw(g);
    const content = text.join(' ');
    assert.match(content, /Pondělí/);
    assert.match(content, /Poznámky/);
    for (const entry of ['Žofie Žitná', 'Geometrie', '08:00', 'Kroužek keramiky', 'S sebou pastelky']) {
      assert.equal(content.includes(entry), !blank);
    }
  }
});
