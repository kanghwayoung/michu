/* 월간 미추 VOL. 02 — 1월호 프리뷰 보조 스크립트
   창간호 main.js 는 역사 연재 회차 탭의 기본값을 제1편(#ep1)으로 잡는다.
   1월호 지면에는 제5~8편만 있어서 그대로 두면 편이 모두 감춰지므로,
   주소에 맞는 편이 없을 때 첫 편(제5편)을 다시 보여 준다. */
(function () {
  'use strict';

  var panels = Array.prototype.slice.call(document.querySelectorAll('main .episode[id]'));
  if (!panels.length) return;

  var first = panels[0];
  var m = /^#ep(\d+)$/.exec(window.location.hash || '');
  var hashed = m ? panels.filter(function (p) { return p.id === 'ep' + m[1]; })[0] : null;
  if (hashed) return;

  panels.forEach(function (p) {
    var on = p === first;
    p.classList.toggle('is-active', on);
    p.style.display = on ? '' : 'none';
  });

  var firstNum = first.id.replace('ep', '');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-ep-tab]'));
  tabs.forEach(function (t) {
    var on = t.getAttribute('data-ep-tab') === firstNum;
    t.classList.toggle('is-active', on);
    if (on) t.setAttribute('aria-current', 'true');
    else t.removeAttribute('aria-current');
  });
})();
