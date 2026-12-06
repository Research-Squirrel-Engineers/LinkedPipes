/* Linked Pipes: the graphic of a pipe, in the layout of the pipe pages (data stores = rounded rectangles, steps = parallelograms).
   Same drawing as pipe_svg() in py/build_pipes.py; tests/test_playground.py compares the two.
   lpPipeSvg(pipe, label[, described]) -> SVG text.  pipe = result of lpParse(id, text) (pipetordf.js): {nodes, order, edges}.
   A step counts as linked to Wikidata (green) when a Wikidata item is named in its label or link; `described` (optional, an object
   {nodeId: true}) adds steps whose tool is in the registry. */
(function (root) {
  var PURPLE = '#3B1F4A', GOLD = '#B8862E', TEAL = '#0f766e', INK = '#2b2b2b', MUTED = '#6b6478';
  var FONTCSS = (typeof LP_FONT_CSS !== 'undefined') ? LP_FONT_CSS : '';   // fontface.js, generated
  var FONT = 'Fira Sans, Helvetica, Arial, sans-serif', NW = 150, NH = 96, GAPX = 34, GAPY = 70, PER_ROW = 8;

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#x27;'); }

  /* like Python's textwrap.wrap(label, width): break at spaces and after a hyphen inside a word, cut words that are longer than a line */
  function wrap(text, width) {
    var chunks = [];
    text.split(/\s+/).filter(Boolean).forEach(function (w) {
      var parts = w.split(/(?<=[A-Za-z]-)(?=[A-Za-z])/);
      parts.forEach(function (c, i) { chunks.push({ t: c, space: i === 0 }); });
    });
    var out = [], cur = '';
    chunks.forEach(function (c) {
      var t = c.t;
      while (t.length > width) {                              // a word longer than a line
        if (cur) { out.push(cur); cur = ''; }
        out.push(t.slice(0, width)); t = t.slice(width);
      }
      var joined = cur ? cur + (c.space ? ' ' : '') + t : t;
      if (joined.length <= width) cur = joined; else { out.push(cur); cur = t; }
    });
    if (cur) out.push(cur);
    return out;
  }
  function lines(label, width, maxn) {
    width = width || 17; maxn = maxn || 4;
    var out = wrap(label, width); if (!out.length) out = [label];
    return out.length > maxn ? out.slice(0, maxn - 1).concat([out[maxn - 1].slice(0, width - 1) + '…']) : out;
  }

  function shape(node, x, y, described) {
    var w = NW, h = NH, body;
    if (node.kind === 'store') {
      body = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="12" fill="#fff" stroke="' + PURPLE + '" stroke-width="2.6"/>';
    } else {
      var col = described ? TEAL : GOLD, s = 20;
      body = '<path d="M' + (x + s) + ',' + y + ' L' + (x + w) + ',' + y + ' L' + (x + w - s) + ',' + (y + h) + ' L' + x + ',' + (y + h) + ' z" fill="' +
        (described ? '#d6efe9' : '#f6ebcf') + '" stroke="' + col + '" stroke-width="2.6" stroke-linejoin="round"/>';
    }
    var ls = lines(node.label), y0 = y + h / 2 - (ls.length - 1) * 8 + 4;
    var txt = ls.map(function (t, i) {
      return '<text x="' + (x + w / 2) + '" y="' + (y0 + i * 16) + '" text-anchor="middle" font-size="13" font-family="' + FONT + '" fill="' + INK + '">' + esc(t) + '</text>';
    }).join('');
    return '<g>' + body + txt + '</g>';
  }

  function arrow(x1, y1, x2, y2) {
    return '<path d="M' + x1 + ',' + y1 + ' L' + x2 + ',' + y2 + '" stroke="' + MUTED + '" stroke-width="2.6" fill="none"/>' +
      '<path d="M' + x2 + ',' + y2 + ' L' + (x2 - 11) + ',' + (y2 - 6) + ' L' + (x2 - 11) + ',' + (y2 + 6) + ' z" fill="' + MUTED + '"/>';
  }

  function svg(p, label, described) {
    described = described || {};
    var pos = {}, n = p.order.length;
    p.order.forEach(function (nid, i) { pos[nid] = [30 + (i % PER_ROW) * (NW + GAPX), 20 + Math.floor(i / PER_ROW) * (NH + GAPY)]; });
    var rows = Math.floor((n - 1) / PER_ROW) + 1, W = 60 + Math.min(n, PER_ROW) * (NW + GAPX) - GAPX, H = 40 + rows * (NH + GAPY) - GAPY + 40, out = [];
    var consecutive = {};
    for (var i = 0; i + 1 < n; i++) consecutive[p.order[i] + '>' + p.order[i + 1]] = true;
    p.edges.forEach(function (e) {
      var a = pos[e[0]], b = pos[e[1]]; if (!a || !b) return;
      var xa = a[0], ya = a[1], xb = b[0], yb = b[1];
      if (ya === yb && xb > xa) out.push(arrow(xa + NW + 2, ya + NH / 2, xb - 3, yb + NH / 2));
      else if (yb > ya && consecutive[e[0] + '>' + e[1]]) {
        var my = ya + NH + GAPY / 2;
        out.push('<path d="M' + (xa + NW / 2) + ',' + (ya + NH) + ' L' + (xa + NW / 2) + ',' + my + ' L' + (xb + NW / 2) + ',' + my + ' L' + (xb + NW / 2) + ',' + (yb - 8) + '" stroke="' + MUTED + '" stroke-width="2.6" fill="none"/>' +
          '<path d="M' + (xb + NW / 2) + ',' + (yb - 2) + ' l-6,-11 l12,0 z" fill="' + MUTED + '"/>');
      } else {
        out.push('<path d="M' + (xa + NW / 2) + ',' + (ya + NH) + ' Q' + ((xa + xb) / 2 + NW / 2) + ',' + (Math.max(ya, yb) + NH + GAPY * 0.9) + ' ' + (xb + NW / 2) + ',' + (yb + NH + 2) + '" stroke="' + MUTED + '" stroke-width="2" stroke-dasharray="6 5" fill="none"/>');
      }
    });
    p.order.forEach(function (nid) {
      var nd = p.nodes[nid], isD = nd.kind === 'script' && (described[nid] || /Q\d+/.test(nd.url + ' ' + nd.label));
      out.push(shape(nd, pos[nid][0], pos[nid][1], isD));
    });
    var ly = H - 14;
    var legend = '<rect x="30" y="' + (ly - 12) + '" width="26" height="16" rx="4" fill="#fff" stroke="' + PURPLE + '" stroke-width="2"/><text x="64" y="' + ly + '" font-size="12.5" font-family="' + FONT + '" fill="' + INK + '">data store</text>' +
      '<path d="M154,' + (ly + 4) + ' L188,' + (ly + 4) + ' L182,' + (ly - 12) + ' L148,' + (ly - 12) + ' z" fill="#f6ebcf" stroke="' + GOLD + '" stroke-width="2"/><text x="196" y="' + ly + '" font-size="12.5" font-family="' + FONT + '" fill="' + INK + '">step with a tool</text>' +
      '<path d="M330,' + (ly + 4) + ' L364,' + (ly + 4) + ' L358,' + (ly - 12) + ' L324,' + (ly - 12) + ' z" fill="#d6efe9" stroke="' + TEAL + '" stroke-width="2"/><text x="372" y="' + ly + '" font-size="12.5" font-family="' + FONT + '" fill="' + INK + '">step with a tool linked to Wikidata</text>';
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="' + esc(label || p.id) + '"><style>' + FONTCSS + '</style><rect width="100%" height="100%" fill="#ffffff"/>' + out.join('') + legend + '</svg>';
  }

  root.lpPipeSvg = svg;
  if (typeof module !== 'undefined' && module.exports) module.exports = { lpPipeSvg: svg, lines: lines };
})(typeof window !== 'undefined' ? window : this);
