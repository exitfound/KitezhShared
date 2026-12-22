/* Sample data for ?demo=1, for ?demo=off (no stream) and for a look at the page outside Twitch. panel.js loads it
   there alone, and the zip for Twitch leaves it out. With ?me=<nick> the page takes the viewer for that player,
   with ?ask=1 it asks who they are */
var DEMO = {
  v: 1, live: true, max: 100, best: ['ladoga_kot', 97], worst: ['gusli_bro', 3], mass: null, more: 0,
  // [nick, roll, effects with minutes, own throws, free Roll left]. The effects' letters are those
  // of the snapshot the game sends
  players: [['ladoga_kot', 97, '', 7, 0], ['svetloyar', 81, 's22l12/8', 5, 1], ['pereplut', 74, '', 4, 0], ['velesmir', 64, 'f9', 6, 0],
    ['bereginya', 58, 'b41', 3, 1], ['zvonar_77', 40, 'g52', 9, 0], ['domovoy', 22, 'g41/45', 2, 2], ['lesovik', 15, 'w26k6', 5, 0], ['gusli_bro', 3, 'c25/18k11', 8, 0]],
  month: { m: '2026-12', final: false, streams: 6, more: [0, 0],
    best: [['ladoga_kot', 3, 1, ''], ['svetloyar', 2, 2, ''], ['velesmir', 1, 3, '']],
    worst: [['gusli_bro', 3, 1, ''], ['zvonar_77', 2, 2, ''], ['domovoy', 1, 3, '']],
    // Every player of the month as [nick, best titles, worst titles, streams played]
    all: [['ladoga_kot', 3, 0, 6], ['svetloyar', 2, 0, 5], ['velesmir', 1, 0, 6], ['gusli_bro', 0, 3, 4], ['zvonar_77', 0, 2, 6],
      ['domovoy', 0, 1, 3], ['bereginya', 0, 0, 5], ['pereplut', 0, 0, 2], ['lesovik', 0, 0, 4]] },
  last: { m: '2026-11', best: ['velesmir'], worst: ['domovoy'] },
  rules: { curse: [75, 10, 25, 30], full: { c: 30, g: 60, s: 30, b: 60, w: 30, f: 10, l: 15, k: 15 }, luck: [50, 2, 20], choke: 5, chokeMin: 10, min: 1,
    perk: 60, mass: [10, 25, 50, 90, 75], flask: 15, guard: 45 }
};
DEMO.sum = { day: '2026-12-15', minutes: 72, throws: 31, curses: 4, flasks: 5, rerolls: 6, shields: 2, cleanses: 1,
  hundred: [], one: [['gusli_bro', 1]], thrower: ['zvonar_77', 9], villain: ['pereplut', 3], cursed: ['gusli_bro', 2],
  shielded: ['svetloyar', 2], cleansed: ['lesovik', 1], blessed: ['bereginya', 2], flask: ['luck', 3] };
// Each player's history, aligned with players, as «code minute.other.a.b» newest first (src/roll/extension.py)
DEMO.hist = ['r71..97;b58..1.93;s52', '', '', 'f70.7.15.64;P66.2.71.15;r63..71;a58.8.0.7;C54.5..33;p49.8.12.47;e41..88;r32..52',
  '', '', '', '', 'k69;c67.3;a58...3;P49.3.12.47'];
// The same stream after it ended, with its results instead of the effects
var DEMO_OFF = JSON.parse(JSON.stringify(DEMO));
DEMO_OFF.live = false;
DEMO_OFF.players.forEach(function (p) { p[2] = ''; });
// Past ten players the rest are only counted
DEMO_OFF.hist.splice(8, 0, '', '', '', '', '', '');
DEMO_OFF.players.splice(8, 0, ['vodyanoy', 12, '', 2, 1], ['kikimora', 11, '', 4, 0], ['leshy_77', 9, '', 3, 0],
  ['polkan', 8, '', 1, 2], ['zhar_ptica', 6, '', 2, 1], ['bayun', 4, '', 5, 0]);
DEMO_OFF.sum = Object.assign({}, DEMO.sum, { day: '2026-12-14', minutes: 163, throws: 63, curses: 7, flasks: 9, rerolls: 12, shields: 4, cleanses: 2,
  hundred: [['ladoga_kot', 2]], one: [['gusli_bro', 2], ['domovoy', 1]], thrower: ['zvonar_77', 14], villain: ['pereplut', 4], cursed: ['gusli_bro', 3],
  shielded: ['svetloyar', 3], cleansed: ['lesovik', 2], blessed: ['bereginya', 3], flask: ['choke', 4] });
window.KITEZH_SAMPLES = { on: DEMO, off: DEMO_OFF };
