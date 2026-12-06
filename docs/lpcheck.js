/* Linked Pipes: file-format check, from-to search and export of a pipe, in the browser or in node.
   The same rules as py/lp_formats.py and py/lp_route.py (tests/test_playground.py compares them).

   model = { id, label, stores: [{id, label, formats: [formatIri]}], steps: [{id, label, tools: [toolId], reads: [storeId], writes: [storeId]}] }
   tools = { toolId: {name, reads: [formatIri], writes: [formatIri]} }

   A step fits a data store when its tools (all of them together) can read, respectively write, at least one of the formats of the store.
   Verdicts: 'fits' | 'does not fit' | 'unknown' (the store or the tools have no file format yet). Steps without a registry tool are not checked. */
(function (root) {
  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }

  function check(model, tools) {
    var rows = [], stores = {};
    model.stores.forEach(function (s) { stores[s.id] = s; });
    model.steps.forEach(function (step) {
      var known = step.tools.filter(function (t) { return tools[t]; });
      if (!known.length) return;
      [['reads', 'reads'], ['writes', 'writes']].forEach(function (d) {
        var dir = d[0];
        step[dir].forEach(function (sid) {
          var s = stores[sid]; if (!s) return;
          var fmts = uniq([].concat.apply([], known.map(function (t) { return tools[t][dir]; })));
          var shared = (s.formats || []).filter(function (f) { return fmts.indexOf(f) >= 0; });
          var verdict = !(s.formats || []).length || !fmts.length ? 'unknown' : shared.length ? 'fits' : 'does not fit';
          rows.push({ step: step.id, direction: dir, store: sid, tools: known.map(function (t) { return tools[t].name; }).sort(), verdict: verdict, shared: shared.sort() });
        });
      });
    });
    return rows;
  }

  /* chains [{tool, from, to}] from any format of src to any format of dst, shortest first, no format twice on a route */
  function routes(tools, src, dst, maxSteps, limit) {
    maxSteps = maxSteps || 4; limit = limit || 20;
    var ids = Object.keys(tools).sort(), found = [], queue = src.slice().sort().map(function (f) { return { fmt: f, seen: [f], chain: [] }; });
    while (queue.length && found.length < limit) {
      var q = queue.shift();
      if (q.chain.length && dst.indexOf(q.fmt) >= 0) { found.push(q.chain); continue; }
      if (q.chain.length >= maxSteps) continue;
      for (var i = 0; i < ids.length; i++) {
        var t = tools[ids[i]];
        if (t.reads.indexOf(q.fmt) < 0) continue;
        for (var j = 0; j < t.writes.length; j++) {
          var out = t.writes[j];
          if (q.seen.indexOf(out) < 0) queue.push({ fmt: out, seen: q.seen.concat([out]), chain: q.chain.concat([{ tool: ids[i], from: q.fmt, to: out }]) });
        }
      }
    }
    return found;
  }

  /* a model from a route: one data store per format, one step per tool */
  function fromRoute(chain, tools, labels, id) {
    var model = { id: id || 'my_pipe', label: 'My pipe', stores: [], steps: [] };
    function store(f) {
      var i = model.stores.map(function (s) { return s.formats[0]; }).indexOf(f);
      if (i >= 0) return model.stores[i].id;
      var sid = 'data' + (model.stores.length + 1);
      model.stores.push({ id: sid, label: labels[f] || f, formats: [f] }); return sid;
    }
    chain.forEach(function (c, n) {
      var a = store(c.from), b = store(c.to);
      model.steps.push({ id: 'step' + (n + 1), label: tools[c.tool].name, tools: [c.tool], reads: [a], writes: [b] });
    });
    return model;
  }

  function clean(s) { return String(s).replace(/[\r\n|>]+/g, ' ').trim(); }

  /* flowchart.js text of docs/pipes_txt/<id>.txt; a tool is named by its registry id, which py/lp_pipes.py matches */
  function toText(model, tools) {
    var out = [];
    if (model.label) out.push('# title: ' + clean(model.label));
    model.stores.forEach(function (s) { out.push(s.id + '=>subroutine: ' + clean(s.label || s.id) + '|data'); });
    model.steps.forEach(function (st) {
      var names = st.tools.map(function (t) { return tools[t] ? tools[t].name : t; }).join(', ');
      var ids = st.tools.map(function (t) { return 'tool:' + t; }).join(' ');
      out.push(st.id + '=>inputoutput: ' + clean(st.tools.length ? names + ' (' + ids + ')' : (st.label || st.id)) + '|tool');
    });
    out.push('');
    model.steps.forEach(function (st) {
      st.reads.forEach(function (s) { out.push(s + '->' + st.id); });
      st.writes.forEach(function (s) { out.push(st.id + '->' + s); });
    });
    return out.join('\n') + '\n';
  }

  function toFormatsCsv(model) {
    var rows = ['store,format'];
    model.stores.forEach(function (s) { (s.formats || []).forEach(function (f) { rows.push(s.id + ',' + f); }); });
    return rows.join('\n') + '\n';
  }

  var api = { check: check, routes: routes, fromRoute: fromRoute, toText: toText, toFormatsCsv: toFormatsCsv };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.LPCheck = api;
})(typeof window !== 'undefined' ? window : this);
