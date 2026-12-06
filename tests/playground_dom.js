/* Smoke test of docs/playground.html in jsdom (needs: npm install jsdom). Usage: node tests/playground_dom.js
   Loads the page, checks the Alligator example, breaks a format, finds a route. Exit code 1 on a failure. */
const path = require('path');
let JSDOM; try { ({ JSDOM } = require('jsdom')); } catch (e) { console.log('jsdom is not installed: skipped'); process.exit(0); }
const file = path.resolve(__dirname, '..', 'docs', 'playground.html');
let failed = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) failed++; };
JSDOM.fromFile(file, { runScripts: 'dangerously', resources: 'usable', pretendToBeVisual: true }).then(dom => {
  const w = dom.window, d = w.document;
  w.addEventListener('error', e => { console.log('page error:', e.message); failed++; });
  setTimeout(() => {
    const $ = id => d.getElementById(id), text = () => $('result').textContent;
    ok(/6 fit, 0 do not fit, 0 unknown/.test(text()), 'Alligator example: 6 steps fit (' + text().slice(0, 40).trim() + ')');
    ok($('txt').value.includes('alligator=>inputoutput') && $('txt').value.includes('tool:'), 'pipe text names the tools by registry id');
    ok(d.querySelectorAll('nav.menu a').length >= 7, 'menu is there');
    ok(!!d.querySelector('#preview svg') && !!d.querySelector('button.fs'), 'the pipe is drawn in a preview, with a fullscreen button');
    // break the formats of "relations": keep only HTML
    const rel = Array.from(d.querySelectorAll('#stores .row')).find(r => r.querySelector('input').value.startsWith('Allen relations'));
    const chip = (row, label) => Array.from(row.querySelectorAll('.chip')).find(c => c.textContent === label);
    ['Turtle', 'Cypher Query Language', 'comma-separated values'].forEach(l => { const c = chip(Array.from(d.querySelectorAll('#stores .row')).find(r => r.querySelector('input').value.startsWith('Allen relations')), l); if (c && c.classList.contains('on')) c.click(); });
    chip(Array.from(d.querySelectorAll('#stores .row')).find(r => r.querySelector('input').value.startsWith('Allen relations')), 'HTML').click();
    ok(/ 2 do not fit/.test(text()), 'wrong copy: two steps do not fit (' + text().slice(0, 50).trim() + ')');
    // route from CSV to Turtle
    $('from').value = 'http://www.wikidata.org/entity/Q935809'; $('to').value = 'http://www.wikidata.org/entity/Q114409'; $('find').click();
    ok(d.querySelectorAll('#routes [data-use-route]').length >= 1, 'a route from CSV to Turtle is found');
    d.querySelector('#routes [data-use-route]').click();
    ok(/ 0 do not fit/.test(text()) && /fit/.test(text()), 'the pipe built from the route fits (' + text().slice(0, 40).trim() + ')');
    process.exit(failed ? 1 : 0);
  }, 800);
});
