// Small conveniences for the Wood Pigeon site. Every page works without them.
(() => {
  // A link to an answer opens it; opening an answer puts its address in the
  // location bar, ready to share. Answers keep the same ids in both languages.
  // The browser scrolls to the answer itself; opening it only adds to the page
  // below that point.
  const openFromAddress = () => {
    const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    const answer = target && target.closest('details');
    if (answer) answer.open = true;
  };
  openFromAddress();
  addEventListener('hashchange', openFromAddress);

  for (const answer of document.querySelectorAll('details[id]')) {
    answer.addEventListener('toggle', () => {
      if (answer.open && location.hash !== '#' + answer.id) history.replaceState(null, '', '#' + answer.id);
    });
  }

  // Switching language keeps your place on the page.
  for (const link of document.querySelectorAll('.site-nav a[hreflang]')) {
    link.addEventListener('click', () => {
      if (location.hash) link.hash = location.hash;
    });
  }

  // A printed page shows every answer.
  addEventListener('beforeprint', () => {
    for (const answer of document.querySelectorAll('details:not([open])')) {
      answer.open = true;
      answer.dataset.printed = '';
    }
  });
  addEventListener('afterprint', () => {
    for (const answer of document.querySelectorAll('details[data-printed]')) {
      answer.open = false;
      delete answer.dataset.printed;
    }
  });

  // The app's Help menu opens the English pages. Visitors whose browser prefers
  // Chinese, arriving from outside this site, are offered the Chinese page.
  const chinese = document.querySelector('.site-nav a[hreflang="zh-Hans"]');
  const stylesheet = document.querySelector('link[rel="stylesheet"]');
  const preferred = (navigator.languages && navigator.languages[0]) || navigator.language || '';
  if (document.documentElement.lang !== 'en' || !chinese || !stylesheet || !/^zh\b/i.test(preferred)) return;
  if (document.referrer.startsWith(new URL('..', stylesheet.href).href)) return;

  const hint = document.createElement('div');
  hint.className = 'lang-hint';
  hint.lang = 'zh-Hans';
  const row = document.createElement('div');
  row.className = 'wrap';
  const text = document.createElement('p');
  const link = document.createElement('a');
  link.href = chinese.href + location.hash;
  link.textContent = '查看简体中文版';
  text.append('这一页有简体中文版本。', link);
  const close = document.createElement('button');
  close.type = 'button';
  close.setAttribute('aria-label', '关闭提示');
  close.textContent = '×';
  close.addEventListener('click', () => hint.remove());
  row.append(text, close);
  hint.append(row);
  document.querySelector('.skip').after(hint);
})();
