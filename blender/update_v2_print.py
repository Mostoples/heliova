"""Update poster + brochure copy for the v2 parabolic-trough design."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
miss = []


def apply(path, pairs):
    s = open(path, encoding='utf8').read()
    for a, b in pairs:
        if a not in s:
            miss.append(os.path.basename(path) + ': ' + a[:60])
        s = s.replace(a, b)
    open(path, 'w', encoding='utf8').write(s)


COMMON = [
    ('48 V DC + CAN data; auto-discovery &lt; 3 s.', '48 V DC + CAN data; auto-discovery &lt; 3 s.'),
]
apply(os.path.join(ROOT, 'print', 'poster.html'), [
    ('<h3>A power plant in a hexagon.</h3>', '<h3>A power plant in a trough.</h3>'),
    ('<img src="portrait.jpg" alt="" style="object-position:50% 30%">', '<img src="v2_portrait.jpg" alt="" style="object-position:50% 45%">'),
    ('Heliova shrinks concentrated solar power into a smart pod that <b>tracks the sun</b>, <b>concentrates light ~200×</b>, co-generates <b>electricity + heat</b>, stores both and <b>snaps</b> to its neighbours.',
     'Heliova shrinks concentrated solar power into smart <b>parabolic-trough modules</b> that <b>track the sun</b>, <b>focus light ~32×</b> on a receiver line, co-generate <b>electricity + heat</b> and <b>couple</b> end-to-end.'),
    ('<b><i>⬡</i>Plug-and-play CSP</b><span>CSP designed as a hexagonal module: magnetic pogo connectors on six sides carry 48 V DC + CAN data; auto-discovery &lt; 3 s.</span>',
     '<b><i>⇄</i>Plug-and-play CSP</b><span>Trough modules slide onto rails; quick couplers join fluid, 48 V DC and CAN data; auto-discovery &lt; 3 s.</span>'),
    ('CPV-T hybrid receiver delivers electricity <i>and</i> 80–95 °C heat, stored in a LiFePO₄ battery + PCM tank.',
     'CPV-T receiver tube delivers electricity <i>and</i> 80–110 °C heat, stored in the Heliova Core (LiFePO₄ + PCM).'),
    ('Sky-camera vision + SPA ephemeris close the loop to ±0.1° and nowcast clouds 10 min ahead.',
     'Single-axis drive; sky-camera vision + SPA ephemeris close the loop to ±0.1° and nowcast clouds 10 min ahead.'),
    ('1 → 7 → 19 → 37 pods, tracking in sync — communities buy capacity one pod at a time.',
     '1 → 8 → 48 modules, tracking in sync — communities buy capacity one module at a time.'),
    ('<div><i>01</i><span><b>CPV-T receiver</b>cell + coolant loop</span></div>', '<div><i>01</i><span><b>CPV-T receiver tube</b>evacuated glass</span></div>'),
    ('<div><i>02</i><span><b>48-facet mirror</b>Ø 1.2 m dish</span></div>', '<div><i>02</i><span><b>Curved mirrors</b>8 panels, f 0.35 m</span></div>'),
    ('<div><i>03</i><span><b>Dual-axis tracker</b>±0.1° closed loop</span></div>', '<div><i>03</i><span><b>Ribs + torque tube</b>rigid truss</span></div>'),
    ('<div><i>04</i><span><b>AIoT sky node</b>fisheye + LoRa</span></div>', '<div><i>04</i><span><b>Single-axis drive</b>±0.1° closed loop</span></div>'),
    ('<div><i>05</i><span><b>Edge AI board</b>ESP32-S3</span></div>', '<div><i>05</i><span><b>Quick couplers</b>fluid · DC · CAN</span></div>'),
    ('<div><i>06</i><span><b>PCM heat tank</b>3 kWh<sub>th</sub></span></div>', '<div><i>06</i><span><b>Heliova Core</b>sky cam + edge AI</span></div>'),
    ('<div><i>07</i><span><b>LiFePO₄ battery</b>2.4 kWh</span></div>', '<div><i>07</i><span><b>Core storage</b>5 kWh + 10 kWh<sub>th</sub></span></div>'),
    ('<div><i>08</i><span><b>Hex connectors</b>48 V + CAN</span></div>', '<div><i>08</i><span><b>Plug rails</b>row bus</span></div>'),
    ('<img src="explode.jpg" alt="">', '<img src="v2_explode.jpg" alt="">'),
    ('<img src="focus.jpg" alt="">', '<img src="v2_tube.jpg" alt="">'),
    ('<p>Sky camera + solar-position algorithm steer the dual-axis tracker.</p>', '<p>Sky camera + solar-position model steer the single-axis drive.</p>'),
    ('<p>48 facets focus parallel rays onto an 8.4 cm aperture (~200 suns).</p>', '<p>Curved mirrors focus parallel rays onto a 42 mm receiver line (~32×).</p>'),
    ('<p>CPV-T makes DC power; coolant charges the PCM heat tank.</p>', '<p>CPV-T makes DC power; coolant charges the Core’s PCM tank.</p>'),
    ('<p>Pods share energy on the hex bus; AI forecasts clouds.</p>', '<p>Modules share energy on the row bus; AI forecasts clouds.</p>'),
    ('<img src="plug.jpg" alt="" style="object-position:50% 55%">', '<img src="v2_plug.jpg" alt="" style="object-position:50% 55%">'),
    ('<div><b>1</b><span>pod · 1.2 kWh/d</span></div>\n      <div><b>7</b><span>pods · 8.4 kWh/d</span></div>\n      <div><b>19</b><span>pods · 22.8 kWh/d</span></div>\n      <div><b>37</b><span>pods · 44.4 kWh/d</span></div>',
     '<div><b>1</b><span>module · 2.4 kWh/d</span></div>\n      <div><b>8</b><span>modules · 19 kWh/d</span></div>\n      <div><b>16</b><span>modules · 38 kWh/d</span></div>\n      <div><b>48</b><span>modules · 115 kWh/d</span></div>'),
    ('<p class="fine">Electric yield at 4.8 peak-sun-hours, 250 W<sub>e</sub> target per pod; heat ≈ 1.8× electric.</p>',
     '<p class="fine">Electric yield at 4.8 peak-sun-hours, 500 W<sub>e</sub> target per module; heat ≈ 2.6× electric.</p>'),
    ('<div><dt>Aperture</dt><dd>Ø 1.20 m · 1.13 m²</dd></div>', '<div><dt>Aperture</dt><dd>2.4 × 1.4 m · 3.36 m²</dd></div>'),
    ('<div><dt>Concentration</dt><dd>~200 suns</dd></div>', '<div><dt>Concentration</dt><dd>~32× line focus</dd></div>'),
    ('<div><dt>Electrical*</dt><dd>250 W<sub>e</sub></dd></div>', '<div><dt>Electrical*</dt><dd>500 W<sub>e</sub></dd></div>'),
    ('<div><dt>Thermal*</dt><dd>450 W<sub>th</sub> · 80–95 °C</dd></div>', '<div><dt>Thermal*</dt><dd>1.3 kW<sub>th</sub> · 80–110 °C</dd></div>'),
    ('<div><dt>Tracking</dt><dd>dual-axis · ±0.1°</dd></div>', '<div><dt>Tracking</dt><dd>single-axis · ±0.1°</dd></div>'),
    ('<div><dt>Storage</dt><dd>2.4 kWh + 3 kWh<sub>th</sub></dd></div>', '<div><dt>Storage (Core)</dt><dd>5 kWh + 10 kWh<sub>th</sub></dd></div>'),
    ('<div><dt>Target cost</dt><dd>≈ Rp 6.5 jt / pod</dd></div>', '<div><dt>Target cost</dt><dd>≈ Rp 9 jt / module</dd></div>'),
    ('<p><b>≈ 0.55 t CO₂</b> avoided per pod per year vs diesel + firewood (estimate).</p>', '<p><b>≈ 1.2 t CO₂</b> avoided per module per year vs diesel + firewood (estimate).</p>'),
    ('<tr><td>Scale</td><td>W – MW</td><td>&gt; 50 MW</td><td class="hl">250 W → MW</td></tr>', '<tr><td>Scale</td><td>W – MW</td><td>&gt; 50 MW</td><td class="hl">500 W → MW</td></tr>'),
    ('<tr><td>Intelligence</td><td>Logs</td><td>SCADA</td><td class="hl">Edge AI / pod</td></tr>', '<tr><td>Intelligence</td><td>Logs</td><td>SCADA</td><td class="hl">Edge AI / row</td></tr>'),
    ('<img src="app_overview_en.png" alt="">', '<img src="app_overview_en.png" alt="">'),
])

apply(os.path.join(ROOT, 'print', 'brochure.html'), [
    ('<h2>Pod at <span class="grad-text">a glance.</span></h2>', '<h2>Module at <span class="grad-text">a glance.</span></h2>'),
    ('<div><dt>Aperture</dt><dd>Ø 1.20 m · 1.13 m²</dd></div>', '<div><dt>Aperture</dt><dd>2.4 × 1.4 m · 3.36 m²</dd></div>'),
    ('<div><dt>Concentrator</dt><dd>48 facets · f/D 0.375</dd></div>', '<div><dt>Concentrator</dt><dd>parabolic trough · f 0.35 m</dd></div>'),
    ('<div><dt>Concentration</dt><dd>~200 suns</dd></div>', '<div><dt>Concentration</dt><dd>~32× line focus</dd></div>'),
    ('<div><dt>Electrical*</dt><dd>250 W<sub>e</sub></dd></div>', '<div><dt>Electrical*</dt><dd>500 W<sub>e</sub></dd></div>'),
    ('<div><dt>Thermal*</dt><dd>450 W<sub>th</sub> · 80–95 °C</dd></div>', '<div><dt>Thermal*</dt><dd>1.3 kW<sub>th</sub> · 80–110 °C</dd></div>'),
    ('<div><dt>Tracking</dt><dd>dual-axis · ±0.1°</dd></div>', '<div><dt>Tracking</dt><dd>single-axis · ±0.1°</dd></div>'),
    ('<div><dt>Storage</dt><dd>2.4 kWh + 3 kWh<sub>th</sub></dd></div>', '<div><dt>Core storage</dt><dd>5 kWh + 10 kWh<sub>th</sub></dd></div>'),
    ('<div><dt>Footprint</dt><dd>hex 1.39 m · H 1.6 m</dd></div>', '<div><dt>Footprint</dt><dd>2.9 × 1.4 m · H 1.95 m</dd></div>'),
    ('<div><dt>Target cost</dt><dd>≈ Rp 6.5 jt / pod</dd></div>', '<div><dt>Target cost</dt><dd>≈ Rp 9 jt / module</dd></div>'),
    ('<li>Place the pod on level ground or a flat roof.</li>', '<li>Lay the plug rails on level ground or a flat roof.</li>'),
    ('<li>Snap it to any neighbour — magnets align the six-side connectors.</li>', '<li>Slide the module onto the row — quick couplers seal fluid, DC and data.</li>'),
    ('<img class="pod" src="cutout.png" alt="">', '<img class="pod" src="v2_cutout.png" alt="">'),
    ('<h3 style="font-size:30px;letter-spacing:-.03em">A power plant that fits in a hexagon.</h3>', '<h3 style="font-size:30px;letter-spacing:-.03em">A power plant that snaps into a row.</h3>'),
    ('<div><b>Concentrate</b><span>48-facet dish, ~200 suns</span></div>', '<div><b>Concentrate</b><span>parabolic trough, ~32×</span></div>'),
    ('<div><b>Co-generate</b><span>CPV-T: power + 80 °C heat</span></div>', '<div><b>Co-generate</b><span>CPV-T: power + 100 °C heat</span></div>'),
    ('<div><b>Store</b><span>LiFePO₄ + PCM tank built in</span></div>', '<div><b>Store</b><span>Heliova Core: LiFePO₄ + PCM</span></div>'),
    ('<div><b>Snap &amp; scale</b><span>six magnetic connectors</span></div>', '<div><b>Couple &amp; scale</b><span>quick couplers + plug rails</span></div>'),
    ('<img src="cutex.png" alt="" style="object-fit:contain;padding:18px">', '<img src="v2_cutex.png" alt="" style="object-fit:contain;padding:18px">'),
    ('<div><i>01</i><span><b>CPV-T receiver</b>power + heat</span></div>', '<div><i>01</i><span><b>CPV-T receiver tube</b>power + heat</span></div>'),
    ('<div><i>02</i><span><b>48-facet mirror</b>Ø 1.2 m</span></div>', '<div><i>02</i><span><b>Curved mirrors</b>8 panels</span></div>'),
    ('<div><i>03</i><span><b>Dual-axis tracker</b>±0.1°</span></div>', '<div><i>03</i><span><b>Single-axis drive</b>±0.1°</span></div>'),
    ('<div><i>04</i><span><b>AIoT sky node</b>fisheye + LoRa</span></div>', '<div><i>04</i><span><b>Quick couplers</b>fluid · DC · CAN</span></div>'),
    ('<div><i>05</i><span><b>Edge AI board</b>ESP32-S3</span></div>', '<div><i>05</i><span><b>Heliova Core</b>sky cam + edge AI</span></div>'),
    ('<div><i>06</i><span><b>PCM + battery</b>3 + 2.4 kWh</span></div>', '<div><i>06</i><span><b>Core storage</b>5 + 10 kWh</span></div>'),
    ('<div><i>01</i><span><b>Track</b>Sky camera + SPA steer both axes.</span></div>', '<div><i>01</i><span><b>Track</b>Sky camera + SPA steer the single axis.</span></div>'),
    ('<div><i>02</i><span><b>Concentrate</b>Facets focus light on an 8.4 cm aperture.</span></div>', '<div><i>02</i><span><b>Concentrate</b>Mirrors focus light on a 42 mm receiver line.</span></div>'),
    ('<img src="array.jpg" alt="" style="object-position:50% 55%">', '<img src="v2_field.jpg" alt="" style="object-position:50% 55%">'),
    ('<div><b>1</b><span>1.2 kWh/d</span></div><div><b>7</b><span>8.4 kWh/d</span></div><div><b>19</b><span>22.8 kWh/d</span></div><div><b>37</b><span>44.4 kWh/d</span></div>',
     '<div><b>1</b><span>2.4 kWh/d</span></div><div><b>8</b><span>19 kWh/d</span></div><div><b>16</b><span>38 kWh/d</span></div><div><b>48</b><span>115 kWh/d</span></div>'),
    ('≈ 0.55 t CO₂ avoided / pod / year*', '≈ 1.2 t CO₂ avoided / module / year*'),
])
print('missing:', miss)
