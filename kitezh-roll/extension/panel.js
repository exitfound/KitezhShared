/* The game's panel: the snapshot from the channel's configuration on open, then every broadcast.
   A broadcast is shown once the stream's video has caught up with it (the viewer's latency from
   onContext), so the panel never names a new title before the viewer sees the throw on stream. */
// Sample data for ?demo=1, for ?demo=off (no stream) and for a look at the page outside Twitch; with
// ?me=<nick> the page takes the viewer for that player, with ?ask=1 it asks who they are
var DEMO = {
  v: 1, live: true, max: 100, best: ['ladoga_kot', 97], worst: ['gusli_bro', 3], mass: null, more: 0,
  players: [['ladoga_kot', 97, ''], ['svetloyar', 81, 'sl'], ['pereplut', 74, ''], ['velesmir', 64, 'f'], ['bereginya', 58, 'b'],
    ['zvonar_77', 40, ''], ['domovoy', 22, 'w'], ['lesovik', 15, 'wk'], ['gusli_bro', 3, 'ck']],
  month: { m: '2026-12', final: false, streams: 6, more: [0, 0],
    best: [['ladoga_kot', 3, 1, ''], ['svetloyar', 2, 2, ''], ['velesmir', 1, 3, '']],
    worst: [['gusli_bro', 3, 1, ''], ['zvonar_77', 2, 2, ''], ['domovoy', 1, 3, '']] },
  last: { m: '2026-11', best: ['velesmir'], worst: ['domovoy'] }
};
(function () {
  'use strict';

  var TEXT = {
    name: 'Китеж Roll', live: 'Эфир', offline: 'Нет эфира', lastStream: 'Последний эфир:',
    best: 'Достойнейший китежанин:', worst: 'Подзаборный китежанин:',
    bestShort: 'Достойнейший:', worstShort: 'Подзаборный:',
    nobody: 'Пока никто не бросал Roll', turn: 'Твой ход', how: '!roll в чате',
    more: '… и ещё {n}', showMe: 'Показать меня в списке', players: ['игрок', 'игрока', 'игроков'],
    waiting: 'Ждём данные игры…',
    effects: { c: 'Проклятие', s: 'Щит', b: 'Благодать', w: 'Оберег', f: 'Удержание', l: 'Удача', k: 'Удушение' },
    mass: { agony: 'АГОНИЯ ЧЕРНОМИРЬЯ: Roll у всех ниже', blessing: 'БЛАГОСЛОВЕНИЕ СВЕТЛОЯРА: Roll у всех выше' },
    now: '{month}:', final: 'Итоги за {month}:', streams: ['стрим', 'стрима', 'стримов'],
    left: 'ещё {n} {days}', days: ['день', 'дня', 'дней'], lastDay: 'последний день',
    boardBest: 'Достойнейшие', boardWorst: 'Подзаборные', boardNobody: 'пока никого',
    boardDrawn: 'жребий', boardLatest: 'последним',
    rBest: 'Достойнейший {month}:', rBestMany: 'Достойнейшие {month}:', rWorst: 'Подзаборыш {month}:', rWorstMany: 'Подзаборыши {month}:',
    months: ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'],
    monthsOf: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
  };
  // The video's lag behind the broadcast is capped: a stale context must not freeze the panel
  var MAX_DELAY_MS = 30000;

  // The players under the two titles, the highest roll first; the rest are only counted
  var SHOWN = 10;

  // How long a changed number runs
  var COUNT_MS = 700;

  // The frame width in px at which the page is drawn at its own size; a narrower one only wraps text
  var BASE_WIDTH = 360;
  // In the Twitch app the frame is never shrunk, so a tablet's wide one must not blow the page up
  var MOBILE_ZOOM = 1.25;

  var params = new URLSearchParams(location.search);
  var mobile = params.get('platform') === 'mobile';
  // The state on screen before the new one, for what moves; null – nothing may move
  var before = null;
  // The broadcasts waiting for the video, and when the last of them is due
  var state = null, delayMs = 0, timers = [], dueAt = 0;
  // The viewer's own login, whose account id it belongs to, and whether they can be asked who they are
  var me = null, myId = null, canAsk = false;
  var $ = function (id) { return document.getElementById(id); };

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
    return (player ? player[2] : '').split('').filter(function (c) { return TEXT.effects[c]; });
  }
  // Title holders carry their effects as coloured plates, the other players name them in a line
  function plates(fx, nick) {
    var was = fxBefore(nick);
    return fx.length ? '<span class="fx">' + fx.map(function (c) {
      return '<span class="e ' + c + (before && was.indexOf(c) < 0 ? ' new' : '') + '"><svg aria-hidden="true"><use href="#i-' + c + '"/></svg>' + esc(TEXT.effects[c]) + '</span>';
    }).join('') + '</span>' : '';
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

  function titleBar(kind, label, holder, fx) {
    // A new holder: a gleam over the best title, the worst goes under the water for a moment
    var moved = !before ? '' : before[kind] !== holder[0] ? (kind === 'best' ? ' crowned' : ' sunk')
      : rollBefore(holder[0]) !== holder[1] ? ' fresh' : '';
    return '<div class="title ' + kind + moved + '"><div class="who"><span class="t">' + esc(label) + '</span>' + nickname(holder[0]) + '</div>'
      + plates(fx, holder[0]) + value(holder[1], rollBefore(holder[0])) + '</div>';
  }

  function tile(player) {
    var fx = effects(player), was = fxBefore(player[0]), from = rollBefore(player[0]);
    // The old colours stay below while the new ones pour over them
    var poured = !!before && was.join('') !== fx.join('');
    return '<div class="tile' + (from !== undefined && from !== player[1] ? ' fresh' : '') + '"' + bands(poured ? was : fx) + '>'
      + (poured ? '<i class="pour"' + bands(fx) + '></i>' : '')
      + nickname(player[0]) + value(player[1], from)
      + (fx.length ? '<span class="line' + (poured ? ' new' : '') + '">' + fx.map(function (c, i) {
        // The dot stays on the line of the word before it
        return '<span>' + esc(TEXT.effects[c]) + (i < fx.length - 1 ? ' <b>•</b>' : '') + '</span>';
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
    if (s.live && s.mass && TEXT.mass[s.mass]) html += '<div class="banner ' + s.mass + '">' + esc(TEXT.mass[s.mass]) + '</div>';
    if (!s.players.length) return html + '<div class="tiles">' + turn(true, s.live) + '</div>';
    var titles = [['best', s.best], ['worst', s.worst]].filter(function (t) { return t[1]; });
    var holders = titles.map(function (t) { return t[1][0]; });
    var bars = titles.map(function (t) {
      var player = s.players.filter(function (p) { return p[0] === t[1][0]; })[0];
      // Past the stream the effects say nothing, and the cards are half as wide
      return titleBar(t[0], s.live ? TEXT[t[0]] : TEXT[t[0] + 'Short'], t[1], s.live ? effects(player) : []);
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

  // What is on now stands in the sky, the other part under the water: the month while a stream is
  // live, the last stream between streams
  function render() {
    var live = $('live');
    live.hidden = $('water').hidden = !state;
    if (!state) {
      $('sky').innerHTML = '<p class="empty">' + esc(TEXT.waiting) + '</p>';
      return;
    }
    live.classList.toggle('on', !!state.live);
    live.textContent = state.live ? TEXT.live : TEXT.offline;
    var parts = [streamPart(state), monthPart(state)], body = $('body'), scroll = body.scrollTop;
    if (!state.live && parts[1]) parts.reverse();
    $('sky').innerHTML = parts[0];
    $('under').innerHTML = parts[1];
    settle();
    body.scrollTop = scroll;
    countUp();
  }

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
    var zoom = Math.max(1, window.innerWidth / BASE_WIDTH);
    document.body.style.zoom = mobile ? Math.min(zoom, MOBILE_ZOOM) : zoom;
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
    render();
  }
  // A broadcast waits for the video. The newest one always ends up on screen: one shown at once drops
  // those still waiting, and a shorter delay never puts a later one before an earlier one
  function later(s) {
    if (!s) return;
    if (!delayMs || !s.live) {
      timers.splice(0).forEach(clearTimeout);
      dueAt = 0;
      apply(s);
      return;
    }
    var now = performance.now();
    dueAt = Math.max(dueAt, now + delayMs);
    timers.push(setTimeout(function () { timers.shift(); apply(s); }, dueAt - now));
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
  // Who is watching, if they let the extension know: Twitch gives the account's id, its API the login
  // the snapshot names players by. Called anew with every token, so a failed request is repeated
  function recognise(auth) {
    var id = window.Twitch.ext.viewer.role === 'broadcaster' ? auth.channelId : window.Twitch.ext.viewer.id;
    if (!id) {
      myId = null;
      // A viewer without an account («A…») has nobody to show
      know(null, String(auth.userId).charAt(0) === 'U');
      return;
    }
    if (id === myId) return;
    know(null, false);
    fetch('https://api.twitch.tv/helix/users?id=' + encodeURIComponent(id), {
      headers: { 'Authorization': 'Extension ' + auth.helixToken, 'Client-Id': auth.clientId }
    }).then(function (r) { return r.ok ? r.json() : null; }).then(function (answer) {
      var user = answer && answer.data && answer.data[0];
      if (!user) return;
      myId = id;
      know(user.login, false);
    }).catch(function () {});
  }

  $('name').textContent = TEXT.name;
  // Twitch asks the viewer itself; a «yes» comes back through onAuthorized
  $('body').addEventListener('click', function (event) {
    if (event.target.classList.contains('show-me') && ext) ext.actions.requestIdShare();
  });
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
    if (params.get('demo') === 'off') DEMO.live = false;
    me = params.get('me');
    canAsk = params.get('ask') === '1';
    apply(window.KITEZH_DEMO || DEMO);
    return;
  }
  ext.onContext(function (context) {
    var lag = Number(context && context.hlsLatencyBroadcaster);
    delayMs = isFinite(lag) && lag > 0 ? Math.min(lag * 1000, MAX_DELAY_MS) : 0;
  });
  ext.onAuthorized(recognise);
  ext.configuration.onChanged(function () {
    var segment = ext.configuration.broadcaster;
    apply(segment && parse(segment.content));
  });
  ext.listen('broadcast', function (_target, _type, message) { later(parse(message)); });
  render();
})();

