/* Helper of tests/test_lp.py: runs the JavaScript side (docs/lpcheck.js, docs/pipesvg.js) and prints JSON.
   node tests/roundtrip.js check <pipeId>      verdicts of a pipe of playground-data.js
   node tests/roundtrip.js route FROM TO       routes between two format IRIs
   node tests/roundtrip.js built FROM TO       text, formats csv and verdicts of the pipe built from the first route
   node tests/roundtrip.js svg                 the graphic of every pipe in docs/pipes_txt */
const fs = require('fs'), path = require('path'), vm = require('vm');
const docs = path.resolve(__dirname, '..', 'docs');
const ctx = { window: undefined }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(docs, 'playground-data.js'), 'utf8') + '\nthis.D = LP_PLAYGROUND;', ctx);
global.LP_FONT_CSS = new Function(fs.readFileSync(path.join(docs, 'fontface.js'), 'utf8') + '; return LP_FONT_CSS;')();
const D = ctx.D, LPCheck = require(path.join(docs, 'lpcheck.js')), { lpPipeSvg } = require(path.join(docs, 'pipesvg.js')), { parse } = require(path.join(docs, 'pipetordf.js'));
const [cmd, a, b] = process.argv.slice(2);
if (cmd === 'check') {
  console.log(JSON.stringify(LPCheck.check(D.pipes[a], D.tools)));
} else if (cmd === 'route') {
  console.log(JSON.stringify(LPCheck.routes(D.tools, [a], [b], 4, 20)));
} else if (cmd === 'built') {
  const chain = LPCheck.routes(D.tools, [a], [b], 4, 20)[0], m = LPCheck.fromRoute(chain, D.tools, D.formats, 'built');
  console.log(JSON.stringify({ text: LPCheck.toText(m, D.tools), csv: LPCheck.toFormatsCsv(m), verdicts: LPCheck.check(m, D.tools) }));
} else if (cmd === 'svg') {
  const out = {};
  fs.readdirSync(path.join(docs, 'pipes_txt')).filter(f => f.endsWith('.txt')).forEach(f => {
    const id = f.slice(0, -4), py = fs.readFileSync(path.join(docs, 'svg', id + '.svg'), 'utf8');
    out[id] = { js: lpPipeSvg(parse(id, fs.readFileSync(path.join(docs, 'pipes_txt', f), 'utf8')), py.match(/aria-label="([^"]*)"/)[1].replace(/&amp;/g, '&')), py };
  });
  console.log(JSON.stringify(out));
}
