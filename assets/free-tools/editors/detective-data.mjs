/** A small, local graph: handout → three distinct real objects → assemble. */
export const LIMITS = Object.freeze({children: 4, name: 24, adult: 36, location: 36});

export const HIDING_SPOTS = Object.freeze(Object.fromEntries([
  ['sofa', 'Pohovka', 'Pod okraj sedáku nebo na kraj pohovky, kde bude papír vykukovat.',
    'Nejsem postel, ale na pohádku se na mě vejde celá rodina.'],
  ['toy', 'Plyšový medvídek', 'Vedle plyšového medvídka na zemi nebo jiné nízké ploše.',
    'Mám tlapky, kulaté uši a vždycky čas na obejmutí.'],
  ['chair', 'Židle', 'Na volný sedák. Děti nemají na židli lézt ani ji posouvat.',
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
  ['hat', 'Čepice', 'Vedle čepice na nízké ploše, ne na věšák vysoko.',
    'Na hlavu si sedám, když se uším nelíbí zima.'],
  ['box', 'Krabice na hračky', 'Před otevřenou krabici s hračkami v dosahu. Nic nepřesouvejte.',
    'Když se hračky vracejí domů, schovají se do mě.'],
].map(([id, label, setup, riddle]) => [id, Object.freeze({label, setup, riddle})])));

export const DEFAULT_ROUTE = Object.freeze(['sofa', 'toy', 'pillow']);
export const TEAM_MARKS = Object.freeze(['star', 'moon', 'diamond', 'drop']);
export const MARK_NAMES = Object.freeze(['hvězda', 'měsíc', 'kosočtverec', 'kapka']);
export const CARD_MARKS = Object.freeze(['sole', 'lamp', 'thread', 'envelope']);
/** Encounter order is not picture order. */
export const TILE_ORDER = Object.freeze([2, 0, 1, 3]);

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
  if (!Array.isArray(input.route) || input.route.length !== 3 ||
      input.route.some((id) => !Object.hasOwn(HIDING_SPOTS, id)) || new Set(input.route).size !== 3) {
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
    const choices = [options[start], options[(start + 2) % options.length]];
    const correct = (signature + index + 1) % 3;
    choices.splice(correct, 0, target);
    return {mark: CARD_MARKS[index], target, choices, correct, lead: index % children.length};
  });
  cards.push({mark: CARD_MARKS[3], lead: 3 % children.length});
  return {
    children, adult, location, route, cards, mode: input.mode, print: input.print,
    investigator: adult || 'Inspektorka Tlapka',
  };
}

export const SCRIPT = Object.freeze({
  intro: 'Přes chodbu právě přecupitala peřina! Koukal z ní roh obálky a šest pruhovaných bačkor. Pak se ozvalo: „Pšššt! Vzbudíte nám zásilku!“ Kdo se pod ní schovává? A pro koho je ten dopis? Vydejte se po stopách. Každou nalezenou kartu si nechte.',
  ending: 'Tři myší pošťačky! Říkaly, ať nevzbudíme zásilku, ale ta obálka je pro vás. Copak si vás spletly s balíčkem? Otevřete doručenku. Dobírka je jedno obrovské zívnutí.',
});
