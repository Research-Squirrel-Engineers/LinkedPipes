/* Linked Pipes: PNG download of graphics. <button class="png" data-name="x.png" data-svg="../svg/x.svg"> takes an SVG file,
   <button class="png" data-name="x.png" data-from="#canvas"> the first inline <svg> inside that element. The SVG is drawn on a canvas at
   twice its size on a white ground and saved as PNG. Works on the published site (same origin). */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('button.png'); if (!b) return;
  var src = b.getAttribute('data-svg'), from = b.getAttribute('data-from'), url, revoke = false;
  if (from) {
    var svg = document.querySelector(from + ' svg'); if (!svg) return;
    var clone = svg.cloneNode(true), vb = (svg.getAttribute('viewBox') || '').split(/\s+/).map(Number);
    if (vb.length === 4) { clone.setAttribute('width', vb[2]); clone.setAttribute('height', vb[3]); }
    clone.removeAttribute('style');
    url = URL.createObjectURL(new Blob([clone.outerHTML], { type: 'image/svg+xml;charset=utf-8' })); revoke = true;
  } else url = src;
  var img = new Image();
  img.onload = function () {
    var k = 2, w = img.naturalWidth || 1200, h = img.naturalHeight || 600, c = document.createElement('canvas');
    c.width = w * k; c.height = h * k;
    var x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0, c.width, c.height);
    if (revoke) URL.revokeObjectURL(url);
    c.toBlob(function (blob) {
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = b.getAttribute('data-name') || 'pipe.png';
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    }, 'image/png');
  };
  img.onerror = function () { alert('The PNG could not be made here; please use the SVG.'); };
  img.src = url;
});

/* Fullscreen: <button class="fs" data-target="#box"> shows the element in fullscreen and back */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('button.fs'); if (!b) return;
  var el = document.querySelector(b.getAttribute('data-target')); if (!el) return;
  if (document.fullscreenElement) document.exitFullscreen(); else if (el.requestFullscreen) el.requestFullscreen();
  else alert('Fullscreen is not available in this browser.');
});
