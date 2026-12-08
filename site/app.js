/* Dependency-free country tour. All values come from the local, attributed snapshot. */
const base = document.body.dataset.page === 'country' ? '../' : '';
const $ = (selector) => document.querySelector(selector);
const svg = (name, attrs = {}) => {
  const node = document.createElementNS('http://www.w3.org/2000/svg', name);
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
  return node;
};
const flag = (iso2) => [...iso2].map(c => String.fromCodePoint(c.charCodeAt(0) + 127397)).join('');
function flagIcon(iso2) {
  const img = document.createElement('img');
  img.src = `${base}flags/${iso2.toLowerCase()}.svg`;
  img.alt = '';
  img.loading = 'lazy';
  img.onerror = () => img.replaceWith(document.createTextNode(flag(iso2)));
  return img;
}
const num = (value, digits = 1) => Number(value).toLocaleString('en-US', { maximumFractionDigits: digits });
const sourceUrl = code => `https://data.worldbank.org/indicator/${encodeURIComponent(code)}`;
let db, geo, tourGeo;

async function init() {
  try {
    db = await (await fetch(`${base}data/countries.json`)).json();
    const page = document.body.dataset.page;
    if (page === 'home') initHome();
    if (page === 'country') await initCountry();
    if (page === 'explore') await initExplore();
  } catch (error) {
    const main = $('main');
    main.insertAdjacentHTML('afterbegin', '<p class="wrap">Data could not be loaded. Open this site through a web server or GitHub Pages.</p>');
    console.error(error);
  }
}

function initHome() {
  const regions = [...new Set(db.countries.map(c => c.region))].sort();
  const region = $('#region');
  regions.forEach(r => region.add(new Option(r, r)));
  const render = () => {
    const query = $('#search').value.trim().toLowerCase();
    const selected = region.value;
    const matches = db.countries.filter(c => (!selected || c.region === selected) &&
      (!query || c.name.toLowerCase().includes(query) || c.iso2.toLowerCase().includes(query) || c.iso3.toLowerCase().includes(query)));
    const list = $('#country-list');
    list.replaceChildren();
    for (const c of matches) {
      const a = document.createElement('a');
      a.className = 'country-card'; a.href = `countries/${c.iso3}.html`;
      const f = document.createElement('span'); f.className = 'flag'; f.append(flagIcon(c.iso2)); f.setAttribute('aria-hidden', 'true');
      const label = document.createElement('span'); label.textContent = c.name;
      const code = document.createElement('small'); code.textContent = `${c.iso2} · ${c.iso3}`;
      label.append(code); a.append(f, label); list.append(a);
    }
    $('#count').textContent = `${matches.length} of ${db.countries.length} places`;
  };
  $('#search').addEventListener('input', render); region.addEventListener('change', render); render();
}

async function getGeo() {
  if (!geo) geo = await (await fetch(`${base}data/world.geojson`)).json();
  return geo;
}
async function getTourGeo() {
  if (!tourGeo) tourGeo = await (await fetch(`${base}data/tour.geojson`)).json();
  return tourGeo;
}
function featureCode(feature) {
  const p = feature.properties || {};
  return [p.ADM0_A3, p.ISO_A3].find(code => db.countries.some(c => c.iso3 === code));
}
function rings(geometry) {
  if (!geometry) return [];
  if (geometry.type === 'Polygon') return geometry.coordinates;
  if (geometry.type === 'MultiPolygon') return geometry.coordinates.flat();
  return [];
}
function eqPath(feature, width, height) {
  return rings(feature.geometry).map(ring => ring.map(([lon, lat], i) =>
    `${i ? 'L' : 'M'}${((lon + 180) / 360 * width).toFixed(1)},${((90 - lat) / 180 * height).toFixed(1)}`).join('') + 'Z').join('');
}
function drawMap(target, selected, clickable = false) {
  target.replaceChildren();
  const width = Number(target.viewBox.baseVal.width), height = Number(target.viewBox.baseVal.height);
  target.append(svg('rect', { width, height, fill: '#e5efeb' }));
  for (const feature of geo.features) {
    const code = featureCode(feature);
    const path = svg('path', { d: eqPath(feature, width, height), fill: code === selected ? '#e59b76' : '#aecac0', stroke: '#e5efeb', 'stroke-width': 0.65 });
    if (code) {
      const name = db.countries.find(c => c.iso3 === code)?.name || code;
      const title = svg('title'); title.textContent = name; path.append(title);
      if (clickable) {
        path.setAttribute('tabindex', '0'); path.setAttribute('role', 'link');
        const open = () => { location.href = `countries/${code}.html`; };
        path.addEventListener('click', open);
        path.addEventListener('keydown', e => { if (e.key === 'Enter') open(); });
      }
    }
    target.append(path);
  }
}
function drawFocusedMap(target, country) {
  const feature = tourGeo.features.find(f => f.properties.iso3 === country.iso3);
  if (!feature) throw new Error(`Missing tour outline for ${country.iso3}`);
  const longitude = Number(feature.properties.lon);
  const latitude = Number(feature.properties.lat);
  const wrap = lon => lon - Math.round((lon - longitude) / 360) * 360;
  const geometry = feature.geometry.type === 'Polygon'
    ? { type: 'Polygon', coordinates: feature.geometry.coordinates.map(ring => ring.map(([lon, lat]) => [wrap(lon), lat])) }
    : { type: 'MultiPolygon', coordinates: feature.geometry.coordinates.map(polygon => polygon.map(ring => ring.map(([lon, lat]) => [wrap(lon), lat]))) };
  const map = L.map(target, { zoomControl: false, scrollWheelZoom: true, worldCopyJump: true, preferCanvas: true });
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  const outline = L.geoJSON({ ...feature, geometry }, {
    style: { color: '#a45336', weight: 3, fillColor: '#e99a72', fillOpacity: .22 },
  }).addTo(map);
  const bounds = outline.getBounds();
  const reset = () => map.fitBounds(bounds, { padding: [50, 50], maxZoom: 13, animate: false });
  reset();
  L.circleMarker([latitude, longitude], { radius: 4, color: '#fff', weight: 2, fillColor: '#123b48', fillOpacity: 1, interactive: false }).addTo(map);
  $('#zoom-in').addEventListener('click', () => map.zoomIn());
  $('#zoom-out').addEventListener('click', () => map.zoomOut());
  $('#zoom-reset').addEventListener('click', reset);
  new ResizeObserver(() => map.invalidateSize({ pan: false })).observe(target);
  return map;
}
function initGeoNamesLayer(country, map) {
  const places = L.layerGroup();
  L.control.layers(null, { 'GeoNames places': places }, { collapsed: false, position: 'topright' }).addTo(map);
  const credit = 'Places: <a href="https://www.geonames.org/">GeoNames</a> (CC BY 4.0)';
  const caption = $('#map-caption-note');
  const defaultCaption = caption.textContent;
  const center = tourGeo.features.find(feature => feature.properties.iso3 === country.iso3).properties.lon;
  const wrap = lon => lon - Math.round((lon - center) / 360) * 360;
  let loadPromise;
  const loadPlaces = () => {
    if (!loadPromise) loadPromise = fetch(`../data/geonames/${country.iso3}.geojson`)
      .then(response => {
        if (!response.ok) throw new Error(`GeoNames places: HTTP ${response.status}`);
        return response.json();
      })
      .then(data => {
        const markers = L.geoJSON(data, {
          pointToLayer: (feature, latlng) => L.circleMarker([latlng.lat, wrap(latlng.lng)], {
            radius: 5, color: '#fff', weight: 1.5, fillColor: '#166d80', fillOpacity: .9,
          }),
          onEachFeature: (feature, layer) => {
            const property = feature.properties;
            const popup = document.createElement('div');
            const name = document.createElement('strong'); name.textContent = property.name;
            const type = document.createElement('p'); type.textContent = `GeoNames place · ${property.feature_code}`;
            const source = document.createElement('a');
            source.href = `https://www.geonames.org/${Number(property.geonameid)}/`;
            source.target = '_blank'; source.rel = 'noopener noreferrer'; source.textContent = 'View GeoNames record';
            popup.append(name, type, source); layer.bindPopup(popup);
          },
        });
        places.addLayer(markers);
        if (map.hasLayer(places)) caption.textContent = `${data.features.length} selected GeoNames places · CC BY 4.0`;
      });
    return loadPromise;
  };
  map.on('overlayadd', event => {
    if (event.layer !== places) return;
    map.attributionControl.addAttribution(credit);
    caption.textContent = 'Loading GeoNames places…';
    loadPlaces().catch(error => { loadPromise = undefined; caption.textContent = 'GeoNames places unavailable'; console.error(error); });
  });
  map.on('overlayremove', event => {
    if (event.layer !== places) return;
    map.attributionControl.removeAttribution(credit);
    caption.textContent = defaultCaption;
  });
}
function initMapModes(country, map, healthsitesCountry) {
  const shell = $('.country-map-shell');
  const frame = $('#rustgis-map');
  const healthsitesFrame = $('#healthsites-map');
  const osmButton = $('#osm-view');
  const rustgisButton = $('#rustgis-view');
  const healthsitesButton = $('#healthsites-view');
  const external = $('#rustgis-external');
  const healthsitesExternal = $('#healthsites-external');
  const projectUrl = new URL(`../data/rustgis_projects/${country.iso3}.rgis`, location.href);
  const rustgisUrl = `https://web.rustgis.app/?project=${encodeURIComponent(projectUrl.href)}`;
  external.href = rustgisUrl;
  const healthsitesUrl = healthsitesCountry ? `https://healthsites.io/map?country=${encodeURIComponent(healthsitesCountry)}` : null;
  if (healthsitesUrl) {
    healthsitesButton.hidden = false;
    healthsitesExternal.href = healthsitesUrl;
  }
  const setMode = mode => {
    $('.country-tour').classList.toggle('healthsites-mode', mode === 'healthsites');
    shell.classList.toggle('rustgis-active', mode === 'rustgis');
    shell.classList.toggle('healthsites-active', mode === 'healthsites');
    frame.hidden = mode !== 'rustgis';
    healthsitesFrame.hidden = mode !== 'healthsites';
    external.hidden = mode !== 'rustgis';
    healthsitesExternal.hidden = mode !== 'healthsites';
    $('.rustgis-attribution').hidden = mode !== 'rustgis';
    $('.healthsites-attribution').hidden = mode !== 'healthsites';
    osmButton.setAttribute('aria-pressed', String(mode === 'osm'));
    rustgisButton.setAttribute('aria-pressed', String(mode === 'rustgis'));
    healthsitesButton.setAttribute('aria-pressed', String(mode === 'healthsites'));
    if (mode === 'osm') map.invalidateSize({ pan: false });
  };
  osmButton.addEventListener('click', () => {
    setMode('osm');
  });
  rustgisButton.addEventListener('click', () => {
    if (!frame.getAttribute('src')) frame.src = rustgisUrl;
    setMode('rustgis');
  });
  healthsitesButton.addEventListener('click', () => {
    if (!healthsitesUrl) return;
    if (!healthsitesFrame.getAttribute('src')) healthsitesFrame.src = healthsitesUrl;
    setMode('healthsites');
  });
}
function link(label, href) {
  const a = document.createElement('a'); a.textContent = `${label} ↗`; a.href = href; a.target = '_blank'; a.rel = 'noopener noreferrer'; return a;
}
function chart(target, series, highlight = null) {
  target.replaceChildren();
  if (!series.length) { const t = svg('text', { x: 24, y: 120 }); t.textContent = 'No observations available'; target.append(t); return; }
  const width = 720, height = 250, left = 60, right = 22, top = 18, bottom = 36;
  const years = series.map(p => p.year), vals = series.map(p => Number(p.value));
  const minY = Math.min(...vals), maxY = Math.max(...vals), span = maxY - minY || 1;
  const minX = Math.min(...years), maxX = Math.max(...years), yearSpan = maxX - minX || 1;
  const x = p => left + (p.year - minX) / yearSpan * (width - left - right);
  const y = p => height - bottom - (Number(p.value) - minY) / span * (height - top - bottom);
  for (let i = 0; i < 4; i++) {
    const yy = top + i * (height - top - bottom) / 3;
    target.append(svg('line', { x1: left, x2: width - right, y1: yy, y2: yy, stroke: '#dce6e3' }));
    const t = svg('text', { x: 4, y: yy + 4 }); t.textContent = num(maxY - i * span / 3); target.append(t);
  }
  const path = svg('path', { d: series.map((p, i) => `${i ? 'L' : 'M'}${x(p).toFixed(1)} ${y(p).toFixed(1)}`).join(' '), fill: 'none', stroke: '#177c80', 'stroke-width': 3 });
  target.append(path);
  if (highlight !== null) {
    const p = series[highlight];
    target.append(svg('circle', { cx: x(p), cy: y(p), r: 6, fill: '#e59b76', stroke: '#17303d' }));
  }
  for (const year of [minX, maxX]) { const t = svg('text', { x: left + (year - minX) / yearSpan * (width - left - right) - 16, y: height - 8 }); t.textContent = year; target.append(t); }
}
function latest(series) { return series.length ? series[series.length - 1] : null; }

async function initUnaids(country) {
  let manifest;
  try {
    const response = await fetch('../data/unaids_manifest.json');
    if (!response.ok) return;
    manifest = await response.json();
  } catch (error) { console.warn('UNAIDS manifest unavailable', error); return; }
  if (!manifest.countries[country.iso3]) return;
  let profile;
  try {
    const response = await fetch(`../data/unaids/${country.iso3}.json`);
    if (!response.ok) throw new Error(`UNAIDS profile: HTTP ${response.status}`);
    profile = await response.json();
  } catch (error) { console.warn('UNAIDS country data unavailable', error); return; }
  if (!profile.indicators.length) return;

  const button = document.createElement('button');
  button.type = 'button'; button.dataset.tab = 'unaids'; button.setAttribute('role', 'tab');
  button.setAttribute('aria-selected', 'false'); button.textContent = 'UNAIDS';
  document.querySelector('[data-tab="statistics"]').after(button);

  const panel = document.createElement('section');
  panel.className = 'panel hidden'; panel.id = 'unaids'; panel.setAttribute('role', 'tabpanel');
  const eyebrow = document.createElement('p'); eyebrow.className = 'eyebrow dark'; eyebrow.textContent = 'HIV EPIDEMIC & RESPONSE';
  const heading = document.createElement('h2'); heading.textContent = 'UNAIDS country data';
  const intro = document.createElement('p'); intro.className = 'muted';
  intro.textContent = `Selected national HIV statistics from the UNAIDS AIDSinfo ${profile.release} estimates. Each card shows its observation year. Counts and modelled estimates are rounded as displayed by UNAIDS; availability and definitions differ by indicator.`;
  const links = document.createElement('div'); links.className = 'resource-grid';
  links.append(
    link('Open AIDSinfo and select this country', 'https://aidsinfo.unaids.org/?chp=false'),
    link('UNAIDS dataset and usage guidance', 'https://aidsinfo.unaids.org/dataset')
  );
  const download = document.createElement('a'); download.className = 'button small';
  download.href = `../data/unaids/${country.iso3}.json`; download.download = `${country.iso3}-unaids.json`;
  download.textContent = 'Download this country’s selected UNAIDS data ↗';
  const grid = document.createElement('div'); grid.className = 'stat-grid';
  for (const item of profile.indicators) {
    const card = document.createElement('div'); card.className = 'stat-card';
    const label = document.createElement('div'); label.className = 'label'; label.textContent = item.label;
    const value = document.createElement('strong');
    value.textContent = `${item.formatted}${item.unit === 'percent' ? '%' : ''}`;
    const detail = document.createElement('small'); detail.textContent = `${item.year} · ${item.unit === 'percent' ? 'percent' : 'people'}`;
    card.append(label, value, detail);
    if (item.lower && item.upper) {
      const range = document.createElement('small');
      range.textContent = `Lower–upper estimates: ${item.lower}–${item.upper}${item.unit === 'percent' ? '%' : ''}`;
      card.append(range);
    }
    if (item.footnote) {
      const note = document.createElement('small'); note.textContent = item.footnote; card.append(note);
    }
    grid.append(card);
  }
  panel.append(eyebrow, heading, intro, links, download, grid);
  if (profile.new_infections_trend.length > 1) {
    const box = document.createElement('div'); box.className = 'chart-box';
    const title = document.createElement('h3'); title.textContent = 'New HIV infections over time';
    const note = document.createElement('p'); note.className = 'muted';
    note.textContent = 'Unrounded UNAIDS estimates are used for this graph, following AIDSinfo’s guidance. Model revisions can change past values.';
    const plot = svg('svg', { viewBox: '0 0 720 250', role: 'img', 'aria-label': `New HIV infections in ${country.name} over time` });
    chart(plot, profile.new_infections_trend);
    box.append(title, note, plot); panel.append(box);
  }
  const citation = document.createElement('p'); citation.className = 'muted';
  citation.textContent = 'Source: UNAIDS AIDSinfo, 2026 estimates download, retrieved 8 December 2026. Figures are a small selected extract; consult AIDSinfo for methods, updates and the full dataset.';
  panel.append(citation);
  $('#statistics').after(panel);
}

async function initIhme(country) {
  let index;
  try {
    const response = await fetch('../data/ihme_profiles.json');
    if (!response.ok) return;
    index = await response.json();
  } catch (error) { console.warn('IHME profile links unavailable', error); return; }
  const matched = index.countries[country.iso3];
  const button = document.createElement('button');
  button.type = 'button'; button.dataset.tab = 'ihme'; button.setAttribute('role', 'tab');
  button.setAttribute('aria-selected', 'false'); button.textContent = 'IHME GBD';
  (document.querySelector('[data-tab="unaids"]') || document.querySelector('[data-tab="statistics"]')).after(button);

  const panel = document.createElement('section');
  panel.className = 'panel hidden'; panel.id = 'ihme'; panel.setAttribute('role', 'tabpanel');
  const eyebrow = document.createElement('p'); eyebrow.className = 'eyebrow dark'; eyebrow.textContent = 'GLOBAL BURDEN OF DISEASE';
  const heading = document.createElement('h2'); heading.textContent = `IHME GBD: ${country.name}`;
  const intro = document.createElement('p');
  intro.textContent = matched
    ? `IHME lists ${matched.ihme_name} in its country-profile selector. Explore its live country visualization below, or open the official profile for population health, demographics, mortality and causes of disease.`
    : `IHME's country-profile selector does not list a separate profile for ${country.name}. Browse the official directory for available locations.`;
  const resources = document.createElement('div'); resources.className = 'resource-grid';
  if (matched) resources.append(link(`Open IHME profile: ${matched.ihme_name}`, matched.url));
  else resources.append(link('Browse IHME country profiles', index.source));
  resources.append(link('Open GBD Compare: select a location and Treemap', index.compare));
  resources.append(link('IHME terms and permitted uses', index.terms));
  const views = document.createElement('p'); views.className = 'muted';
  views.textContent = `${matched ? 'The country profile below is served live by IHME; check each chart’s dataset and year. ' : ''}GBD Compare offers treemaps, maps, plots and other views; IHME currently asks visitors to register and sign in to use that separate tool.`;
  const rights = document.createElement('p'); rights.className = 'muted';
  rights.textContent = 'Attribution: Institute for Health Metrics and Evaluation (IHME), University of Washington, GBD country profiles and GBD Compare; accessed 8 December 2026. IHME permits attributed noncommercial copying of profile text and visualization screenshots under CC BY-NC-ND 4.0. Downloaded GBD data have a separate noncommercial user agreement with redistribution limits. The atlas stores only official source links; the profile visualization is loaded from IHME.';
  const download = document.createElement('a'); download.className = 'button small';
  download.href = '../data/ihme_profiles.json'; download.download = 'ihme_profiles.json';
  download.textContent = 'Download ISO-to-IHME profile links ↗';
  panel.append(eyebrow, heading, intro, resources, views);
  if (matched?.visualization_url) {
    const frame = document.createElement('iframe');
    frame.className = 'ihme-frame'; frame.src = matched.visualization_url;
    frame.title = `Live IHME GBD country profile for ${matched.ihme_name}`;
    frame.loading = 'lazy'; panel.append(frame);
  }
  panel.append(rights, download);
  (document.querySelector('#unaids') || document.querySelector('#statistics')).after(panel);
}

async function initCountry() {
  const country = db.countries.find(c => c.iso3 === document.body.dataset.iso);
  if (!country) throw new Error('Unknown ISO code');
  const sourceIndex = await (await fetch('../data/country_sources.json')).json();
  const countrySources = sourceIndex.countries[country.iso3] || {};
  const healthsitesIndex = await (await fetch('../data/healthsites_countries.json')).json();
  const healthsitesCountry = healthsitesIndex.countries[country.iso3];
  $('#flag').replaceChildren(flagIcon(country.iso2)); $('#flag').setAttribute('aria-label', `${country.name} flag icon`);
  $('#country-name').textContent = country.name; $('#region-label').textContent = `${country.region} · ${country.subregion}`;
  $('#iso-label').textContent = country.iso3;
  const pop = latest(country.indicators['SP.POP.TOTL']);
  const life = latest(country.indicators['SP.DYN.LE00.IN']);
  const child = latest(country.indicators['SH.DYN.MORT']);
  const beds = latest(country.indicators['SH.MED.BEDS.ZS']);
  const sentences = [`${country.name} is part of ${country.region}.`];
  sentences.push(pop ? `The latest available population observation is ${num(pop.value, 0)} (${pop.year}).` : 'A recent population observation is unavailable in this snapshot.');
  if (life) sentences.push(`Life expectancy at birth is ${num(life.value)} years (${life.year}).`);
  if (child) sentences.push(`Under-five mortality is ${num(child.value)} per 1,000 live births (${child.year}).`);
  if (beds) sentences.push(`Hospital bed density is ${num(beds.value)} per 1,000 people (${beds.year}).`);
  sentences.push('These observations have different years and should not be treated as a single-year profile.');
  $('#narrative').textContent = sentences.join(' ');
  for (const [label, value] of [['ISO 2', country.iso2], ['ISO 3', country.iso3], ['ISO numeric', country.numeric]]) {
    const pill = document.createElement('span'); pill.textContent = `${label}: ${value}`; $('#codes').append(pill);
  }
  $('#csv-link').href = `../data/${country.iso3}.csv`;
  $('#geo-download').href = `../data/boundaries/${country.iso3}.geojson`;
  await Promise.all([getGeo(), getTourGeo()]);
  const countryMap = drawFocusedMap($('#country-map'), country);
  initMapModes(country, countryMap, healthsitesCountry);
  $('#map-caption-note').textContent = 'OpenStreetMap + Natural Earth boundary';
  initGeoNamesLayer(country, countryMap);
  const placesDownload = document.createElement('a');
  placesDownload.className = 'button small';
  placesDownload.href = `../data/geonames/${country.iso3}.geojson`;
  placesDownload.download = `${country.iso3}-geonames.geojson`;
  placesDownload.textContent = 'Download GeoNames places GeoJSON ↗';
  $('#geo-download').after(placesDownload);
  const mapDownloads = document.createElement('div');
  mapDownloads.className = 'map-layer-downloads';
  placesDownload.after(mapDownloads);
  const layerGuide = document.createElement('p');
  layerGuide.textContent = 'In RustGIS, open the Contents pane and turn on the available layers. Only the country boundary and OpenStreetMap basemap are visible at first. Layer coverage varies by country.';
  $('#geo-download').before(layerGuide);
  const projectLink = document.createElement('a');
  projectLink.className = 'button small';
  projectLink.href = `../data/rustgis_projects/${country.iso3}.rgis`;
  projectLink.download = `${country.iso3}.rgis`;
  projectLink.textContent = 'Download RustGIS project ↗';
  mapDownloads.append(projectLink);
  try {
    const manifest = await fetch('../data/rustgis_layers_manifest.json').then(response => {
      if (!response.ok) throw new Error(`Layer manifest: HTTP ${response.status}`);
      return response.json();
    });
    const available = manifest.countries[country.iso3]?.layers || {};
    for (const [kind, label] of [['admin1', 'Administrative regions'], ['rivers', 'Rivers'], ['roads', 'Selected roads']]) {
      if (!available[kind]) continue;
      const download = document.createElement('a');
      download.className = 'button small';
      download.href = `../data/rustgis_layers/${kind}/${country.iso3}.geojson`;
      download.download = `${country.iso3}-${kind}.geojson`;
      download.textContent = `Download ${label} GeoJSON ↗`;
      mapDownloads.append(download);
    }
  } catch (error) { console.warn('Optional map layer manifest unavailable', error); }
  const rustgisCredit = $('.rustgis-attribution');
  rustgisCredit.replaceChildren('Basemap © ', link('OpenStreetMap contributors', 'https://www.openstreetmap.org/copyright'), ' · Boundaries, roads, rivers: ', link('Natural Earth (public domain)', 'https://www.naturalearthdata.com/about/terms-of-use/'), ' · Places: ', link('GeoNames (CC BY 4.0)', 'https://www.geonames.org/export/'));
  drawMap($('#detail-map'), country.iso3);
  const groups = [...new Set(Object.values(db.indicators).map(i => i.group))];
  for (const group of groups) {
    const section = document.createElement('section'); section.className = 'stat-group';
    const heading = document.createElement('h3'); heading.textContent = group; section.append(heading);
    const grid = document.createElement('div'); grid.className = 'stat-grid';
    for (const [code, info] of Object.entries(db.indicators).filter(([, i]) => i.group === group)) {
      const point = latest(country.indicators[code]);
      const card = document.createElement('div'); card.className = 'stat-card';
      const label = document.createElement('div'); label.className = 'label'; label.textContent = info.label;
      const value = document.createElement('strong'); value.textContent = point ? num(point.value, code === 'SP.POP.TOTL' ? 0 : 1) : 'No data';
      const detail = document.createElement('small'); detail.textContent = point ? `${info.unit} · ${point.year}` : 'No observation, 2000–2026';
      const source = link('Source & definition', sourceUrl(code)); source.style.display = 'block';
      card.append(label, value, detail, source); grid.append(card);
    }
    section.append(grid); $('#stats').append(section);
  }
  chart($('#trend-chart'), country.indicators['SP.POP.TOTL']);
  initAnimation(country);
  const atlasTreemap = `https://atlas.hks.harvard.edu/explore/treemap/?exporter=country-${Number(country.numeric)}`;
  const oecGeomap = 'https://oec.world/en/visualize/geomap?dataset=hs92&flow=export&time=2024';
  $('#health-asset-links').append(
    link(healthsitesCountry ? `${country.name}: Healthsites facility map` : 'Healthsites global health facility map', healthsitesCountry ? `https://healthsites.io/map?country=${encodeURIComponent(healthsitesCountry)}` : 'https://healthsites.io/map'),
    link('Healthsites data license and project information', 'https://healthsites.io/about')
  );
  $('#health-system-links').append(
    link(countrySources.commonwealth_fund ? `${country.name}: Commonwealth Fund health system profile` : 'Commonwealth Fund health system profile directory', countrySources.commonwealth_fund || 'https://www.commonwealthfund.org/international-health-policy-center/system-profiles'),
    link('Commonwealth Fund country comparison tool', 'https://www.commonwealthfund.org/international-health-policy-center/country-comparison-tool')
  );
  if (country.iso3 === 'GBR') $('#health-system-links').append(link('England health system profile (subnational)', 'https://www.commonwealthfund.org/international-health-policy-center/countries/england'));
  $('#food-security-links').append(
    link(countrySources.wfp ? `${country.name}: WFP country page` : 'WFP countries directory', countrySources.wfp || 'https://www.wfp.org/countries')
  );
  const polioHeading = document.createElement('h3'); polioHeading.textContent = 'Polio surveillance';
  const polioNote = document.createElement('p');
  polioNote.textContent = 'GPEI lists places with poliovirus detections in the previous 12 months and separates endemic, outbreak and imported categories. This link is for current surveillance; it does not imply that this country is on the list. Check the source for its latest update.';
  const polioLinks = document.createElement('div'); polioLinks.className = 'resource-grid';
  polioLinks.append(
    link('GPEI: countries with recent poliovirus detections', 'https://polioeradication.org/about-polio/polio-infected-countries/'),
    link('GPEI: wild poliovirus counts', 'https://polioeradication.org/wild-poliovirus-count/'),
    link('GPEI: circulating vaccine-derived poliovirus counts', 'https://polioeradication.org/circulating-vaccine-derived-poliovirus-count/')
  );
  $('#food-security-links').after(polioHeading, polioNote, polioLinks);
  $('#hiv-context-links').append(
    link('UNAIDS AIDSinfo epidemic and response', 'https://aidsinfo.unaids.org/?chp=false'),
    link('UNAIDS Key Populations Atlas', 'https://kpatlas.unaids.org/'),
    link('UNAIDS key-populations data and notes', 'https://aidsinfo.unaids.org/dataset'),
    link('PEPFAR public program data', 'https://data.pepfar.gov/'),
    link('amfAR PEPFAR MER database', 'https://mer.amfar.org/')
  );
  const tbHeading = document.createElement('h3'); tbHeading.textContent = 'Tuberculosis';
  const tbNote = document.createElement('p');
  tbNote.textContent = 'WHO and Stop TB publish TB profiles. WHO coverage differs from the 249-entry ISO index, so a selected profile may be unavailable. Their figures are not imported into this snapshot.';
  const tbLinks = document.createElement('div'); tbLinks.className = 'resource-grid';
  const whoTbProfile = `https://worldhealthorg.shinyapps.io/tb_profiles/?_inputs_=&entity_type=%22country%22&lan=%22EN%22&iso2=%22${encodeURIComponent(country.iso2)}%22`;
  tbLinks.append(
    link(`${country.name}: WHO TB profile`, whoTbProfile),
    link('WHO tuberculosis data and current profiles', 'https://www.who.int/teams/global-tuberculosis-programme/data/'),
    link('WHO Global Tuberculosis Report 2026', 'https://www.who.int/teams/global-programme-on-tuberculosis-and-lung-health/tb-reports/global-tuberculosis-report-2026'),
    link('Stop TB interactive country dashboard', 'https://dashboards.stoptb.org/country-profile.html')
  );
  $('#hiv-context-links').after(tbHeading, tbNote, tbLinks);
  $('#humanitarian-links').append(
    link(countrySources.unhcr ? `${country.name}: UNHCR operational data` : 'UNHCR country directory', countrySources.unhcr || 'https://data.unhcr.org/en/countries/'),
    link(countrySources.icrc ? `${country.name}: ICRC operations` : 'ICRC where we work', countrySources.icrc || 'https://www.icrc.org/en/where-we-work'),
    link(countrySources.msf ? `${country.name}: Doctors Without Borders` : 'Doctors Without Borders where we work', countrySources.msf || 'https://www.doctorswithoutborders.org/what-we-do/where-we-work')
  );
  $('#public-safety-links').append(link('UNODC country profiles', 'https://data.unodc.org/countryprofile'));
  $('#rights-links').append(
    link('Amnesty International country directory', 'https://www.amnesty.org/en/countries/'),
    link('Human Rights Watch countries', 'https://www.hrw.org/countries'),
    link('Human Dignity Trust: map of criminalisation', 'https://www.humandignitytrust.org/lgbt-the-law/map-of-criminalisation/')
  );
  $('#community-links').append(
    link('OpenStreetMap local communities', 'https://www.openstreetmap.org/communities'),
    link('Humanitarian OpenStreetMap Team', 'https://www.hotosm.org/en/'),
    link('GISCorps volunteers', 'https://www.giscorps.org/our-volunteers/'),
    link('WANGO worldwide NGO directory', 'https://www.wango.org/resources.aspx?section=ngodir')
  );
  $('#comparison-links').append(
    link('Gapminder: list of countries', 'https://www.gapminder.org/tag/list-of-countries/'),
    link('Gapminder interactive tools', 'https://www.gapminder.org/tools/'),
    link('UN SDG country profiles', 'https://unstats.un.org/sdgs/dataportal/countryprofiles/'),
    link('Nature Index 2025: health-sciences research leaders', 'https://www.nature.com/nature-index/research-leaders/2025/country/health-sciences/global')
  );
  $('#economic-context-links').append(
    link(`${country.name} export treemap — Harvard Atlas`, atlasTreemap),
    link('Harvard Atlas data downloads and citation guidance', 'https://atlas.hks.harvard.edu/data-downloads/'),
    link('OEC 2024 export geomap', oecGeomap)
  );
  if (country.iso3 === 'CAN' || country.iso3 === 'USA') {
    $('#economic-context-links').append(link('Canada–US bilateral treemap example', 'https://atlas.hks.harvard.edu/explore/treemap/?importer=country-840&exporter=country-124'));
  }
  const q = encodeURIComponent(country.name + ' global health');
  $('#media-links').append(
    link('Wikimedia Commons country photos', `https://commons.wikimedia.org/wiki/Special:MediaSearch?type=image&search=${encodeURIComponent(country.name)}`),
    link('Wikimedia Commons country videos', `https://commons.wikimedia.org/wiki/Special:MediaSearch?type=video&search=${encodeURIComponent(country.name)}`),
    link('PubMed publications', `https://pubmed.ncbi.nlm.nih.gov/?term=${q}`)
  );
  $('#news-links').append(
    link('WHO news search', `https://www.who.int/search?query=${q}`),
    link('ReliefWeb updates', `https://reliefweb.int/updates?search=${q}`),
    link('Google News results', `https://news.google.com/search?q=${q}`)
  );
  if (countrySources.unaids) $('#news-links').append(link('UNAIDS country stories', countrySources.unaids));
  for (const [code, info] of Object.entries(db.indicators)) {
    const details = document.createElement('details'); details.className = 'source-detail';
    const summary = document.createElement('summary'); summary.textContent = `${info.label} (${code})`;
    const origin = document.createElement('p'); origin.textContent = `Original provider: ${info.source_organization}`;
    const definition = document.createElement('p'); definition.textContent = info.definition;
    details.append(summary, origin, definition, link('WDI indicator page', sourceUrl(code)));
    $('#source-links').append(details);
  }
  const moreHeading = document.createElement('h3'); moreHeading.textContent = 'Country and global research portals';
  const more = document.createElement('div'); more.className = 'resource-grid';
  more.append(link('UN Statistical Office directory', sourceIndex.directories.nso));
  if (countrySources.nso) more.append(link(`${countrySources.nso.agency} (UNSD listing)`, countrySources.nso.url));
  more.append(link('WHO Global Health Observatory', 'https://www.who.int/data/gho'));
  more.append(link('WHO World Health Statistics 2026', 'https://www.who.int/data/gho/publications/world-health-statistics'));
  if (countrySources.who) more.append(link('WHO country health overview', countrySources.who));
  more.append(link('WHO country profile publications', 'https://www.who.int/publications/c'));
  more.append(link('WHO health inequality country profiles', 'https://www.who.int/data/inequality-monitor/data/country_profiles'));
  if (countrySources.unaids) more.append(link('UNAIDS country page', countrySources.unaids));
  else more.append(link('UNAIDS countries directory', sourceIndex.directories.unaids));
  more.append(link('Malaria Atlas Project data', 'https://data.malariaatlas.org/'));
  more.append(link('GPEI: polio-infected countries, previous 12 months', 'https://polioeradication.org/about-polio/polio-infected-countries/'));
  more.append(link('Our World in Data: malaria', 'https://ourworldindata.org/malaria'));
  more.append(link('WorldPop gridded population data', 'https://www.worldpop.org/datacatalog/'));
  more.append(link('City Population tables', 'https://www.citypopulation.de/'));
  more.append(link('Healthsites health facility map (ODbL)', 'https://healthsites.io/map'));
  more.append(link('GeoNames gazetteer places (CC BY 4.0)', 'https://www.geonames.org/export/'));
  more.append(link('Commonwealth Fund international health system profiles', 'https://www.commonwealthfund.org/international-health-policy-center/system-profiles'));
  more.append(link('UNODC country profiles', 'https://data.unodc.org/countryprofile'));
  more.append(link('Amnesty International countries', 'https://www.amnesty.org/en/countries/'));
  more.append(link('Human Rights Watch countries', 'https://www.hrw.org/countries'));
  more.append(link('Human Dignity Trust map of criminalisation', 'https://www.humandignitytrust.org/lgbt-the-law/map-of-criminalisation/'));
  more.append(link('UNAIDS Key Populations Atlas', 'https://kpatlas.unaids.org/'));
  more.append(link('UNAIDS AIDSinfo country HIV data', 'https://aidsinfo.unaids.org/?chp=false'));
  more.append(link('PEPFAR public program data', 'https://data.pepfar.gov/'));
  more.append(link('amfAR PEPFAR MER database', 'https://mer.amfar.org/'));
  more.append(link('WHO country TB profile', whoTbProfile));
  more.append(link('WHO Global Tuberculosis Report 2026', 'https://www.who.int/teams/global-programme-on-tuberculosis-and-lung-health/tb-reports/global-tuberculosis-report-2026'));
  more.append(link('Stop TB country dashboard', 'https://dashboards.stoptb.org/country-profile.html'));
  more.append(link('WFP countries', 'https://www.wfp.org/countries'));
  more.append(link('UNHCR operational country data', 'https://data.unhcr.org/en/countries/'));
  more.append(link('ICRC where we work', 'https://www.icrc.org/en/where-we-work'));
  more.append(link('Doctors Without Borders where we work', 'https://www.doctorswithoutborders.org/what-we-do/where-we-work'));
  more.append(link('OpenStreetMap communities', 'https://www.openstreetmap.org/communities'));
  more.append(link('Humanitarian OpenStreetMap Team', 'https://www.hotosm.org/en/'));
  more.append(link('GISCorps volunteers', 'https://www.giscorps.org/our-volunteers/'));
  more.append(link('WANGO worldwide NGO directory', 'https://www.wango.org/resources.aspx?section=ngodir'));
  more.append(link('Gapminder country list', 'https://www.gapminder.org/tag/list-of-countries/'));
  more.append(link('UN SDG country profiles', 'https://unstats.un.org/sdgs/dataportal/countryprofiles/'));
  more.append(link('Nature Index 2025 health-sciences country table', 'https://www.nature.com/nature-index/research-leaders/2025/country/health-sciences/global'));
  more.append(link('Harvard Atlas of Economic Complexity', 'https://atlas.hks.harvard.edu/data-downloads/'));
  more.append(link('OEC export geomap', oecGeomap));
  more.append(link('U.S. Census International Database', 'https://www.census.gov/programs-surveys/international-programs/about/idb.html'));
  more.append(link('World Factbook Archive, 1990–2025', 'https://worldfactbookarchive.org/'));
  more.append(link('World Factbook Archive source and downloads', 'https://github.com/MilkMp/CIA-World-Factbooks-Archive-1990-2025'));
  more.append(link('CDC 2025 Global Health Annual Report', 'https://www.cdc.gov/global-health/media/pdfs/CDC-Global-Annual-Report-FINAL_508.pdf'));
  more.append(link('Our World in Data: burden of disease', 'https://ourworldindata.org/burden-of-disease'));
  more.append(link('IHME GBD visualizations', 'https://www.healthdata.org/data-tools-practices/interactive-data-visuals'));
  more.append(link('IHME country profiles (restricted reuse)', 'https://www.healthdata.org/research-analysis/health-by-location/profiles'));
  more.append(link('Flag artwork: Twemoji, CC BY 4.0', 'https://github.com/jdecked/twemoji/blob/main/LICENSE-GRAPHICS'));
  const sourceNote = document.createElement('p'); sourceNote.className = 'muted';
  sourceNote.textContent = 'These external portals are research leads, not additional data in this CSV. Trade views are economic context, not health indicators; Healthsites facility records are not included. WFP, ICRC, MSF, UNODC, HOT, GISCorps, and WANGO text and media are linked only. WANGO full directory access may require membership. Factbook records are historical, the Census IDB uses GENC country codes, and the UNSD directory may contain old URLs. Check each provider’s data license and citation instructions before reuse. IHME profile data and graphics are not redistributed here.';
  $('#references').append(moreHeading, more, sourceNote);
  const index = db.countries.findIndex(c => c.iso3 === country.iso3);
  $('#tour-count').textContent = `STOP ${index + 1} OF ${db.countries.length}`;
  $('#progress-text').textContent = `${index + 1} / ${db.countries.length}`;
  $('#map-caption-name').textContent = country.name;
  for (const [id, other] of [['#prev-country', db.countries[(index - 1 + db.countries.length) % db.countries.length]], ['#next-country', db.countries[(index + 1) % db.countries.length]]]) {
    $(id).href = `${other.iso3}.html`; $(id).textContent = `${id === '#prev-country' ? '←' : ''} ${other.name} ${id === '#next-country' ? '→' : ''}`;
    $(id).title = other.name;
    $(id).setAttribute('aria-label', `${id === '#prev-country' ? 'Previous' : 'Next'} country: ${other.name}`);
  }
  await initUnaids(country);
  await initIhme(country);
  document.querySelectorAll('[data-tab]').forEach(button => button.addEventListener('click', () => {
    document.querySelectorAll('[data-tab]').forEach(b => { const on = b === button; b.classList.toggle('active', on); b.setAttribute('aria-selected', on); });
    document.querySelectorAll('.panel').forEach(p => p.classList.toggle('hidden', p.id !== button.dataset.tab));
  }));
  if (location.hash && document.querySelector(`[data-tab="${location.hash.slice(1)}"]`)) document.querySelector(`[data-tab="${location.hash.slice(1)}"]`).click();
}
function initAnimation(country) {
  const select = $('#animation-indicator'), slider = $('#year-slider'), play = $('#play');
  for (const [code, info] of Object.entries(db.indicators)) if (country.indicators[code].length) select.add(new Option(info.label, code));
  let timer;
  const render = () => {
    const series = country.indicators[select.value] || [];
    slider.max = Math.max(0, series.length - 1); slider.value = Math.min(Number(slider.value), Number(slider.max));
    const point = series[Number(slider.value)];
    $('#animated-value').textContent = point ? `${point.year}: ${num(point.value)} ${db.indicators[select.value].unit}` : 'No observations';
    chart($('#animation-chart'), series, point ? Number(slider.value) : null);
  };
  select.addEventListener('change', () => { slider.value = 0; render(); }); slider.addEventListener('input', render);
  play.addEventListener('click', () => {
    if (timer) { clearInterval(timer); timer = null; play.textContent = 'Play'; return; }
    play.textContent = 'Pause'; timer = setInterval(() => { slider.value = Number(slider.value) >= Number(slider.max) ? 0 : Number(slider.value) + 1; render(); }, 450);
  }); render();
}

async function initExplore() {
  await getGeo(); drawMap($('#world-map'), null, true); drawGlobe();
  const rows = db.countries.map(c => ({ c, p: latest(c.indicators['SP.POP.TOTL']) })).filter(x => x.p).sort((a, b) => b.p.value - a.p.value).slice(0, 12);
  const max = rows[0]?.p.value || 1;
  for (const { c, p } of rows) {
    const wrap = document.createElement('div'); wrap.className = 'bar-wrap';
    const bar = document.createElement('div'); bar.className = 'bar'; bar.style.height = `${Math.max(4, p.value / max * 260)}px`; bar.title = `${c.name}: ${num(p.value, 0)} (${p.year})`;
    const a = document.createElement('a'); a.href = `countries/${c.iso3}.html`; a.textContent = `${flag(c.iso2)} ${c.iso3}`;
    wrap.append(bar, a); $('#comparison').append(wrap);
  }
}
function drawGlobe() {
  const canvas = $('#globe-canvas'), ctx = canvas.getContext('2d');
  const cx = 360, cy = 260, radius = 205;
  let centerLon = 10, dragging = false, previousX = 0, automatic = true;
  const project = ([lon, lat]) => {
    const l = (lon - centerLon) * Math.PI / 180, b = lat * Math.PI / 180;
    const visible = Math.cos(b) * Math.cos(l);
    return [cx + radius * Math.cos(b) * Math.sin(l), cy - radius * Math.sin(b), visible];
  };
  const paint = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const grad = ctx.createRadialGradient(cx - 65, cy - 90, 10, cx, cy, radius); grad.addColorStop(0, '#259ca6'); grad.addColorStop(1, '#0d596e');
    ctx.beginPath(); ctx.arc(cx, cy, radius, 0, 2 * Math.PI); ctx.fillStyle = grad; ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, radius, 0, 2 * Math.PI); ctx.clip();
    for (const feature of geo.features) {
      ctx.fillStyle = '#9dd3af'; ctx.strokeStyle = '#6eaa9a'; ctx.lineWidth = .6;
      for (const ring of rings(feature.geometry)) {
        let started = false; ctx.beginPath();
        for (const point of ring) {
          const [x, y, visible] = project(point);
          if (visible <= 0) { started = false; continue; }
          if (!started) { ctx.moveTo(x, y); started = true; } else ctx.lineTo(x, y);
        }
        if (started) { ctx.closePath(); ctx.fill(); ctx.stroke(); }
      }
    }
    ctx.restore();
    ctx.beginPath(); ctx.arc(cx, cy, radius, 0, 2 * Math.PI); ctx.strokeStyle = '#8ad9d1'; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = '#c7e9e3'; ctx.font = '15px Arial'; ctx.fillText('Drag to rotate', 24, 486);
  };
  canvas.addEventListener('pointerdown', e => { dragging = true; automatic = false; previousX = e.clientX; canvas.setPointerCapture(e.pointerId); $('#auto-rotate').textContent = 'Resume rotation'; });
  canvas.addEventListener('pointermove', e => { if (dragging) { centerLon += (e.clientX - previousX) * .6; previousX = e.clientX; paint(); } });
  canvas.addEventListener('pointerup', () => { dragging = false; });
  $('#rotate-left').addEventListener('click', () => { centerLon -= 20; paint(); });
  $('#rotate-right').addEventListener('click', () => { centerLon += 20; paint(); });
  $('#auto-rotate').addEventListener('click', () => { automatic = !automatic; $('#auto-rotate').textContent = automatic ? 'Pause rotation' : 'Resume rotation'; });
  setInterval(() => { if (automatic) { centerLon += .25; paint(); } }, 50); paint();
}
init();
