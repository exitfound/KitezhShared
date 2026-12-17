/* The game's panel: the snapshot from the channel's configuration on open, then every broadcast.
   A broadcast is shown once the stream's video has caught up with it (the viewer's latency from
   onContext), so the panel never names a new title before the viewer sees the throw on stream. */
// Sample data for ?demo=1, for ?demo=off (no stream) and for a look at the page outside Twitch; with
// ?me=<nick> the page takes the viewer for that player, with ?ask=1 it asks who they are
var DEMO = {
  v: 1, live: true, max: 100, best: ['ladoga_kot', 97], worst: ['gusli_bro', 3], mass: null, more: 0,
  // [nick, roll, effects with minutes, own throws, free Roll left]: «c55» – curse, max 55; «c25/18» – on the floor,
  // 18 min.; «l12/8» – luck 12 min., 8% for the top on the next throw; any other letter – its minutes
  players: [['ladoga_kot', 97, '', 7, 0], ['svetloyar', 81, 's22l12/8', 5, 1], ['pereplut', 74, '', 4, 0], ['velesmir', 64, 'f9', 6, 0],
    ['bereginya', 58, 'b41', 3, 1], ['zvonar_77', 40, 'g52', 9, 0], ['domovoy', 22, 'g41/45', 2, 2], ['lesovik', 15, 'w26k6', 5, 0], ['gusli_bro', 3, 'c25/18k11', 8, 0]],
  month: { m: '2026-12', final: false, streams: 6, more: [0, 0],
    best: [['ladoga_kot', 3, 1, ''], ['svetloyar', 2, 2, ''], ['velesmir', 1, 3, '']],
    worst: [['gusli_bro', 3, 1, ''], ['zvonar_77', 2, 2, ''], ['domovoy', 1, 3, '']],
    // Every player of the month: [nick, best titles, worst titles, streams played]
    all: [['ladoga_kot', 3, 0, 6], ['svetloyar', 2, 0, 5], ['velesmir', 1, 0, 6], ['gusli_bro', 0, 3, 4], ['zvonar_77', 0, 2, 6],
      ['domovoy', 0, 1, 3], ['bereginya', 0, 0, 5], ['pereplut', 0, 0, 2], ['lesovik', 0, 0, 4]] },
  last: { m: '2026-11', best: ['velesmir'], worst: ['domovoy'] },
  rules: { curse: [75, 10, 25, 30], full: { c: 30, g: 60, s: 30, b: 60, w: 30, f: 10, l: 15, k: 15 }, luck: [50, 2, 20], choke: 5, chokeMin: 10, min: 1,
    perk: 60, mass: [10, 25, 50, 90, 75], flask: 15, guard: 45 }
};
DEMO.sum = { day: '2026-12-15', minutes: 72, throws: 31, curses: 4, flasks: 5, rerolls: 6, shields: 2, cleanses: 1,
  hundred: [], one: [['gusli_bro', 1]], thrower: ['zvonar_77', 9], villain: ['pereplut', 3], cursed: ['gusli_bro', 2],
  shielded: ['svetloyar', 2], cleansed: ['lesovik', 1], blessed: ['bereginya', 2], flask: ['luck', 3] };
// Each player's history, aligned with players: «code minute.other.a.b» newest first (src/roll/extension.py)
DEMO.hist = ['r71..97;b58..1.93;s52', '', '', 'f70.7.15.64;P66.2.71.15;r63..71;a58.8.0.7;C54.5..33;p49.8.12.47;e41..88;r32..52',
  '', '', '', '', 'k69;c67.3;a58...3;P49.3.12.47'];
// The same stream after it ended: its results instead of the effects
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
(function () {
  'use strict';

  var TEXT = {
    name: 'Китеж Roll', live: 'Эфир', offline: 'Нет эфира', lastStream: 'Последний эфир:',
    best: 'Достойнейший китежанин:', worst: 'Подзаборный китежанин:',
    bestShort: 'Достойнейший:', worstShort: 'Подзаборный:',
    nobody: 'Пока никто не бросал Roll', turn: 'Твой ход', how: '!roll в чате',
    more: '… и ещё {n}', showMe: 'Показать меня в списке.', players: ['игрок', 'игрока', 'игроков'],
    waiting: 'Ждём данные игры…', noLink: 'Нет связи с игрой, пробуем снова', lost: 'Связь потеряна',
    stale: 'Нет связи с игрой, данные могли устареть', refresh: 'Обновить',
    effects: { c: 'Проклятие', g: 'Сглаз', s: 'Щит', b: 'Благодать', w: 'Оберег', f: 'Удержание', l: 'Удача', k: 'Удушение' },
    mass: { agony: 'КРУГОВЕРТЬ ЧЕРНОМИРЬЯ: Roll у всех ниже', blessing: 'БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА: Roll у всех выше' },
    now: '{month}:', final: 'Итоги за {month}:', streams: ['стрим', 'стрима', 'стримов'],
    left: 'ещё {n} {days}', days: ['день', 'дня', 'дней'], lastDay: 'последний день',
    boardBest: 'Достойнейшие', boardWorst: 'Подзаборные', boardNobody: 'пока никого',
    boardDrawn: 'жребий', boardLatest: 'последним',
    rBest: 'Достойнейший {month}:', rBestMany: 'Достойнейшие {month}:', rWorst: 'Подзаборыш {month}:', rWorstMany: 'Подзаборыши {month}:',
    months: ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'],
    tabs: { now: 'Игра', me: 'Я', hist: 'История', sum: 'Итоги' }, sumLive: 'Этот эфир:', sumGoing: 'идёт {h} ч {m} мин.',
    min: '{n} мин.', ceil: 'макс. {n}', moreFx: '+{n}', chance: 'шанс {max}: {n}%',
    legend: 'ВОЗМОЖНЫЕ ЭФФЕКТЫ', legendHead: 'Что означает каждый эффект:', tapHint: 'Нажмите на игрока, чтобы узнать эффект:',
    groups: { fx: 'На игроке:', mass: 'На всех в чате:', titles: 'Титулы эфира:' },
    massName: { agony: 'КРУГОВЕРТЬ ЧЕРНОМИРЬЯ', blessing: 'БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА' },
    massHint: {
      agony: 'Всем в чате выпадает Roll, значение которого не превышает {top} в момент броска. С шансом {pct}% каждого накрывает ПРОКЛЯТИЕ, которое пробивает любую защиту, а УДАЧА у всех спадает. Следующие {min} мин. новый Roll не может быть выше {throwTop}, кроме броска под УДАЧЕЙ, а перебросы, ПРОКЛЯТИЯ, ЩИТЫ и ОЧИЩЕНИЯ недоступны. Новая УДАЧА слабее вдвое, УДУШЕНИЕ сильнее вдвое, а уже лежащее ПРОКЛЯТИЕ удваивается – падение вдвое медленнее, на дне оно держится вдвое дольше. Оставшееся УДЕРЖАНИЕ обмена удваивается, а всё, что раздало БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА, пропадает вместе с удвоенной БЛАГОДАТЬЮ.',
      blessing: 'Всем в чате выпадает Roll, значение которого не может быть ниже {floor} в момент броска. Каждый игрок получает ЩИТ или ОЧИЩЕНИЕ с ОБЕРЕГОМ на {guard} мин. с равной вероятностью. Тот, кто проклят, всегда получает ОЧИЩЕНИЕ. Идущая КРУГОВЕРТЬ ЧЕРНОМИРЬЯ заканчивается, УДУШЕНИЕ и УДЕРЖАНИЕ спадают. Следующие {min} мин. новый Roll не может быть ниже {throwFloor}, а перебросы, ПРОКЛЯТИЯ, ЩИТЫ и ОЧИЩЕНИЯ недоступны. УДАЧА сильнее вдвое, УДУШЕНИЕ слабее вдвое, а у кого уже есть ЩИТ, БЛАГОДАТЬ или ОБЕРЕГ, они вместо нового подарка удваиваются, но держатся не меньше {guard} мин.'
    },
    titleName: { best: 'Достойнейший китежанин', worst: 'Подзаборный китежанин' },
    titleHint: {
      best: 'Самый высокий Roll эфира среди всех. При равном значении титул забирает тот, кто выбил его последним. При сохранении титула до конца стрима на следующем эфире будет получен эффект БЛАГОДАТЬ на {perk} мин. с первого появления в чате.',
      worst: 'Самый низкий Roll эфира среди всех. При равном значении титул забирает тот, кто выбил его последним. При сохранении титула до конца стрима на следующем эфире будет получен эффект СГЛАЗ на {perk} мин. с первого появления в чате.'
    },
    waits: 'Ожидание броска для получения эффекта:', massOn: 'Действует массовый эффект {name}',
    hints: {
      g: 'ПРОКЛЯТИЕ подзаборного китежанина, полученное за прошлый эфир. Его {perk} мин. идут с первого сообщения в чате, а сам эффект ложится на первый бросок по тебе за это время. Пока на тебе УДАЧА или идёт КРУГОВЕРТЬ ЧЕРНОМИРЬЯ, СГЛАЗ ждёт, а его минуты идут. Первый Roll под СГЛАЗОМ выпадает не выше {top}, и дальше СГЛАЗ работает как ПРОКЛЯТИЕ, но не дольше этих {perk} мин. ЩИТ его не останавливает, а ОЧИЩЕНИЕ способно снять эффект.',
      c: 'Максимальный Roll проклятого во время действия эффекта – {top}, и он падает на {step} пунктов с каждым новым броском по нему: {top} → {floor}. Пока максимум не дошёл до {floor}, ПРОКЛЯТИЕ действует бессрочно. По достижении {floor} ПРОКЛЯТИЕ держится ещё {hold} мин., после чего спадает. ЩИТ его не останавливает, снять эффект может ОЧИЩЕНИЕ.',
      s: 'ЩИТ спасает от чужого переброса по тебе, а ФЛАСКА ОБМЕНА не выберет тебя в пару. Купленный ЩИТ держится {shield} мин., а полученный от БЛАГОСЛОВЕНИЯ СВЕТЛОЯРА – {guard} мин. ПРОКЛЯТИЕ пробивает ЩИТ.',
      b: 'ЩИТ достойнейшего китежанина, полученный за прошлый эфир. Его {perk} мин. идут с первого сообщения в чате. Пока БЛАГОДАТЬ держится, она спасает от чужого переброса по тебе, а ФЛАСКА ОБМЕНА не выберет тебя в пару. ПРОКЛЯТИЕ пробивает БЛАГОДАТЬ.',
      w: 'ОБЕРЕГ остаётся после ОЧИЩЕНИЯ, купленного или полученного от БЛАГОСЛОВЕНИЯ СВЕТЛОЯРА. Само ОЧИЩЕНИЕ снимает ПРОКЛЯТИЕ или СГЛАЗ и возвращает Roll, который был до купленного ПРОКЛЯТИЯ. Пока держится ОБЕРЕГ, тебя нельзя проклясть повторно. После купленного ОЧИЩЕНИЯ эффект держится {ward} мин., а после БЛАГОСЛОВЕНИЯ СВЕТЛОЯРА – {guard} мин. Пробить его может только КРУГОВЕРТЬ ЧЕРНОМИРЬЯ.',
      f: 'ФЛАСКА ОБМЕНА меняет Roll выпившего местами с Roll случайного игрока, а вместе с Roll обмениваются и все активные эффекты игроков. На обоих накладывается УДЕРЖАНИЕ на {hold} мин. Пока оно держится, оба не могут бросать Roll и перебрасывать других, но и чужой переброс их не берёт. ПРОКЛЯТИЕ при этом действует. Перешедшие с Roll УДАЧА и УДУШЕНИЕ замирают на время действия эффекта УДЕРЖАНИЯ. БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА снимает УДЕРЖАНИЕ, а КРУГОВЕРТЬ ЧЕРНОМИРЬЯ удваивает его оставшееся время.',
      l: 'ФЛАСКА УДАЧИ позволяет бросать Roll с минимальным значением в {floor}. С каждым новым броском растёт шанс выбить {max}: +{step}% за бросок, вплоть до {cap}% за одну фласку. Пока действует эффект, тебя нельзя проклясть. Несколько ФЛАСОК УДАЧИ складываются. Растёт минимальный Roll, шанс на получение {max}, а эффект обновляется по времени после последней выпитой ФЛАСКИ. Если ПРОКЛЯТИЕ легло раньше, УДАЧА не работает, пока оно не спадёт, однако её минуты при этом идут. КРУГОВЕРТЬ ЧЕРНОМИРЬЯ снимает УДАЧУ, а выпитый под ней эффект вдвое слабее, тогда как под БЛАГОСЛОВЕНИЕМ СВЕТЛОЯРА вдвое сильнее. ФЛАСКА ОБМЕНА уносит УДАЧУ вместе с Roll.',
      k: 'ФЛАСКА УДУШЕНИЯ каждую минуту отнимает {step} очков от твоего текущего Roll, каким бы оно ни было, вплоть до {min}. Под КРУГОВЕРТЬЮ ЧЕРНОМИРЬЯ она отнимает вдвое больше, а под БЛАГОСЛОВЕНИЕМ СВЕТЛОЯРА вдвое меньше. Действие прекращается с окончанием эффекта или при срабатывании БЛАГОСЛОВЕНИЯ СВЕТЛОЯРА. Каждое следующее УДУШЕНИЕ отнимает ещё {step} в минуту и продлевает эффект: он держится {dur} мин. после последней выпитой ФЛАСКИ. ФЛАСКА ОБМЕНА уносит УДУШЕНИЕ вместе с Roll.'
    },
    close: 'Закрыть', noFx: 'Эффектов нет',
    // The viewer's history, newest first: {who} – the other player, «Ты» for a mass flask the viewer drank;
    // {a} and {b} – rolls before and after. A mass flask's line takes its pieces after it
    histHead: 'Что с тобой было за эфир:', histHeadLast: 'Что с тобой было в прошлом эфире:',
    histNone: 'В этом эфире с тобой пока ничего не происходило.', histCut: 'Эфир большой, поэтому видны только последние события.',
    agoNow: 'только что', ago: '{n} мин. назад', agoH: '{h} ч {m} мин. назад', atMinute: 'на {n}-й мин. эфира', you: 'Ты',
    ev: {
      r: 'Ты выбил {a}', r0: 'Ты бросил Roll', e: 'Ты купил Доп. Roll и выбил {a}',
      p: 'Ты перебросил Roll {who}: было {a}, стало {b}', P: '{who} перебросил твой Roll: было {a}, стало {b}',
      c: 'Ты наложил ПРОКЛЯТИЕ на {who}', C: '{who} наложил на тебя ПРОКЛЯТИЕ, Roll стал {b}',
      s: 'Ты купил ЩИТ', w: 'Ты снял ПРОКЛЯТИЕ с {who}', ws: 'Ты очистился от ПРОКЛЯТИЯ', W: '{who} снял с тебя ПРОКЛЯТИЕ',
      back: ', Roll вернулся: было {a}, стало {b}',
      l: 'Ты выпил ФЛАСКУ УДАЧИ', k: 'Ты выпил ФЛАСКУ УДУШЕНИЯ',
      f: 'Ты обменялся Roll с {who}: было {a}, стало {b}', F: '{who} обменялся с тобой Roll: было {a}, стало {b}',
      a: '{who} выпил КРУГОВЕРТЬ ЧЕРНОМИРЬЯ', b: '{who} выпил БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА',
      massRoll: ', твой Roll стал {b}', massCurse: ', на тебя легло ПРОКЛЯТИЕ', massShield: ', ты получил ЩИТ',
      massCleanse: ', ты получил ОЧИЩЕНИЕ',
      g: 'СГЛАЗ пал на тебя, Roll {a}', B: 'БЛАГОДАТЬ пала на тебя', u: 'ПРОКЛЯТИЕ спало'
    },
    // The viewer's own tab
    myRoll: 'Твой Roll:', place: '{n}-е место из {of}', toBest: 'Титул достойнейшего:', toBestOf: 'от {n}', youBest: 'Ты достойнейший китежанин', youWorst: 'Ты подзаборный китежанин',
    myFx: 'На тебе:', noRoll: 'Ты ещё не совершал бросок Roll в рамках этого эфира.',
    meCut: 'Игроков в эфире так много, что панель показывает не всех, и тебя в списке нет. Свой Roll можно узнать командой !rollstat в чате.', meAsk: 'Необходимо дать разрешение на демонстрацию своего ника, чтобы увидеть информацию о своём Roll, эффектах, месте в рейтинге и т.д.',
    meLogin: 'Необходимо войти в Twitch, чтобы увидеть свою карточку.', myMonth: 'Мой {month}:', myStreams: 'Кол-во игровых стримов: {n}', myCount: '{title}:', myPlace: 'Место в топе:',
    myBest: 'Достойнейший', myWorst: 'Подзаборный', myLast: 'Итог за этот стрим:', throwsRow: 'Бросков за эфир:', freeRow: 'Бесплатных Roll:',
    // The stream's results
    sumHead: 'Итоги эфира:', sumWhen: '{day}, {h} ч {m} мин.', sumDay: '{day}', allPlayers: 'Все игроки:',
    stats: [['throws', ['Roll', 'Roll', 'Roll']], ['curses', ['проклятие', 'проклятия', 'проклятий']], ['flasks', ['фласка', 'фласки', 'фласок']],
      ['rerolls', ['переброс', 'переброса', 'перебросов']], ['shields', ['щит', 'щита', 'щитов']], ['cleanses', ['очищение', 'очищения', 'очищений']]],
    rec: { hundred: 'Выбил {max}:', one: 'Выбил {min}:', thrower: 'Больше всех Roll:', villain: 'Главный вредитель:', cursed: 'Самый проклятый:',
      shielded: 'Чаще всех защищался:', cleansed: 'Чаще всех очищался:', blessed: 'Чаще всех благословлялся:',
      flask: 'Фласка стрима:' },
    // A record's count: the forms of its word, or a fixed tail
    recOf: { thrower: ['Roll', 'Roll', 'Roll'], villain: ['прокл.', 'прокл.', 'прокл.'], cursed: ['раз', 'раза', 'раз'],
      shielded: ['щит', 'щита', 'щитов'], cleansed: ['раз', 'раза', 'раз'], blessed: ['раз', 'раза', 'раз'] },
    flasks: { swap: 'ОБМЕН', luck: 'УДАЧА', choke: 'УДУШЕНИЕ', agony: 'КРУГОВЕРТЬ', blessing: 'БЛАГОСЛОВЕНИЕ' },
    monthsOf: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
  };
  // The video's lag behind the broadcast is capped: a stale context must not freeze the panel
  var MAX_DELAY_MS = 30000;

  // The players under the two titles, the highest roll first; the rest are only counted
  var SHOWN = 10;

  // The bot broadcasts at least every 10 s while it runs, so silence is a lost connection: after this
  // long the page says so, and after the longer pause it loads itself anew for a fresh token, a fresh
  // snapshot and a new subscription. Twitch now and then opens a page without the channel's segment,
  // which a reload gives: an empty page reloads once a broadcast is overdue. Between streams the bot
  // may simply be off: the page stays quiet
  var LOST_MS = 50000;
  var RELOAD_MS = { empty: 15000, live: 120000, offline: 900000 }, RELOAD_MAX_MS = 3600000;
  // How often the silence is measured
  var WATCH_MS = 5000;

  // How long a changed number runs
  var COUNT_MS = 700;

  // The frame width in px at which the page is drawn at its own size; a narrower one only wraps text
  var BASE_WIDTH = 360;
  // Below the panel's own width the window on the video shrinks its text, but no further than this:
  // past it the layout narrows instead (one column) and the text stays legible
  var PANEL_WIDTH = 318, MIN_ZOOM = 0.9;
  // A layout narrower or lower than these, after the zoom, packs its header and columns tighter
  var NARROW = 300, LOW = 380;
  // In the Twitch app the frame is never shrunk, so a tablet's wide one must not blow the page up
  var MOBILE_ZOOM = 1.25;

  var params = new URLSearchParams(location.search);
  var mobile = params.get('platform') === 'mobile';
  // The state on screen before the new one, for what moves; null – nothing may move
  var before = null;
  // The broadcasts waiting for the video, and when the last of them is due
  var state = null, delayMs = 0, timers = [], dueAt = 0;
  // The viewer's own login, their account id, and whether they can be asked who they are
  var me = null, myId = null, canAsk = false;
  // The last broadcast, the reloads since one came, and whether the page says the connection is lost
  var heardAt = Date.now(), tries = 0, lost = false;
  var $ = function (id) { return document.getElementById(id); };
  // The panel under the stream splits the game into tabs; the window on the video keeps its one screen
  // The panel and the window on the video carry the whole page; only a fullscreen overlay would not
  var anchor = params.get('anchor') || 'panel', tabbed = anchor !== 'video_overlay';
  document.body.classList.toggle('tabbed', tabbed);
  // The open tab, when the snapshot on screen came (its minutes count from it), whose hint is open
  var tab = params.get('tab') || 'now', gotAt = Date.now(), sheetFor = null, sheetHtml = null;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fill(s, vars) { return s.replace(/\{(\w+)\}/g, function (m, k) { return k in vars ? vars[k] : m; }); }
  function monthOf(m) { return TEXT.monthsOf[Number(String(m).slice(5, 7)) - 1] || m; }
  function monthName(m) { return TEXT.months[Number(String(m).slice(5, 7)) - 1] || m; }
  function capital(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  // The viewer's own nick stands out wherever it is, for them alone
  function nickname(nick) { return '<span class="nick' + (nick === me ? ' me' : '') + '">' + esc(nick) + '</span>'; }
  function nicks(list) { return list.map(function (n) { return '<b' + (n === me ? ' class="me"' : '') + '>' + esc(n) + '</b>'; }).join(' · '); }

  // «6 стримов»: the Russian form a number asks for
  function count(n, forms) {
    var ten = n % 10, hundred = n % 100;
    return n + ' ' + (ten === 1 && hundred !== 11 ? forms[0] : ten > 1 && ten < 5 && (hundred < 12 || hundred > 14) ? forms[1] : forms[2]);
  }

  // ---------- the stream ----------
  // The letters of the effects the page knows
  function effects(player) {
    return (player ? player[2] : '').replace(/[^a-z]/g, '').split('').filter(function (c) { return TEXT.effects[c]; });
  }
  // The numbers behind each letter: {c: {n: 25, m: 18}}; minutes count down from the snapshot's arrival
  function fxInfo(player) {
    var out = {}, re = /([a-z])(\d+)?(?:\/(\d+))?/g, m, s = player ? player[2] : '';
    while ((m = re.exec(s))) out[m[1]] = { n: m[2] === undefined ? null : Number(m[2]), m: m[3] === undefined ? null : Number(m[3]) };
    return out;
  }
  // Whole minutes left now, rounded up as the game rounds them
  function left(n) {
    if (n === null) return null;
    return Math.max(1, n - Math.floor((Date.now() - gotAt) / 60000));
  }
  // The curse carries its ceiling first and its minutes second; every other effect, the evil eye
  // included, its minutes first
  function minutesOf(c, e) { return c === 'c' ? left(e.m) : left(e.n); }
  // The game's settings the hints name; a snapshot without them is an older game's, and the demo's stand in
  function rules() { return (state && state.rules) || DEMO.rules; }
  function playerOf(nick) { return state ? state.players.filter(function (p) { return p[0] === nick; })[0] : null; }
  // The panel names each effect with its minutes, «Щит 22 мин.», the falling curse with its ceiling,
  // «Проклятие макс. 55»; the window on the video keeps the plain names
  function fxText(c, e) {
    var name = TEXT.effects[c];
    if (!tabbed || !e) return name;
    if (c === 'c') return name + ' ' + (e.m !== null ? fill(TEXT.min, { n: left(e.m) }) : fill(TEXT.ceil, { n: e.n }));
    return e.n === null ? name : name + ' ' + fill(TEXT.min, { n: left(e.n) });
  }
  // On a tile the name stands left and its minutes right, in one column for every player
  function fxRowText(c, e) {
    var full = fxText(c, e), name = TEXT.effects[c];
    if (full === name) return esc(name);
    return '<i>' + esc(name) + '</i><em>' + esc(full.slice(name.length + 1)) + '</em>';
  }
  // In the panel the effects go by the minutes they have left, the soonest to end first; a falling
  // curse, which has no end yet, comes last. The window on the video keeps the game's order
  function soonest(fx, info) {
    if (!tabbed) return fx;
    return fx.map(function (c, i) { return { c: c, i: i, m: info[c] ? minutesOf(c, info[c]) : null }; })
      .sort(function (a, b) { return (a.m === null) - (b.m === null) || (a.m || 0) - (b.m || 0) || a.i - b.i; })
      .map(function (x) { return x.c; });
  }
  function same(a, b) { return a.slice().sort().join('') === b.slice().sort().join(''); }
  // In the panel a tile and a title name the two effects that end soonest, so a busy player does
  // not stretch the row: the rest are only counted, and the hint lists them
  var TILE_FX = 2, TITLE_FX = 2;
  function capped(fx, most) {
    if (!tabbed || fx.length <= most) return { shown: fx, rest: 0 };
    return { shown: fx.slice(0, most), rest: fx.length - most };
  }
  // Only the panel's tiles open a hint: the window on the video stays as it is
  function hintable(nick, fx) { return tabbed && fx.length ? ' data-hint="' + esc(nick) + '" tabindex="0" role="button"' : ''; }
  // Title holders carry their effects as coloured plates, the other players name them in a line
  function plates(fx, nick) {
    var was = fxBefore(nick), cap = capped(soonest(fx, fxInfo(playerOf(nick))), TITLE_FX);
    return fx.length ? '<span class="fx">' + cap.shown.map(function (c) {
      return '<span class="e ' + c + (before && was.indexOf(c) < 0 ? ' new' : '') + '"><svg aria-hidden="true"><use href="#i-' + c + '"/></svg>' + esc(fxText(c, fxInfo(playerOf(nick))[c])) + '</span>';
    }).join('') + (cap.rest ? '<span class="e more">' + esc(fill(TEXT.moreFx, { n: cap.rest })) + '</span>' : '') + '</span>' : '';
  }
  // The tile's ground: each effect's colour over an equal share of its width
  function bands(fx) {
    if (!fx.length) return '';
    return ' style="background:linear-gradient(100deg,' + fx.map(function (c, i) {
      return 'var(--fx-' + c + ') ' + Math.round(100 * i / fx.length) + '% ' + Math.round(100 * (i + 1) / fx.length) + '%';
    }).join(',') + ')"';
  }
  // A number that changed carries the one it counts from (countUp())
  function value(n, from) {
    return '<span class="v"' + (from !== undefined && from !== n ? ' data-from="' + Number(from) + '"' : '') + '>' + esc(n) + '</span>';
  }

  // ---------- what changed ----------
  // Only a change the viewer is there for moves: not the first snapshot, not the start or end of a stream
  function remember(s) {
    if (!s || !s.live) return null;
    // No prototype: a nick such as «constructor» would find an inherited property
    var players = Object.create(null);
    s.players.forEach(function (p) { players[p[0]] = p; });
    return { players: players, best: s.best && s.best[0], worst: s.worst && s.worst[0] };
  }
  // Where a player's number counts from: their last roll, 0 for a new player, undefined – nothing to count
  function rollBefore(nick) {
    if (!before) return undefined;
    return before.players[nick] ? before.players[nick][1] : 0;
  }
  function fxBefore(nick) { return effects(before && before.players[nick]); }

  function titleBar(kind, label, holder, fx, tap) {
    // A new holder: a gleam over the best title, the worst goes under the water for a moment
    var moved = !before ? '' : before[kind] !== holder[0] ? (kind === 'best' ? ' crowned' : ' sunk')
      : rollBefore(holder[0]) !== holder[1] ? ' fresh' : '';
    return '<div class="title ' + kind + moved + (tabbed && fx.length ? ' has-fx' : '') + '"' + hintable(holder[0], tap ? [kind] : fx) + '><div class="who"><span class="t">' + esc(label) + '</span>' + nickname(holder[0]) + '</div>'
      + plates(fx, holder[0]) + value(holder[1], rollBefore(holder[0])) + '</div>';
  }

  function tile(player) {
    var fx = soonest(effects(player), fxInfo(player)), was = fxBefore(player[0]), from = rollBefore(player[0]);
    // The old colours stay below while the new ones pour over them
    var poured = !!before && !same(was, fx), info = fxInfo(player), cap = capped(fx, TILE_FX);
    return '<div class="tile' + (from !== undefined && from !== player[1] ? ' fresh' : '') + '"' + bands(poured ? was : fx)
      + hintable(player[0], fx) + '>'
      + (poured ? '<i class="pour"' + bands(fx) + '></i>' : '')
      + (cap.rest ? '<span class="nk">' + nickname(player[0]) + '<span class="more">' + esc(fill(TEXT.moreFx, { n: cap.rest })) + '</span></span>' : nickname(player[0])) + value(player[1], from)
      + (fx.length ? '<span class="line' + (poured ? ' new' : '') + '">' + cap.shown.map(function (c, i) {
        // The dot stays on the line of the word before it; in the panel each effect with its minutes
        // takes a line of its own
        return '<span>' + (tabbed ? fxRowText(c, info[c]) : esc(TEXT.effects[c])) + (i < fx.length - 1 && !tabbed ? ' <b>•</b>' : '') + '</span>';
      }).join(' ') + '</span>' : '')
      + '</div>';
  }

  // The invitation to play; offline there is no game to call to, only that nobody played
  function turn(wide, live) {
    return '<div class="tile turn' + (wide ? ' wide' : '') + '"><span class="nick">' + esc(wide ? TEXT.nobody : TEXT.turn)
      + '</span>' + (live ? '<span class="line">' + esc(TEXT.how) + '</span>' : '') + '</div>';
  }

  function streamPart(s) {
    var html = s.live ? '' : '<h2>' + esc(TEXT.lastStream) + '<span>'
      + (s.players.length ? esc(count(s.players.length + (s.more || 0), TEXT.players)) : '') + '</span></h2>';
    // A mass flask works for minutes of a stream: past it the plate would hang until the next one
    if (s.live && s.mass && TEXT.mass[s.mass]) {
      var massLeft = tabbed && typeof s.massMin === 'number' ? left(s.massMin) : null;
      html += '<div class="banner ' + s.mass + '"' + (massLeft !== null ? ' data-hint="!' + s.mass + '" tabindex="0" role="button"' : '') + '>'
        + '<span>' + esc(massLeft !== null ? fill(TEXT.massOn, { name: TEXT.massName[s.mass] }) : TEXT.mass[s.mass]) + '</span>' + (massLeft !== null ? '<b>' + esc(fill(TEXT.min, { n: massLeft })) + '</b>' : '') + '</div>';
    }
    if (!s.players.length) return html + '<div class="tiles">' + turn(true, s.live) + '</div>';
    var titles = [['best', s.best], ['worst', s.worst]].filter(function (t) { return t[1]; });
    var holders = titles.map(function (t) { return t[1][0]; });
    var bars = titles.map(function (t) {
      var player = s.players.filter(function (p) { return p[0] === t[1][0]; })[0];
      // Past the stream the effects say nothing, and the cards are half as wide
      return titleBar(t[0], s.live ? TEXT[t[0]] : TEXT[t[0] + 'Short'], t[1], s.live ? effects(player) : [], s.live);
    }).join('');
    html += s.live ? bars : '<div class="pair">' + bars + '</div>';
    var others = s.players.filter(function (p) { return holders.indexOf(p[0]) < 0; });
    // The viewer sees themselves below the shown ones too, on a tile of their own past the count
    var own = others.slice(SHOWN).filter(function (p) { return p[0] === me; });
    var rest = Math.max(0, others.length - SHOWN) - own.length + (s.more || 0);
    var shown = others.slice(0, SHOWN), invite = s.live ? turn(false, true) : '';
    if (rest + own.length > 0) {
      html += tiles(shown, '', s.live) + (rest ? '<p class="note">' + esc(fill(TEXT.more, { n: rest })) + '</p>' : '');
      if (own.length || invite) html += tiles(own, invite, s.live);
    } else {
      html += tiles(shown, invite, s.live);
    }
    return html + (canAsk ? '<button type="button" class="show-me">' + esc(TEXT.showMe) + '</button>' : '');
  }
  function tiles(players, after, live) {
    return '<div class="tiles' + (live ? '' : ' flat') + '">' + players.map(function (p) {
      return tile(live ? p : [p[0], p[1], '']);
    }).join('') + after + '</div>';
  }

  // ---------- the month ----------
  // How far the month has gone by the viewer's calendar, today counted as a day left, as on the overlay.
  // null – the month of the snapshot is not the current one
  function progress(m) {
    var now = new Date(), key = now.getFullYear() + '-' + ('0' + (now.getMonth() + 1)).slice(-2);
    if (m.final || key !== m.m) return null;
    var all = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
    return { left: all - now.getDate() + 1, share: now.getDate() / all };
  }

  function top(kind, label, places, more) {
    var rows = places.map(function (p) {
      var tag = p[3] === 'd' ? TEXT.boardDrawn : p[3] === 'l' ? TEXT.boardLatest : '';
      return '<p><span class="who">' + nickname(p[0]) + (tag ? '<span class="tag">' + esc(tag) + '</span>' : '')
        + '</span>' + value('×' + p[1]) + '</p>';
    }).join('') || '<p class="none">' + esc(TEXT.boardNobody) + '</p>';
    if (more > 0) rows += '<p class="none">' + esc(fill(TEXT.more, { n: more })) + '</p>';
    return '<section class="top"><h3 class="' + kind + '">' + esc(label) + '</h3>' + rows + '</section>';
  }

  function monthPart(s) {
    var m = s.month, last = s.last;
    if (!m) return '';
    var gone = progress(m), sub = count(m.streams, TEXT.streams);
    if (gone) sub += ', ' + (gone.left === 1 ? TEXT.lastDay : fill(TEXT.left, { n: gone.left, days: count(gone.left, TEXT.days).split(' ')[1] }));
    var html = '<h2>' + esc(m.final ? fill(TEXT.final, { month: monthName(m.m) }) : fill(TEXT.now, { month: capital(monthName(m.m)) })) + '<span>' + esc(sub) + '</span></h2>';
    if (gone) html += '<div class="days"><i style="width:' + Math.round(100 * gone.share) + '%"></i></div>';
    html += '<div class="tops">' + top('best', TEXT.boardBest, m.best, m.more[0]) + top('worst', TEXT.boardWorst, m.worst, m.more[1]) + '</div>';
    if (last && !m.final && (last.best.length || last.worst.length)) {
      html += '<div class="past">' + [['best', last.best, TEXT.rBest, TEXT.rBestMany], ['worst', last.worst, TEXT.rWorst, TEXT.rWorstMany]]
        .filter(function (r) { return r[1].length; })
        .map(function (r) {
          return '<p class="' + r[0] + '"><span>' + esc(fill(r[1].length > 1 ? r[3] : r[2], { month: monthOf(last.m) })) + '</span><span class="won">' + nicks(r[1]) + '</span></p>';
        }).join('') + '</div>';
    }
    return html;
  }

  // ---------- tabs ----------
  function tabsBar() {
    var nav = $('tabs');
    nav.hidden = false;
    nav.innerHTML = ['now', 'me', 'hist', 'sum'].map(function (t) {
      var label = TEXT.tabs[t];
      return '<button type="button" data-tab="' + t + '"' + (t === tab ? ' class="on" aria-current="page"' : '') + '>' + esc(label) + '</button>';
    }).join('');
  }
  function legendButton() {
    return '<p class="tip">' + esc(TEXT.tapHint) + '</p><button type="button" class="legend">' + esc(TEXT.legend) + '</button>';
  }

  // ---------- an effect explained ----------
  // One effect as a row: its plate, the minutes left and a bar of them, what it does
  function hintText(c) {
    var r = rules(), curse = r.curse;
    var vars = c === 'c' ? { top: curse[0], step: curse[1], floor: curse[2], hold: curse[3] }
      : c === 'g' ? { perk: r.perk, top: curse[0] }
      : c === 'l' ? { floor: r.luck[0], step: r.luck[1], cap: r.luck[2], max: state ? state.max : 100, dur: r.full.l }
      : c === 'k' ? { step: r.choke, min: r.chokeMin === undefined ? r.min : r.chokeMin, dur: r.full.k }
      : c === 'b' ? { perk: r.perk }
      : c === 's' ? { shield: r.full.s, guard: guardMinutes() }
      : c === 'w' ? { ward: r.full.w, guard: guardMinutes() }
      : c === 'f' ? { hold: r.full.f } : {};
    return fill(TEXT.hints[c], vars);
  }
  // The mass flasks' own minutes and the length of БЛАГОСЛОВЕНИЕ's gifts; a snapshot older than these
  // keys falls back to the flask's minutes and a gift as long as a bought one
  function flaskMinutes() { var r = rules(); return r.flask === undefined ? r.full.l : r.flask; }
  function guardMinutes() { var r = rules(); return r.guard === undefined ? r.full.s : r.guard; }
  function massText(kind) {
    var m = rules().mass;
    return fill(TEXT.massHint[kind], { top: m[0], throwTop: m[1], pct: m[2], floor: m[3], throwFloor: m[4], min: flaskMinutes(),
      guard: guardMinutes() });
  }
  function plate(cls, icon, name) {
    return '<span class="e ' + cls + '">' + (icon ? '<svg aria-hidden="true"><use href="#i-' + icon + '"/></svg>' : '') + esc(name) + '</span>';
  }
  // A legend entry: the plate and the start of its text as far as it fits, the whole text opens under them
  function legendRow(cls, icon, name, text) {
    return '<details class="lg"><summary>' + plate(cls, icon, name) + '<span class="tag">' + esc(text) + '</span></summary><p>' + esc(text) + '</p></details>';
  }
  function legend() {
    var r = rules();
    return '<h2>' + esc(TEXT.legendHead) + '</h2>'
      + '<h3 class="group">' + esc(TEXT.groups.fx) + '</h3>' + Object.keys(TEXT.effects).map(function (c) {
        return legendRow(c, c, TEXT.effects[c], hintText(c));
      }).join('')
      + '<h3 class="group">' + esc(TEXT.groups.mass) + '</h3>' + ['blessing', 'agony'].map(function (k) {
        return legendRow(k, '', TEXT.massName[k], massText(k));
      }).join('')
      + '<h3 class="group">' + esc(TEXT.groups.titles) + '</h3>' + ['best', 'worst'].map(function (k) {
        return legendRow(k, '', TEXT.titleName[k], fill(TEXT.titleHint[k], { perk: r.perk }));
      }).join('');
  }
  function fxRow(c, e) {
    var mins = e ? minutesOf(c, e) : null, extra = '', full = rules().full[c];
    if (c === 'l' && e && e.m !== null) extra = '<span class="chance">' + esc(fill(TEXT.chance, { n: e.m, max: state ? state.max : 100 })) + '</span>';
    var html = '<div class="fxrow"><div class="fxtop"><span class="e ' + c + '"><svg aria-hidden="true"><use href="#i-' + c + '"/></svg>' + esc(TEXT.effects[c]) + '</span>'
      + extra + (mins !== null ? '<span class="left">' + esc(fill(TEXT.min, { n: mins })) + '</span>' : '') + '</div>';
    if (mins !== null && full) html += '<div class="bar ' + c + '"><i style="width:' + Math.round(100 * Math.min(1, mins / full)) + '%"></i></div>';
    if (c === 'c' && e) html += ladder(e.m !== null ? rules().curse[2] : e.n);
    if (c === 'g' && e) html += e.m !== null ? ladder(e.m) : '<p class="waits">' + esc(TEXT.waits) + '</p>';
    return html + '<p>' + esc(hintText(c)) + '</p></div>';
  }
  // The curse's way down: the maxima passed, the one now, the ones ahead. A doubled curse falls by
  // smaller steps: the step at or below its ceiling stands for it
  function ladder(now) {
    var curse = rules().curse, steps = [], mark = false;
    for (var n = curse[0]; n > curse[2]; n -= curse[1]) steps.push(n);
    steps.push(curse[2]);
    // Seven marks at most fit the card
    if (steps.length > 7) return '';
    return '<div class="ladder">' + steps.map(function (n) {
      var here = !mark && n <= now;
      if (here) mark = true;
      return '<span class="' + (n > now ? 'gone' : here ? 'now' : '') + '">' + n + '</span>';
    }).join('<i></i>') + '</div>';
  }
  // again – a redraw of the open sheet: nothing moves if its text is the same, otherwise the card keeps
  // its scroll and its opened entries, and does not slide in anew
  function sheet(what, again) {
    sheetFor = what;
    var box = $('sheet'), html;
    if (what === '?') {
      html = legend();
    } else if (what.charAt(0) === '!') {
      var kind = what.slice(1), mins = state && state.mass === kind ? left(state.massMin === undefined ? null : state.massMin) : null;
      if (!TEXT.massName[kind] || mins === null) { closeSheet(); return; }
      html = '<div class="fxrow"><div class="fxtop">' + plate(kind, '', TEXT.massName[kind]) + '<span class="left">' + esc(fill(TEXT.min, { n: mins })) + '</span></div>'
        + '<div class="bar ' + kind + '"><i style="width:' + Math.round(100 * Math.min(1, mins / flaskMinutes())) + '%"></i></div><p>' + esc(massText(kind)) + '</p></div>';
    } else {
      var p = playerOf(what), info = fxInfo(p);
      if (!p) { closeSheet(); return; }
      var held = state.best && state.best[0] === p[0] ? 'best' : state.worst && state.worst[0] === p[0] ? 'worst' : null;
      var title = held ? '<div class="fxrow"><div class="fxtop">' + plate(held, '', TEXT.titleName[held]) + '</div><p>'
        + esc(fill(TEXT.titleHint[held], { perk: rules().perk })) + '</p></div>' : '';
      html = '<h2>' + nickname(p[0]) + '<span class="v">' + esc(p[1]) + '</span></h2>' + title
        + (soonest(effects(p), info).map(function (c) { return fxRow(c, info[c]); }).join('') || (title ? '' : '<p class="none">' + esc(TEXT.noFx) + '</p>'));
    }
    html = '<div class="card" role="dialog" aria-modal="true">' + html + '<button type="button" class="close">' + esc(TEXT.close) + '</button></div>';
    var card = box.querySelector('.card');
    if (again && card && html === sheetHtml) return;
    var scroll = again && card ? card.scrollTop : 0;
    var opened = again && card ? Array.prototype.map.call(card.querySelectorAll('details'), function (d) { return d.open; }) : [];
    box.innerHTML = sheetHtml = html;
    card = box.querySelector('.card');
    if (again) {
      card.classList.add('still');
      Array.prototype.forEach.call(card.querySelectorAll('details'), function (d, i) { d.open = !!opened[i]; });
      card.scrollTop = scroll;
    }
    box.hidden = false;
  }
  function closeSheet() { sheetFor = sheetHtml = null; $('sheet').hidden = true; }

  // ---------- the viewer's own tab ----------
  // A player's place in the whole stream: the list's index plus the players cut before it (gaps)
  function placeOfIndex(s, i) {
    return (s.gaps || []).reduce(function (n, g) { return g[0] <= i ? n + g[1] : n; }, i + 1);
  }
  function mePart(s) {
    if (!me) {
      return '<div class="mecard ask"><p>' + esc(canAsk ? TEXT.meAsk : TEXT.meLogin) + '</p>'
        + (canAsk ? '<button type="button" class="show-me">' + esc(TEXT.showMe) + '</button>' : '') + '</div>';
    }
    var i = -1;
    s.players.forEach(function (p, n) { if (p[0] === me) i = n; });
    if (i < 0) {
      // A list cut to fit Twitch's limit may have left the viewer out: they may well have thrown
      var none = s.more ? TEXT.meCut : TEXT.noRoll;
      return '<div class="mecard ask"><p class="big">' + esc(none) + '</p>' + (s.live && !s.more ? '<p>' + esc(TEXT.how) + '</p>' : '') + '</div>';
    }
    var p = s.players[i], info = fxInfo(p), fx = soonest(effects(p), info);
    var isBest = s.best && s.best[0] === me, isWorst = s.worst && s.worst[0] === me;
    var kind = isBest ? ' best' : isWorst ? ' worst' : '';
    // The title the viewer holds, or what it takes live, as the first strip under the card
    var status = isBest ? '<p class="best"><span>' + esc(TEXT.youBest) + '</span></p>'
      : isWorst ? '<p class="worst"><span>' + esc(TEXT.youWorst) + '</span></p>'
      : s.live && s.best ? '<p><span>' + esc(TEXT.toBest) + '</span><b>' + esc(fill(TEXT.toBestOf, { n: s.best[1] })) + '</b></p>' : '';
    var html = '<div class="mecard' + kind + '"><div class="mehead"><div class="who"><span class="t">' + esc(s.live ? TEXT.myRoll : TEXT.myLast) + '</span>'
      + nickname(me) + '<span class="sub">' + esc(fill(TEXT.place, { n: placeOfIndex(s, i), of: s.players.length + (s.more || 0) })) + '</span></div>'
      + '<span class="v">' + esc(p[1]) + '</span></div>'
      + '</div><div class="rows">' + status + '<p><span>' + esc(TEXT.throwsRow) + '</span><b>' + (p[3] || 0) + '</b></p>'
      + (s.live && typeof p[4] === 'number' ? '<p><span>' + esc(TEXT.freeRow) + '</span><b>' + p[4] + '</b></p>' : '') + '</div>';
    if (s.live) {
      html += '<h2>' + esc(TEXT.myFx) + '</h2>' + (fx.length ? fx.map(function (c) { return fxRow(c, info[c]); }).join('') : '<p class="note">' + esc(TEXT.noFx) + '</p>');
    }
    return html;
  }
  function myMonth(s) {
    var m = s.month;
    if (!me || !m || !m.all) return '';
    var row = m.all.filter(function (r) { return r[0] === me; })[0];
    if (!row) return '';
    // A place among every player of the month: one more than those with more such titles
    function placeOf(k) {
      if (!row[k]) return '–';
      return 1 + m.all.filter(function (r) { return r[k] > row[k]; }).length;
    }
    var head = '<h2>' + esc(fill(TEXT.myMonth, { month: monthName(m.m) })) + '<span>' + esc(fill(TEXT.myStreams, { n: row[3] })) + '</span></h2>';
    return head + [['best', TEXT.myBest, 1], ['worst', TEXT.myWorst, 2]].map(function (t) {
      return '<div class="mine ' + t[0] + '"><p><span>' + esc(fill(TEXT.myCount, { title: t[1] })) + '</span><b>' + row[t[2]] + '</b></p>'
        + '<p><span>' + esc(TEXT.myPlace) + '</span><b>' + placeOf(t[2]) + '</b></p></div>';
    }).join('');
  }

  // ---------- the viewer's history ----------
  // An event's colour: the effect it is about, a mass flask's own, or a plain throw
  var EV_COLOUR = { c: 'c', C: 'c', g: 'g', s: 's', B: 'b', w: 'w', W: 'w', u: 'w', l: 'l', k: 'k', f: 'f', F: 'f', a: 'agony', b: 'blessing' };
  // When it was: minutes ago during the stream, the minute of the stream after it
  function when(s, minute) {
    if (!s.live) return fill(TEXT.atMinute, { n: minute + 1 });
    var total = s.sum && typeof s.sum.minutes === 'number' ? s.sum.minutes : null;
    if (total === null) return '';
    var n = Math.max(0, Math.round(total - minute + (gotAt ? (Date.now() - gotAt) / 60000 : 0)));
    if (n < 1) return TEXT.agoNow;
    return n < 60 ? fill(TEXT.ago, { n: n }) : fill(TEXT.agoH, { h: Math.floor(n / 60), m: n % 60 });
  }
  // One event as the game writes it, «P66.2.71.15»: the code, the minute of the stream, the other player
  // (an index into players, a nick if cut, nothing – the viewer), a, b
  function histRow(s, event) {
    var type = event.charAt(0), f = event.slice(1).split('.');
    var ref = f[1] || '', a = f[2] || '', b = f[3] || '';
    var nick = !ref ? null : /^\d+$/.test(ref) ? (s.players[+ref] || [])[0] : ref;
    var who = nick ? '<b>' + esc(nick) + '</b>' : esc(TEXT.you);
    var key = type === 'w' && !nick ? 'ws' : type === 'r' && !a ? 'r0' : type;
    var line = esc(TEXT.ev[key] || '');
    if ((type === 'w' || type === 'W') && a && b) line += esc(TEXT.ev.back);
    if (type === 'a' || type === 'b') {
      if (b) line += esc(TEXT.ev.massRoll);
      if (type === 'a' && a === '1') line += esc(TEXT.ev.massCurse);
      if (type === 'b' && a === '1') line += esc(TEXT.ev.massShield);
      if (type === 'b' && a === '2') line += esc(TEXT.ev.massCleanse);
    }
    var text = line.replace('{who}', who).replace(/\{a\}/g, esc(a)).replace(/\{b\}/g, esc(b));
    // A roll stays on one line with its word
    text = text.replace(/(Roll |было |стало |стал |выбил )?\d+/g, function (m) { return '<span class="nw">' + m + '</span>'; });
    var colour = EV_COLOUR[type], at = when(s, +f[0] || 0);
    return '<div class="hrow"><i class="dot' + (colour ? ' ' + colour : '') + '"></i><div><p>' + text + '</p>'
      + (at ? '<span class="ago">' + esc(at) + '</span>' : '') + '</div></div>';
  }
  function histPart(s) {
    if (!me) return mePart(s);
    var i = -1;
    s.players.forEach(function (p, n) { if (p[0] === me) i = n; });
    if (i < 0) return mePart(s);
    var raw = s.hist && s.hist[i], events = raw ? raw.split(';') : [];
    var html = '<h2>' + esc(s.live ? TEXT.histHead : TEXT.histHeadLast) + '</h2>';
    html += events.length ? '<div class="hist">' + events.map(function (e) { return histRow(s, e); }).join('') + '</div>' : '<p class="note">' + esc(TEXT.histNone) + '</p>';
    if (s.histCut) html += '<p class="tip">' + esc(TEXT.histCut) + '</p>';
    return html;
  }

  // ---------- the stream's results ----------
  function sumPart(s) {
    var u = s.sum;
    if (!u) return streamPart(s);
    var d = new Date(u.day + 'T12:00:00'), day = d.getDate() + ' ' + TEXT.monthsOf[d.getMonth()];
    var timed = typeof u.minutes === 'number', when = { day: day, h: Math.floor(u.minutes / 60), m: u.minutes % 60 };
    var sub = s.live ? (timed ? fill(TEXT.sumGoing, when) : '') : fill(timed ? TEXT.sumWhen : TEXT.sumDay, when);
    var html = '<h2>' + esc(s.live ? TEXT.sumLive : TEXT.sumHead) + '<span>' + esc(sub) + '</span></h2>';
    var bars = [['best', s.best], ['worst', s.worst]].filter(function (t) { return t[1]; }).map(function (t) {
      return titleBar(t[0], TEXT[t[0] + 'Short'], t[1], []);
    }).join('');
    html += '<div class="pair">' + bars + '</div>';
    html += '<div class="stats">' + TEXT.stats.map(function (st) {
      var n = u[st[0]] || 0;
      return '<div><b>' + n + '</b><span>' + esc(count(n, st[1]).split(' ').slice(1).join(' ')) + '</span></div>';
    }).join('') + '</div>';
    var rows = [];
    ['hundred', 'one'].forEach(function (k) {
      // Only the most frequent: several nicks only when their counts are equal
      var most = u[k] && u[k].length ? Math.max.apply(null, u[k].map(function (h) { return h[1]; })) : 0;
      if (most) rows.push([k, u[k].filter(function (h) { return h[1] === most; }).map(function (h) { return nickname(h[0]) + (h[1] > 1 ? ' <i>×' + h[1] + '</i>' : ''); }).join(' ')]);
    });
    ['thrower', 'villain', 'cursed', 'shielded', 'cleansed', 'blessed'].forEach(function (k) {
      if (u[k]) rows.push([k, nickname(u[k][0]) + ' <i>' + esc(count(u[k][1], TEXT.recOf[k])) + '</i>']);
    });
    if (u.flask && TEXT.flasks[u.flask[0]]) {
      rows.push(['flask', '<span class="flask ' + u.flask[0] + '">' + esc(TEXT.flasks[u.flask[0]]) + '</span> <i>×' + u.flask[1] + '</i>']);
    }
    var ends = { max: s.max, min: rules().min };
    html += rows.length ? '<div class="records">' + rows.map(function (r) {
      return '<p class="' + r[0] + '"><span class="k">' + esc(fill(TEXT.rec[r[0]], ends)) + '</span><span class="r">' + r[1] + '</span></p>';
    }).join('') + '</div>' : '';
    return html;
  }
  // Every player of the finished stream under the water: the best SHOWN, the rest counted, the viewer
  // on a tile of their own past the count, as on the game's tab
  function allPart(s) {
    if (!s.sum || !s.players.length || s.live) return '';
    var html = '<h2>' + esc(TEXT.allPlayers) + '<span>' + esc(count(s.players.length + (s.more || 0), TEXT.players)) + '</span></h2>';
    var own = s.players.slice(SHOWN).filter(function (p) { return p[0] === me; });
    var rest = Math.max(0, s.players.length - SHOWN) - own.length + (s.more || 0);
    html += tiles(s.players.slice(0, SHOWN), '', false);
    if (rest) html += '<p class="note">' + esc(fill(TEXT.more, { n: rest })) + '</p>';
    return html + (own.length ? tiles(own, '', false) : '');
  }

  // What is on now stands in the sky, the other part under the water: the month while a stream is
  // live, the last stream between streams
  function render() {
    var live = $('live');
    live.hidden = $('water').hidden = !state;
    if (!state) {
      $('sky').innerHTML = '<p class="empty">' + esc(lost ? TEXT.noLink : TEXT.waiting) + '</p>' + (lost ? refresh() : '');
      return;
    }
    live.classList.toggle('on', !!state.live && !lost);
    live.textContent = lost ? TEXT.lost : state.live ? TEXT.live : TEXT.offline;
    var parts, body = $('body'), scroll = body.scrollTop;
    if (tabbed) {
      tabsBar();
      parts = tab === 'me' ? [mePart(state), myMonth(state)]
        : tab === 'hist' ? [histPart(state), '']
        : tab === 'sum' ? [sumPart(state), allPart(state)]
        : [streamPart(state) + (state.live ? legendButton() : ''), monthPart(state)];
      if (tab === 'now' && !state.live && parts[1]) parts.reverse();
      if (sheetFor) sheet(sheetFor, true);
    } else {
      parts = [streamPart(state), monthPart(state)];
      if (!state.live && parts[1]) parts.reverse();
    }
    $('sky').innerHTML = (lost ? '<p class="stale">' + esc(TEXT.stale) + '</p>' + refresh() : '') + parts[0];
    $('under').innerHTML = parts[1];
    settle();
    body.scrollTop = scroll;
    countUp();
  }

  function refresh() { return '<button type="button" class="refresh">' + esc(TEXT.refresh) + '</button>'; }

  // A changed number runs to its new value; a screen reader waits for the last one
  function countUp() {
    var body = $('body'), numbers = Array.prototype.slice.call(body.querySelectorAll('[data-from]'));
    if (!numbers.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var runs = numbers.map(function (el) { return { el: el, from: Number(el.getAttribute('data-from')), to: Number(el.textContent) }; });
    var start = performance.now();
    body.setAttribute('aria-busy', 'true');
    function draw(part) { runs.forEach(function (r) { r.el.textContent = Math.round(r.from + (r.to - r.from) * part); }); }
    draw(0);
    requestAnimationFrame(function step(now) {
      var t = Math.min(1, Math.max(0, (now - start) / COUNT_MS));
      draw(1 - Math.pow(1 - t, 3));
      if (t < 1) requestAnimationFrame(step);
      else body.removeAttribute('aria-busy');
    });
  }

  // A page that scrolls anyway shows the city in full size
  function settle() {
    var body = $('body');
    body.classList.remove('long');
    body.classList.toggle('long', body.scrollHeight > body.clientHeight);
  }

  // ---------- size ----------
  // The window on the video may be far wider than the panel, and Twitch may shrink a wide page to fit
  // the player: the page grows with its frame, so its text keeps its share of the window
  function fit() {
    var w = window.innerWidth, h = window.innerHeight;
    var zoom = w > BASE_WIDTH ? w / BASE_WIDTH : w >= PANEL_WIDTH || mobile ? 1 : Math.max(MIN_ZOOM, w / PANEL_WIDTH);
    if (mobile) zoom = Math.min(zoom, MOBILE_ZOOM);
    document.body.style.zoom = zoom;
    // Media queries see the frame, not the zoomed layout: the layout's own size picks the packing
    document.body.classList.toggle('narrow', w / zoom < NARROW);
    document.body.classList.toggle('low', h / zoom < LOW);
    settle();
  }

  // ---------- data ----------
  function parse(text) {
    try {
      var s = JSON.parse(text);
      return s && s.v === 1 && Array.isArray(s.players) ? s : null;
    } catch (e) {
      return null;
    }
  }
  function apply(s) {
    // The same snapshot twice would cut short what still moves
    if (!s || JSON.stringify(s) === JSON.stringify(state)) return;
    before = s.live && !document.hidden ? remember(state) : null;
    state = s;
    gotAt = Date.now();
    // Between streams silence says nothing about the connection
    if (!s.live) lost = false;
    if (ext) me = ownNick(s);
    render();
  }
  // A broadcast waits for the video. The newest one always ends up on screen: one shown at once drops
  // those still waiting, and a shorter delay never puts a later one before an earlier one
  function later(s) {
    if (!s) return;
    // A page with nothing to show does not wait either
    if (!state || !delayMs || !s.live) {
      timers.splice(0).forEach(clearTimeout);
      dueAt = 0;
      apply(s);
      return;
    }
    var now = performance.now();
    dueAt = Math.max(dueAt, now + delayMs);
    timers.push(setTimeout(function () { timers.shift(); apply(s); }, dueAt - now));
  }

  // ---------- the connection ----------
  // The count of reloads lives in the frame's history entry, which a reload keeps and nothing stores
  function keepTries(n) {
    tries = n;
    try { history.replaceState({ tries: n }, ''); } catch (e) { /* counted anew after the reload */ }
  }
  function heard() {
    heardAt = Date.now();
    if (tries) keepTries(0);
    tell(false);
  }
  function tell(now) {
    if (now === lost) return;
    lost = now;
    before = null;
    render();
  }
  function reload() {
    keepTries(tries + 1);
    location.reload();
  }
  // A page nobody sees waits: it is measured again as soon as it is looked at
  function watch() {
    if (document.hidden) return;
    var quiet = Date.now() - heardAt, offline = !!state && !state.live;
    tell(!offline && (tries > 0 || (!!state && quiet > LOST_MS)));
    // Each reload that brought no broadcast doubles the pause, so a bot that is off does not make the page blink
    var pause = RELOAD_MS[!state ? 'empty' : offline ? 'offline' : 'live'] * Math.pow(2, tries);
    if (quiet > Math.min(pause, RELOAD_MAX_MS)) reload();
  }

  // ---------- the viewer ----------
  function know(login, ask) {
    if (login === me && ask === canAsk) return;
    me = login;
    canAsk = ask;
    // Nothing in the game moved: the list is drawn anew without its animations
    before = null;
    render();
  }
  // The viewer's login: the nick in the snapshot that stands by their account id
  function ownNick(s) {
    var ids = (s && s.ids) || {};
    return (myId && Object.keys(ids).filter(function (nick) { return ids[nick] === myId; })[0]) || null;
  }
  // Who is watching, if they let the extension know. Read from the token Twitch signs: the app on a
  // phone gives no token for Twitch's API, so the login cannot be asked for there
  function recognise(auth) {
    var claims = {};
    try {
      claims = JSON.parse(atob(auth.token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    } catch (e) { /* a token of another shape names nobody */ }
    // The streamer is never asked on their own channel
    myId = claims.user_id || (claims.role === 'broadcaster' ? claims.channel_id : null) || null;
    // A viewer without an account («A…») has nobody to show
    know(ownNick(state), !myId && String(auth.userId).charAt(0) === 'U');
  }

  $('name').textContent = TEXT.name;
  // Twitch asks the viewer itself; a «yes» comes back through onAuthorized
  $('body').addEventListener('click', function (event) {
    if (event.target.classList.contains('show-me') && ext) ext.actions.requestIdShare();
    if (event.target.classList.contains('refresh')) reload();
    if (event.target.classList.contains('legend')) sheet('?');
    var hint = event.target.closest('[data-hint]');
    if (hint) sheet(hint.getAttribute('data-hint'));
  });
  $('tabs').addEventListener('click', function (event) {
    var b = event.target.closest('[data-tab]');
    if (!b || b.getAttribute('data-tab') === tab) return;
    tab = b.getAttribute('data-tab');
    before = null;
    $('body').scrollTop = 0;
    render();
  });
  $('sheet').addEventListener('click', function (event) {
    if (event.target === $('sheet') || event.target.classList.contains('close')) closeSheet();
  });
  // The minutes on the viewer's tab and in a hint count down between snapshots
  setInterval(function () { if (tabbed && state && state.live) { before = null; render(); } }, 20000);
  // Once poured, the new colours are the tile's own: the old ones would show as a rim at its edge
  $('sky').addEventListener('animationend', function (event) {
    var el = event.target;
    if (!el.classList.contains('pour')) return;
    el.parentNode.style.background = el.style.background;
    el.remove();
  });
  fit();
  window.addEventListener('resize', fit);
  // Text measured in a fallback font has another height
  if (document.fonts) document.fonts.ready.then(settle);

  var ext = window.Twitch && window.Twitch.ext;
  if (params.get('demo') || !ext) {
    // Twitch's helper is loaded outside Twitch too: the demo is not its page, and ?me= names the viewer
    ext = null;
    var demo = params.get('demo') === 'off' ? DEMO_OFF : DEMO;
    if (params.get('mass')) { demo.mass = params.get('mass'); demo.massMin = 12; }
    me = params.get('me');
    canAsk = params.get('ask') === '1';
    apply(window.KITEZH_DEMO || demo);
    if (params.get('hint')) sheet(params.get('hint'));
    return;
  }
  ext.onContext(function (context) {
    var lag = Number(context && context.hlsLatencyBroadcaster);
    delayMs = isFinite(lag) && lag > 0 ? Math.min(lag * 1000, MAX_DELAY_MS) : 0;
  });
  ext.onAuthorized(recognise);
  // The segment is the snapshot of when the page opened: a broadcast that came before it is newer
  var broadcast = false;
  ext.configuration.onChanged(function () {
    var segment = ext.configuration.broadcaster;
    if (!broadcast) apply(segment && parse(segment.content));
  });
  ext.listen('broadcast', function (_target, _type, message) {
    heard();
    var s = parse(message);
    if (s) broadcast = true;
    later(s);
  });
  tries = (history.state && history.state.tries) || 0;
  setInterval(watch, WATCH_MS);
  document.addEventListener('visibilitychange', watch);
  render();
})();

