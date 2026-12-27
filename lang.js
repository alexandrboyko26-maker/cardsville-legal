// Language switch: ?lang=uk from the app wins, then the last choice, then the browser. Unknown languages open in English.
function setLang(l, keep) {
  document.querySelectorAll('[data-lang]').forEach(el => { el.hidden = el.dataset.lang !== l; });
  document.querySelectorAll('.lang button').forEach(b => { const on = b.dataset.set === l; b.classList.toggle('active', on); b.setAttribute('aria-pressed', on); });
  document.documentElement.lang = l;
  if (keep) try { localStorage.setItem('cardsville-lang', l); } catch (e) {}
}
(function () {
  // ?app=1: the page is shown in a sheet of the app, which has its own title and background
  if (new URLSearchParams(location.search).get('app')) {
    document.body.classList.add('app');
    document.querySelectorAll('a[href$=".html"]').forEach(a => { a.search = location.search; });
  }
  const have = [...document.querySelectorAll('.lang button')].map(b => b.dataset.set);
  let saved = null; try { saved = localStorage.getItem('cardsville-lang'); } catch (e) {}
  const pick = [new URLSearchParams(location.search).get('lang'), saved, (navigator.language || '').slice(0, 2).toLowerCase()].find(l => have.includes(l)) || 'en';
  setLang(pick, false);
  document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => setLang(b.dataset.set, true)));
})();
