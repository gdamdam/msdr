# ruff: noqa: E501 -- embedded JavaScript source lines
"""discover-map.js Remote ID tooltip: over-the-air strings must reach Leaflet
(which parses a tooltip string as HTML) escaped."""
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.ui._node_env import node_env

SOURCE = Path(__file__).resolve().parents[2] / "msdr/ui/components/discover-map.js"


@pytest.mark.skipif(shutil.which("node") is None, reason="node unavailable")
def test_remote_id_tooltip_escapes_row_strings():
    script = r"""
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const source = fs.readFileSync(process.argv[1], 'utf8')
 .replace(/^import .*;\n/gm, '').replace('export class DiscoverMap', 'class DiscoverMap');
let tooltip;
const chain = { bindTooltip(c) { tooltip = c; return chain; }, on() { return chain; }, addTo() { return chain; } };
const L = { divIcon: () => ({}), marker: () => chain };
const DiscoverMap = vm.runInNewContext(source + '\nDiscoverMap', {
  LitElement: class {}, customElements: { define() {} }, L, trackSegments: () => [],
  document: { createElement: () => ({}) }, localStorage: { getItem: () => null },
});
const view = Object.create(DiscoverMap.prototype);
Object.defineProperty(view, 'rows', { value: [{ id: 'a', layer: 'remoteid', posKind: 'drone',
  lat: 1, lon: 2, label: 'x', uasIdText: '<img src=x onerror=alert(1)>', transports: ['<b>'] }] });
Object.assign(view, { querySelector: () => ({}), _map: {}, _base: { remove() {} },
  _markers: { eachLayer() {}, clearLayers() {} }, _hideVehicleHover() {} });
view.updated();
assert.ok(!tooltip.includes('<img') && !tooltip.includes('<b>'));
assert.ok(tooltip.includes('<strong>&#60;img src=x onerror=alert(1)&#62;</strong> · drone'));
"""
    result = subprocess.run(
        ["node", "--input-type=module", "-e", script, str(SOURCE)],
        capture_output=True, text=True, env=node_env(),
    )
    assert result.returncode == 0, result.stderr
