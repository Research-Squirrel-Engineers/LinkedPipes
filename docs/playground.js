/* Linked Pipes playground: build a pipe from registry tools and check the file formats. Data: playground-data.js (generated), rules: lpcheck.js. */
(function () {
  var D = LP_PLAYGROUND, TOOLS = D.tools, FORMATS = JSON.parse(JSON.stringify(D.formats)), REPO = 'https://github.com/Research-Squirrel-Engineers/LinkedPipes';
  var model = { id: 'my_pipe', label: 'My pipe', stores: [], steps: [] }, proposals = {};
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function fl(f) { return FORMATS[f] || f.split('/').pop(); }
  function toolName(t) { return TOOLS[t] ? TOOLS[t].name : t; }
  function nextId(prefix, list) { var n = 1; while (list.some(function (x) { return x.id === prefix + n; })) n++; return prefix + n; }
  function toggle(arr, v) { var i = arr.indexOf(v); if (i >= 0) arr.splice(i, 1); else arr.push(v); }
  function used() { var u = {}; Object.keys(TOOLS).forEach(function (t) { TOOLS[t].reads.concat(TOOLS[t].writes).forEach(function (f) { u[f] = 1; }); }); return Object.keys(u).sort(function (a, b) { return fl(a).toLowerCase() < fl(b).toLowerCase() ? -1 : 1; }); }
  function allFormats() { return Object.keys(FORMATS).sort(function (a, b) { return fl(a).toLowerCase() < fl(b).toLowerCase() ? -1 : 1; }); }
  function toolsForCheck() {                      // registry formats plus the ones the visitor ticked in step 4
    var t = {};
    Object.keys(TOOLS).forEach(function (id) { t[id] = { name: TOOLS[id].name, reads: TOOLS[id].reads.slice(), writes: TOOLS[id].writes.slice() }; });
    Object.keys(proposals).forEach(function (id) {
      if (!t[id]) return;
      ['reads', 'writes'].forEach(function (d) { (proposals[id][d] || []).forEach(function (f) { if (t[id][d].indexOf(f) < 0) t[id][d].push(f); }); });
    });
    return t;
  }
  function parseToolInput(v) { var m = /\[([0-9A-Z]{8})\]\s*$/.exec(v || ''); return m && TOOLS[m[1]] ? m[1] : null; }

  function chips(list, on, attr) {
    return list.map(function (f) { return '<span class="chip' + (on.indexOf(f) >= 0 ? ' on' : '') + '" ' + attr + ' data-f="' + esc(f) + '">' + esc(fl(f)) + '</span>'; }).join('');
  }

  function render() {
    $('pid').value = model.id; $('ptitle').value = model.label;
    // stores
    $('stores').innerHTML = model.stores.map(function (s, i) {
      return '<div class="row"><input data-store-label="' + i + '" value="' + esc(s.label) + '" size="30"> <code>' + esc(s.id) + '</code> ' +
        '<button class="light" data-del-store="' + i + '">Remove</button><br>' + chips(allFormats(), s.formats, 'data-sf="' + i + '"') + '</div>';
    }).join('') || '<p class="small">No data stores yet.</p>';
    // steps
    $('steps').innerHTML = model.steps.map(function (st, i) {
      var tl = st.tools.map(function (t) { return '<span class="chip tool">' + esc(toolName(t)) + ' <span data-del-tool="' + i + ':' + t + '" style="cursor:pointer">&times;</span></span>'; }).join('');
      var rd = model.stores.map(function (s) { return '<label class="inline"><input type="checkbox" data-rd="' + i + ':' + s.id + '"' + (st.reads.indexOf(s.id) >= 0 ? ' checked' : '') + '> ' + esc(s.label) + '</label>'; }).join('') || '&ndash;';
      var wr = model.stores.map(function (s) { return '<label class="inline"><input type="checkbox" data-wr="' + i + ':' + s.id + '"' + (st.writes.indexOf(s.id) >= 0 ? ' checked' : '') + '> ' + esc(s.label) + '</label>'; }).join('') || '&ndash;';
      return '<div class="row"><strong>' + esc(st.id) + '</strong> ' + (tl || '<em>' + esc(st.label || 'no tool') + '</em>') +
        ' <input data-add-tool="' + i + '" list="toollist" size="18" placeholder="add a tool"> <button class="light" data-del-step="' + i + '">Remove</button>' +
        '<br><span class="small">reads from</span> ' + rd + '<br><span class="small">writes to</span> ' + wr + '</div>';
    }).join('') || '<p class="small">No steps yet. Pick a tool below, or find a route in step 1.</p>';
    preview(); result(); exportsOut();
  }

  function preview() {
    var p = lpParse(model.id, LPCheck.toText(model, TOOLS)), box = $('preview');
    box.innerHTML = p.order.length ? lpPipeSvg(p, model.label || model.id) : '<p class="small">The pipe is drawn here as soon as it has a data store or a step.</p>';
    var svg = box.querySelector('svg'); if (svg) svg.style.maxWidth = svg.getAttribute('width') + 'px';
  }

  function result() {
    var tools = toolsForCheck(), rows = LPCheck.check(model, tools), html = '';
    if (!rows.length) html = '<p class="small">Nothing to check yet: a step needs a tool and at least one data store it reads or writes.</p>';
    else {
      var n = { fits: 0, 'does not fit': 0, unknown: 0 }; rows.forEach(function (r) { n[r.verdict]++; });
      var sl = {}; model.stores.forEach(function (s) { sl[s.id] = s.label; });
      html = '<p>' + n.fits + ' fit, ' + n['does not fit'] + ' do not fit, ' + n.unknown + ' unknown.</p><table><tr><th>Step</th><th></th><th>Data store</th><th>Tools</th><th>Verdict</th></tr>' +
        rows.map(function (r) {
          var c = r.verdict === 'fits' ? 'v-fits' : r.verdict === 'unknown' ? 'v-unknown' : 'v-no';
          return '<tr><td>' + esc(r.step) + '</td><td>' + (r.direction === 'reads' ? 'reads from' : 'writes to') + '</td><td>' + esc(sl[r.store] || r.store) + '</td><td>' + esc(r.tools.join(', ')) +
            '</td><td><span class="v ' + c + '">' + r.verdict + '</span>' + (r.shared.length ? ' ' + esc(r.shared.map(fl).join(', ')) : '') + '</td></tr>';
        }).join('') + '</table>';
    }
    $('result').innerHTML = html;
    // tools without known formats: let the visitor tick what they read and write
    var open = [], seen = {};
    model.steps.forEach(function (st) { st.tools.forEach(function (t) { if (TOOLS[t] && !seen[t] && !TOOLS[t].reads.length && !TOOLS[t].writes.length) { seen[t] = 1; open.push(t); } }); });
    $('proposals').innerHTML = open.length ? '<h3>Tools without known file formats</h3><p class="small">Tick what you know; the check above uses it at once, and step 5 turns it into a proposal for the registry.</p>' +
      open.map(function (t) {
        var p = proposals[t] || { reads: [], writes: [] };
        return '<div class="row"><strong>' + esc(toolName(t)) + '</strong><br><span class="small">reads</span> ' + chips(allFormats(), p.reads, 'data-pr="' + t + ':reads"') +
          '<br><span class="small">writes</span> ' + chips(allFormats(), p.writes, 'data-pr="' + t + ':writes"') + '</div>';
      }).join('') : '';
  }

  function exportsOut() {
    var text = LPCheck.toText(model, TOOLS), csv = LPCheck.toFormatsCsv(model), tf = ['tool,direction,format,label'];
    Object.keys(proposals).forEach(function (t) { ['reads', 'writes'].forEach(function (d) { (proposals[t][d] || []).forEach(function (f) { tf.push([t, d, f, fl(f)].join(',')); }); }); });
    $('txt').value = text; $('csv').value = csv; $('tf').value = tf.length > 1 ? tf.join('\n') + '\n' : '';
    var id = model.id || 'my_pipe', url = REPO + '/new/master/docs/pipes_txt?filename=' + encodeURIComponent(id + '.txt') + '&value=' + encodeURIComponent(text);
    $('pr').href = url.length < 7000 ? url : REPO + '/new/master/docs/pipes_txt?filename=' + encodeURIComponent(id + '.txt');
    $('pr').title = url.length < 7000 ? '' : 'The text is long: copy it from the box and paste it on GitHub.';
    var body = 'Pipe `' + id + '`, formats of the stores:\n\n```\n' + csv + '```\n\nFormats of tools:\n\n```\n' + $('tf').value + '```\n';
    $('is').href = REPO + '/issues/new?title=' + encodeURIComponent('Playground: pipe ' + id) + '&body=' + encodeURIComponent(body);
  }

  function load(m) { model = JSON.parse(JSON.stringify(m)); proposals = {}; $('routes').innerHTML = ''; render(); }

  document.addEventListener('click', function (e) {
    var t = e.target, v;
    if (t.classList && t.classList.contains('chip') && t.getAttribute('data-f')) {
      var f = t.getAttribute('data-f'), sf = t.getAttribute('data-sf'), pr = t.getAttribute('data-pr');
      if (sf !== null) { toggle(model.stores[+sf].formats, f); render(); return; }
      if (pr) { var parts = pr.split(':'); proposals[parts[0]] = proposals[parts[0]] || { reads: [], writes: [] }; toggle(proposals[parts[0]][parts[1]], f); render(); return; }
    }
    if ((v = t.getAttribute && t.getAttribute('data-del-store')) !== null && v !== undefined) { var s = model.stores.splice(+v, 1)[0]; model.steps.forEach(function (st) { st.reads = st.reads.filter(function (x) { return x !== s.id; }); st.writes = st.writes.filter(function (x) { return x !== s.id; }); }); render(); return; }
    if ((v = t.getAttribute && t.getAttribute('data-del-step')) !== null && v !== undefined) { model.steps.splice(+v, 1); render(); return; }
    if ((v = t.getAttribute && t.getAttribute('data-del-tool'))) { var q = v.split(':'); var st2 = model.steps[+q[0]]; st2.tools = st2.tools.filter(function (x) { return x !== q[1]; }); render(); return; }
    if (t.getAttribute && t.getAttribute('data-use-route') !== null) { var i = +t.getAttribute('data-use-route'); model = LPCheck.fromRoute(ROUTES[i], toolsForCheck(), FORMATS, model.id); proposals = {}; render(); return; }
  });
  document.addEventListener('change', function (e) {
    var t = e.target, v;
    if ((v = t.getAttribute('data-store-label')) !== null) { model.stores[+v].label = t.value; render(); return; }
    if ((v = t.getAttribute('data-rd'))) { var a = v.split(':'); toggle(model.steps[+a[0]].reads, a[1]); render(); return; }
    if ((v = t.getAttribute('data-wr'))) { var b = v.split(':'); toggle(model.steps[+b[0]].writes, b[1]); render(); return; }
    if ((v = t.getAttribute('data-add-tool')) !== null) { var id = parseToolInput(t.value); if (id && model.steps[+v].tools.indexOf(id) < 0) { model.steps[+v].tools.push(id); render(); } return; }
    if (t.id === 'pid') { model.id = t.value.replace(/[^\w-]/g, '_') || 'my_pipe'; render(); }
    if (t.id === 'ptitle') { model.label = t.value; exportsOut(); }
    if (t.id === 'example') { if (t.value) load(D.pipes[t.value]); }
  });

  var ROUTES = [];
  $('empty').onclick = function () { load({ id: 'my_pipe', label: 'My pipe', stores: [], steps: [] }); $('example').value = ''; };
  $('addStore').onclick = function () { model.stores.push({ id: nextId('data', model.stores), label: 'Data ' + (model.stores.length + 1), formats: [] }); render(); };
  $('addStep').onclick = function () {
    var id = parseToolInput($('toolq').value); if (!id) { $('toolinfo').textContent = 'Pick a tool from the list (its name ends in [id]).'; return; }
    model.steps.push({ id: nextId('step', model.steps), label: toolName(id), tools: [id], reads: [], writes: [] });
    $('toolq').value = ''; $('toolinfo').textContent = ''; render();
  };
  $('toolq').oninput = function () { var id = parseToolInput(this.value); $('toolinfo').textContent = id ? TOOLS[id].desc : ''; };
  $('addFormat').onclick = function () {
    var l = $('nfl').value.trim(), q = $('nfq').value.trim().toUpperCase();
    if (!l || !/^Q\d+$/.test(q)) { alert('A name and a Wikidata item such as Q935809 are needed.'); return; }
    FORMATS['http://www.wikidata.org/entity/' + q] = l; $('nfl').value = ''; $('nfq').value = ''; render(); fillFromTo();
  };
  $('find').onclick = function () {
    var from = $('from').value, to = $('to').value;
    ROUTES = LPCheck.routes(toolsForCheck(), [from], [to], 4, 10);
    $('routes').innerHTML = ROUTES.length ? ROUTES.map(function (c, i) {
      return '<div class="row">' + esc(fl(c[0].from)) + c.map(function (s) { return ' &rarr; <span class="chip tool">' + esc(toolName(s.tool)) + '</span> &rarr; ' + esc(fl(s.to)); }).join('') +
        ' <button class="light" data-use-route="' + i + '">Use this route</button></div>';
    }).join('') : '<p class="small">No route in up to four steps. Most tools do not know their file formats yet; tick them in step 4 of a pipe and propose them.</p>';
  };
  function fillFromTo() {
    var opts = used().map(function (f) { return '<option value="' + esc(f) + '">' + esc(fl(f)) + '</option>'; }).join('');
    var f = $('from').value, t = $('to').value; $('from').innerHTML = opts; $('to').innerHTML = opts; if (f) $('from').value = f; if (t) $('to').value = t;
  }
  $('dlsvgp').onclick = function () {
    var svg = $('preview').querySelector('svg'); if (!svg) return; var c = svg.cloneNode(true); c.removeAttribute('style');
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([c.outerHTML], { type: 'image/svg+xml' })); a.download = model.id + '.svg'; document.body.appendChild(a); a.click(); a.remove();
  };
  $('dl').onclick = function () {
    function save(name, text) { var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); }
    save(model.id + '.txt', $('txt').value); setTimeout(function () { save(model.id + '.formats.csv', $('csv').value); }, 300);
    if ($('tf').value) setTimeout(function () { save('tool_formats_proposal.csv', $('tf').value); }, 600);
  };

  // start
  $('toollist').innerHTML = Object.keys(TOOLS).sort(function (a, b) { return TOOLS[a].name.toLowerCase() < TOOLS[b].name.toLowerCase() ? -1 : 1; })
    .map(function (id) { return '<option value="' + esc(TOOLS[id].name + ' [' + id + ']') + '">' + esc(TOOLS[id].desc) + '</option>'; }).join('');
  var withSteps = Object.keys(D.pipes).filter(function (k) { return D.pipes[k].steps.length; });
  $('example').innerHTML = '<option value="">(choose)</option>' + withSteps.map(function (k) { return '<option value="' + esc(k) + '">' + esc(D.pipes[k].label) + '</option>'; }).join('');
  var nf = Object.keys(TOOLS).filter(function (t) { return TOOLS[t].reads.length || TOOLS[t].writes.length; }).length;
  $('nfmt').textContent = nf + ' of ' + Object.keys(TOOLS).length + ' tools';
  fillFromTo();
  $('example').value = 'alligator'; load(D.pipes.alligator);
})();
