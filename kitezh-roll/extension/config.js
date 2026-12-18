/* The streamer's setup page. There is nothing to set, it says so in the streamer's language */
(function () {
  'use strict';
  var TEXT = window.KITEZH_TEXT;
  document.title = TEXT.setup.title;
  document.getElementById('name').textContent = TEXT.name;
  document.getElementById('note').innerHTML = TEXT.setup.note;
})();
