// 列印時自動展開所有詳解與答案；印完再收回
(function () {
  var opened = [];
  window.addEventListener('beforeprint', function () {
    opened = [];
    document.querySelectorAll('details:not([open])').forEach(function (d) {
      d.setAttribute('open', '');
      opened.push(d);
    });
  });
  window.addEventListener('afterprint', function () {
    opened.forEach(function (d) { d.removeAttribute('open'); });
  });
  // KaTeX 自動排版（$...$ 行內、$$...$$ 獨立）
  document.addEventListener('DOMContentLoaded', function () {
    if (window.renderMathInElement) {
      renderMathInElement(document.body, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false }
        ],
        throwOnError: false
      });
      markWideInlineMath();
    }
  });
  // 窄螢幕上，比欄寬還寬的行內數學式改在自己的框裡橫向捲動，不把整頁撐寬
  function markWideInlineMath() {
    var cw = document.documentElement.clientWidth;
    document.querySelectorAll('.katex').forEach(function (k) {
      if (k.closest('.katex-display')) return;
      k.classList.remove('katex-wide');
      var r = k.getBoundingClientRect();
      if (r.right > cw && r.width > cw * 0.5) k.classList.add('katex-wide');
    });
  }
  var resizeTimer;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(markWideInlineMath, 150);
  });
})();
