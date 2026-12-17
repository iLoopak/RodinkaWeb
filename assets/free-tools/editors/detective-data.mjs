/** A small, local graph: first clue → six distinct real objects → assemble. */
export const LIMITS = Object.freeze({children: 4, name: 24, adult: 36, location: 36});

export const HIDING_SPOTS = Object.freeze(Object.fromEntries([
  ['sofa', 'Pohovka', 'Pod okraj sedáku nebo na kraj pohovky, kde bude papír vykukovat.',
    'Nejsem postel, ale na pohádku se na mě vejde celá rodina.'],
  ['toy', 'Plyšový medvídek', 'Vedle plyšového medvídka na zemi nebo jiné nízké ploše.',
    'Mám tlapky, kulaté uši a vždycky čas na obejmutí.'],
  ['chair', 'Židle', 'Na nízký sedák. Dílky přikryjte listem. Bez lezení a posouvání židle.',
    'Mám opěradlo, a přesto mě záda nikdy nebolí.'],
  ['pillow', 'Polštář', 'Pod růžek viditelného polštáře v dosahu, ne do povlaku.',
    'Večer na mě položíš hlavu. Ráno mi po ní zůstane důlek.'],
  ['shoe', 'Teniska', 'Vedle jedné čisté tenisky položené na zem, ne dovnitř.',
    'Mám jazyk, ale nemluvím. Když mě zavážeš, běžím s tebou.'],
  ['book', 'Kniha', 'Vedle otevřené knihy na stole v dosahu nebo na zemi.',
    'Mám spoustu listů, a přitom nerostu na stromě.'],
  ['towel', 'Ručník', 'K viditelnému složenému ručníku na suché nízké ploše.',
    'Po koupání tě osuším a pak schneme každý po svém.'],
  ['bag', 'Batoh', 'Vedle viditelného batohu na zemi, ne do kapsy.',
    'Mám dva popruhy. Na výlety se vozím lidem na zádech.'],
  ['armchair', 'Křeslo', 'Na okraj sedáku nebo vedle křesla, kde bude papír vykukovat.',
    'Mám dvě opěrky a na klidné čtení v sobě místo jen pro jednoho.'],
  ['box', 'Krabice na hračky', 'Před otevřenou krabici s hračkami v dosahu. Nic nepřesouvejte.',
    'Když se hračky vracejí domů, schovají se do mě.'],
].map(([id, label, setup, riddle]) => [id, Object.freeze({label, setup, riddle})])));

export const DEFAULT_ROUTE = Object.freeze(['sofa', 'chair', 'pillow', 'towel', 'shoe', 'book']);
export const TEAM_MARKS = Object.freeze(['star', 'moon', 'diamond', 'drop']);
export const MARK_NAMES = Object.freeze(['hvězda', 'měsíc', 'kosočtverec', 'kapka']);
export const CLUE_KINDS = Object.freeze(['evidence', 'shadow', 'maze', 'coloring', 'key', 'fold']);
export const PIECE_STOPS = Object.freeze([0, 2, 4, 5]);
/** A, B, C, D are labels outside the cut line, not answers on the pieces. */
export const TILE_ORDER = Object.freeze([2, 0, 3, 1]);
export const TILE_SIZE = 43.5;

const namesPattern = /^[A-Za-zÀ-ÖØ-öø-ÿĀ-ž0-9 .,'’\-]+$/u;

export function personText(value) {
  return String(value ?? '').normalize('NFC').trim().replace(/\s+/gu, ' ');
}

function matches(value, limit, required) {
  return (value ? value.length <= limit && namesPattern.test(value) : !required);
}

export function prepareDetectiveCase(input) {
  if (!Array.isArray(input.children) || input.children.length < 1 || input.children.length > LIMITS.children) {
    throw new RangeError('child_count');
  }
  const children = input.children.map(personText);
  if (!children.every((name) => matches(name, LIMITS.name, true))) throw new RangeError('child_name');
  const adult = personText(input.adult);
  const location = personText(input.location);
  if (!matches(adult, LIMITS.adult, false)) throw new RangeError('adult_name');
  if (!matches(location, LIMITS.location, false)) throw new RangeError('location');
  if (!Array.isArray(input.route) || input.route.length !== CLUE_KINDS.length ||
      input.route.some((id) => !Object.hasOwn(HIDING_SPOTS, id)) || new Set(input.route).size !== CLUE_KINDS.length) {
    throw new RangeError('route');
  }
  if (!['picture', 'reader'].includes(input.mode) || !['color', 'ink'].includes(input.print)) {
    throw new RangeError('mode');
  }

  const route = [...input.route];
  const options = Object.keys(HIDING_SPOTS).filter((id) => !route.includes(id));
  const signature = route.join('').split('').reduce((sum, ch, idx) => sum + ch.codePointAt(0) * (idx + 1), 0);
  const cards = route.map((target, index) => {
    const start = (signature + index * 3) % options.length;
    const choices = [options[start], options[(start + 1) % options.length]];
    const correct = (signature + index + 1) % 3;
    choices.splice(correct, 0, target);
    return {kind: CLUE_KINDS[index], target, choices, correct, lead: index % children.length};
  });
  const placements = route.map((spot, index) => {
    const pieceIndex = PIECE_STOPS.indexOf(index);
    return {spot, next: index < route.length - 1 ? index + 2 : null,
      piece: pieceIndex < 0 ? null : 'ABCD'[pieceIndex]};
  });
  return {
    children, adult, location, route, cards, placements, mode: input.mode, print: input.print,
    investigator: adult || 'Inspektorka Tlapka',
  };
}

export const SCRIPT = Object.freeze({
  intro: 'Přes chodbu přecupitala peřina! Koukal z ní roh obálky a šest pruhovaných bačkor. Zůstaly po ní inkoustové šlápoty. Pak cink! Z okna vypadly čtyři papírové dílky. Kdo se pod peřinou schoval? Vydejte se po stopách, najděte všechny čtyři dílky a přineste je sem.',
  ending: 'Tři myší pošťačky! Schovaly se, aby nezvedly rámus, a přišly doručit zásilku právě pro váš tým. Předejte dětem doručenku. Dobírka je jedno obří zívnutí.',
});
