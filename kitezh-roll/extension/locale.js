/* The viewer's language and texts for panel.js and config.js. Twitch names the language in the page's
   address (language, else locale), texts.js holds every language, and a text the viewer's language
   lacks stays Russian */
(function () {
  'use strict';
  var all = window.KITEZH_LOCALES || {}, query = new URLSearchParams(location.search);
  var lang = String(query.get('language') || query.get('locale') || '').toLowerCase().split(/[-_]/)[0];
  if (!all[lang]) lang = 'ru';
  // Groups merge key by key, a list is taken whole
  function merge(base, over) {
    var out = {};
    Object.keys(base).forEach(function (k) {
      var b = base[k], o = over[k];
      out[k] = o === undefined ? b : b && typeof b === 'object' && !Array.isArray(b) ? merge(b, o) : o;
    });
    return out;
  }
  window.KITEZH_LANG = lang;
  window.KITEZH_TEXT = merge(all.ru || {}, all[lang] || {});
  document.documentElement.lang = lang;
})();
