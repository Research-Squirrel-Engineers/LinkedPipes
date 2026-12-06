var graphmap = {
    "julesverne": julesverne,
    "oghamcisp": oghamcisp,
    "oghamciic": oghamciic,
    "alligator": alligator,
    "alligator_legacy": alligator_legacy,
    "cuneiform_3d": cuneiform_3d,
    "samianresearch": samianresearch,
	"ciicrecogito": ciicrecogito
}

var chart;
window.onload = function() {
    var btn = document.getElementById("run"),
        cd = document.getElementById("code");

    (btn.onclick = function() {
        var code = cd.value;

        if (chart) {
            chart.clean();
        }

        chart = flowchart.parse(code);
        chart.drawSVG('canvas', {
            // 'x': 30,
            // 'y': 50,
            'line-width': 3,
            'maxWidth': 3, //ensures the flowcharts fits within a certian width
            'line-length': 50,
            'text-margin': 10,
            'font-size': 14,
            'font': 'normal',
            'font-family': 'Fira Sans',
            'font-weight': 'normal',
            'font-color': '#2b2b2b',
            'line-color': '#5a5470',
            'element-color': '#3B1F4A',
            'fill': 'white',
            'yes-text': 'yes',
            'no-text': 'no',
            'arrow-end': 'block',
            'scale': 1,
            'symbols': {
                'start': {
                    'font-color': 'red',
                    'element-color': 'green',
                    'fill': 'yellow'
                },
                'end': {
                    'class': 'end-element'
                }
            },
            'flowstate': {
                'data': {
                    'fill': '#ffffff',
                    'font-size': 12,
                    'font-color': 'black'
                },
                'datand': {
                    'fill': '#ece8e1',
                    'font-size': 12,
                    'font-color': 'black'
                },
                'tool': {
                    'fill': '#f6ebcf',
                    'font-size': 12,
                    'font-color': 'black',
                    'font-weight': 'bold'
                },
                'toolwd': {
                    'fill': '#d6efe9',
                    'font-size': 12,
                    'font-color': 'black',
                    'font-weight': 'bold'
                },
                'cond': {
                    'fill': '#b6d7a8',
                    'font-size': 10,
                    'font-color': 'black',
                    'font-weight': 'bold'
                }
            }
        });

        $('[id^=sub1]').click(function() {
            alert('info here');
        });
    })();

};

function downloadSVG() {
    console.log("download svg")
    var svg = document.getElementsByTagName("svg");
    var code = svg[0].outerHTML;
    console.log(code)
    saveTextAsFile(code, ".svg", "mydiagram")

}

function saveTextAsFile(tosave, fileext, filename) {
    var a = document.createElement('a');
    a.style = "display: none";
    var blob = new Blob([tosave], {
        type: 'text/plain'
    });
    var url = window.URL.createObjectURL(blob);
    var filename = filename + fileext;
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function() {
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    }, 1000);
}


$('#pipeselect').change(function() {
    $('#code').val(graphmap[$('#pipeselect').val()])
    console.log($('#pipeselect').val())
    console.log(graphmap[$('#pipeselect').val()])
    if (chart) {
        chart.clean();
    }
    chart = flowchart.parse(graphmap[$('#pipeselect').val()]);
    chart.drawSVG('canvas', {
        // 'x': 30,
        // 'y': 50,
        'line-width': 3,
        'maxWidth': 3, //ensures the flowcharts fits within a certian width
        'line-length': 50,
        'text-margin': 10,
        'font-size': 14,
        'font': 'normal',
        'font-family': 'Fira Sans',
        'font-weight': 'normal',
        'font-color': 'black',
        'line-color': 'black',
        'element-color': 'black',
        'fill': 'white',
        'yes-text': 'yes',
        'no-text': 'no',
        'arrow-end': 'block',
        'scale': 1,
        'symbols': {
            'start': {
                'font-color': 'red',
                'element-color': 'green',
                'fill': 'yellow'
            },
            'end': {
                'class': 'end-element'
            }
        },
        'flowstate': {
            'data': {
                'fill': '#ffffff',
                'font-size': 12,
                'font-color': 'black'
            },
            'tool': {
                'fill': '#f6ebcf',
                'font-size': 12,
                'font-color': 'black',
                'font-weight': 'bold'
            },
            'toolwd': {
                'fill': '#d6efe9',
                'font-size': 12,
                'font-color': 'black',
                'font-weight': 'bold'
            },
            'cond': {
                'fill': '#b6d7a8',
                'font-size': 10,
                'font-color': 'black',
                'font-weight': 'bold'
            }
        }
    });
});

// Link the selected pipe to its page, its URI and its RDF (generated by py/build_pipes.py)
var pipeIds = {"julesverne": "julesverne", "oghamcisp": "oghamcisp", "oghamciic": "oghamciic", "alligator": "alligator",
    "alligator_legacy": "alligator_legacy", "samianresearch": "samianresearch", "ciicrecogito": "ogham_recogito_qgis"};

function updatePipeLinks() {
    var id = pipeIds[$('#pipeselect').val()];
    if (!id) { $('#pipelinks').html(' <em>(no RDF page for this example yet)</em>'); return; }
    $('#pipelinks').html(' <a href="pipe/' + id + '.html">Pipe page</a> &middot; <a href="rdf/' + id + '.ttl">RDF (Turtle)</a> &middot; <a href="svg/' + id + '.svg">graphic (SVG)</a> &middot; URI <code>http://lod.linkedpipes.xyz/data/pipe/' + id + '</code>');
}
$('#pipeselect').change(updatePipeLinks);
$(updatePipeLinks);


// Pipe text -> RDF (Turtle) in the browser (pipetordf.js); same model as py/build_pipes.py
function updateRdf() {
    var id = ($('#pipeid').val() || 'custom').replace(/[^\w-]/g, '_');
    var meta = (typeof PIPE_META !== 'undefined' && PIPE_META[id]) || {};
    var label = $('#pipelabel').val() || meta.label || id;
    var r = lpPipeToTurtle(id, label, meta.description || '', $('#code').val());
    $('#rdfout').text(r.turtle);
    var s = r.summary, esc = function (x) { return $('<div>').text(x).html(); };
    $('#rdfsummary').html('<strong>URI</strong> <code>http://lod.linkedpipes.xyz/data/pipe/' + esc(id) + '</code><br>' +
        '<strong>Goes in:</strong> ' + (s.inputs.map(esc).join(', ') || '&ndash;') + '<br><strong>Comes out:</strong> ' + (s.outputs.map(esc).join(', ') || '&ndash;') +
        '<br>' + s.steps + ' steps, ' + s.stores + ' data stores, ' + r.triples + ' triples' +
        (r.warnings.length ? '<br><em>Notes: ' + r.warnings.map(esc).join('; ') + '</em>' : ''));
}
function setPipeFields() {
    var v = $('#pipeselect').val(), id = pipeIds[v] || v, meta = PIPE_META[id] || {};
    $('#pipeid').val(id); $('#pipelabel').val(meta.label || '');
}
$('#pipeselect').change(function () { setPipeFields(); setTimeout(updateRdf, 0); });
$('#run').on('click', updateRdf);
$('#pipeid, #pipelabel').on('input', updateRdf);
$('#dlttl').on('click', function () { saveTextAsFile($('#rdfout').text(), '.ttl', ($('#pipeid').val() || 'custom')); });
$('#cpttl').on('click', function () { navigator.clipboard && navigator.clipboard.writeText($('#rdfout').text()); });
$(function () { setPipeFields(); updateRdf(); });
