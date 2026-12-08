/* Meteon Labs - landing page weather
   Weather data: Open-Meteo.com (free for non-commercial use, attribution required)
   Place search: Open-Meteo geocoding. Place name from GPS: BigDataCloud (free client endpoint). */

const $ = (id) => document.getElementById(id);
const FALLBACK = { name: "Bhubaneswar", region: "Odisha", country: "India", lat: 20.2961, lon: 85.8245 };

/* ---------- weather codes and icons ---------- */
const ICONS = {
  sun: '<circle cx="24" cy="24" r="8"/><path d="M24 6v6M24 36v6M6 24h6M36 24h6M11 11l4 4M33 33l4 4M37 11l-4 4M15 33l-4 4"/>',
  cloudsun: '<circle cx="16" cy="16" r="5"/><path d="M16 5v3M5 16h3M8 8l2 2M24 8l-2 2"/><path d="M16 38a7 7 0 0 1-.5-14A10 10 0 0 1 34 26a6 6 0 0 1 0 12H16z"/>',
  cloud: '<path d="M14 36a8 8 0 0 1-.5-16A11 11 0 0 1 35 22a7 7 0 0 1 0 14H14z"/>',
  rain: '<path d="M14 28a7 7 0 0 1-.5-14A10 10 0 0 1 33 16a6 6 0 0 1 0 12H14z"/><path d="M16 34l-2 6M24 34l-2 6M32 34l-2 6"/>',
  storm: '<path d="M14 26a7 7 0 0 1-.5-14A10 10 0 0 1 33 14a6 6 0 0 1 0 12H14z"/><path d="M26 28l-5 8h6l-4 9"/>',
  snow: '<path d="M14 28a7 7 0 0 1-.5-14A10 10 0 0 1 33 16a6 6 0 0 1 0 12H14z"/><circle cx="16" cy="36" r="1.5"/><circle cx="24" cy="40" r="1.5"/><circle cx="32" cy="36" r="1.5"/>',
  fog: '<path d="M8 16h32M12 24h28M8 32h32M14 40h24"/>',
};

function weatherInfo(code) {
  if (code === 0) return ["Clear sky", "sun"];
  if (code === 1) return ["Mostly clear", "sun"];
  if (code === 2) return ["Partly cloudy", "cloudsun"];
  if (code === 3) return ["Overcast", "cloud"];
  if (code === 45 || code === 48) return ["Fog", "fog"];
  if (code >= 51 && code <= 57) return ["Drizzle", "rain"];
  if (code >= 61 && code <= 67) return ["Rain", "rain"];
  if (code >= 71 && code <= 77) return ["Snow", "snow"];
  if (code >= 80 && code <= 82) return ["Rain showers", "rain"];
  if (code === 85 || code === 86) return ["Snow showers", "snow"];
  if (code >= 95) return ["Thunderstorm", "storm"];
  return ["Unknown", "cloud"];
}

function iconSvg(name, size) {
  return `<svg viewBox="0 0 48 48" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.cloud}</svg>`;
}

/* ---------- small helpers ---------- */
function hourLabel(t) {
  const h = parseInt(t.slice(11, 13), 10);
  return (h % 12 || 12) + (h < 12 ? " AM" : " PM");
}
function clockLabel(t) {
  const h = parseInt(t.slice(11, 13), 10);
  return (h % 12 || 12) + ":" + t.slice(14, 16) + (h < 12 ? " AM" : " PM");
}
function dayLabel(dateStr, i) {
  if (i === 0) return "Today";
  return new Date(dateStr + "T12:00:00").toLocaleDateString("en-IN", { weekday: "short", day: "numeric" });
}
function compass(deg) {
  return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(deg / 45) % 8];
}
const num = (v, d = 0) => (v === null || v === undefined ? "--" : Number(v).toFixed(d));
function setStatus(msg) { $("status").textContent = msg || ""; }

/* ---------- load and show weather ---------- */
let requestId = 0;

async function loadPlace(place, note) {
  const id = ++requestId;
  setStatus("Loading weather...");
  const url =
    "https://api.open-meteo.com/v1/forecast" +
    `?latitude=${place.lat}&longitude=${place.lon}` +
    "&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m" +
    "&hourly=temperature_2m,precipitation_probability,weather_code" +
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_probability_max" +
    "&timezone=auto&forecast_days=6";
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error("Weather service returned " + res.status);
    const data = await res.json();
    if (id !== requestId) return; // a newer search replaced this one
    render(place, data);
    setStatus(note || "");
  } catch (err) {
    if (id !== requestId) return;
    setStatus("Could not load the weather. Check your internet connection and try again.");
    console.error(err);
  }
}

function render(place, data) {
  const c = data.current, d = data.daily, h = data.hourly;
  const [desc, icon] = weatherInfo(c.weather_code);

  $("wxCity").textContent = place.name;
  $("wxSub").textContent = [place.region, place.country].filter(Boolean).join(", ");
  $("wxIcon").innerHTML = iconSvg(icon, 72);
  $("wxTemp").textContent = num(c.temperature_2m);
  $("wxDesc").textContent = desc;
  $("wxFeels").textContent = num(c.apparent_temperature);
  $("wxHigh").textContent = num(d.temperature_2m_max[0]);
  $("wxLow").textContent = num(d.temperature_2m_min[0]);

  $("stHumidity").textContent = num(c.relative_humidity_2m) + "%";
  $("stWind").textContent = num(c.wind_speed_10m) + " km/h " + compass(c.wind_direction_10m);
  $("stGust").textContent = num(c.wind_gusts_10m) + " km/h";
  $("stPressure").textContent = num(c.pressure_msl) + " hPa";
  $("stRain").textContent = num(d.precipitation_probability_max[0]) + "%";
  $("stUv").textContent = num(d.uv_index_max[0], 1);
  $("stSunrise").textContent = clockLabel(d.sunrise[0]);
  $("stSunset").textContent = clockLabel(d.sunset[0]);

  // next 8 hours
  let start = h.time.indexOf(c.time.slice(0, 13) + ":00");
  if (start < 0) start = 0;
  const hours = $("hours");
  hours.innerHTML = "";
  for (let i = start; i < start + 8 && i < h.time.length; i++) {
    const item = document.createElement("div");
    item.className = "hour";
    const label = document.createElement("span");
    label.textContent = i === start ? "Now" : hourLabel(h.time[i]);
    const ico = document.createElement("div");
    ico.innerHTML = iconSvg(weatherInfo(h.weather_code[i])[1], 28);
    const t = document.createElement("b");
    t.textContent = num(h.temperature_2m[i]) + "°";
    const r = document.createElement("small");
    r.textContent = num(h.precipitation_probability[i]) + "%";
    item.append(label, ico, t, r);
    hours.append(item);
  }

  // next 5 days
  const days = $("days");
  days.innerHTML = "";
  for (let i = 0; i < 6 && i < d.time.length; i++) {
    const row = document.createElement("div");
    row.className = "day";
    const name = document.createElement("span");
    name.textContent = dayLabel(d.time[i], i);
    const ico = document.createElement("div");
    ico.innerHTML = iconSvg(weatherInfo(d.weather_code[i])[1], 26);
    const text = document.createElement("span");
    text.textContent = weatherInfo(d.weather_code[i])[0] + ", rain " + num(d.precipitation_probability_max[i]) + "%";
    const temps = document.createElement("b");
    temps.textContent = num(d.temperature_2m_max[i]) + "° / " + num(d.temperature_2m_min[i]) + "°";
    row.append(name, ico, text, temps);
    days.append(row);
  }

  $("wxUpdated").textContent = "Updated " + clockLabel(c.time) + " local time at " + place.name + ".";
}

/* ---------- search ---------- */
let suggestTimer;
let lastResults = [];

async function searchPlaces(q) {
  const url = `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(q)}&count=6&language=en&format=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Search failed");
  const data = await res.json();
  return (data.results || []).map((r) => ({
    name: r.name, region: r.admin1 || "", country: r.country || "", lat: r.latitude, lon: r.longitude,
  }));
}

function hideSuggestions() { $("suggest").hidden = true; }

function showSuggestions(list) {
  const ul = $("suggest");
  ul.innerHTML = "";
  list.forEach((p) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = [p.name, p.region, p.country].filter(Boolean).join(", ");
    b.addEventListener("click", () => choose(p));
    li.append(b);
    ul.append(li);
  });
  ul.hidden = list.length === 0;
}

function choose(place) {
  $("place").value = "";
  hideSuggestions();
  loadPlace(place);
}

async function runSearch() {
  const q = $("place").value.trim();
  if (q.length < 2) return;
  try {
    lastResults = await searchPlaces(q);
    if (lastResults.length === 0) { setStatus("No place found for \"" + q + "\". Try another spelling."); hideSuggestions(); return; }
    showSuggestions(lastResults);
    setStatus("");
  } catch (err) {
    setStatus("Search is not working right now. Check your internet connection.");
  }
}

$("place").addEventListener("input", () => {
  clearTimeout(suggestTimer);
  if ($("place").value.trim().length < 2) { hideSuggestions(); return; }
  suggestTimer = setTimeout(runSearch, 300);
});
$("place").addEventListener("keydown", (e) => {
  if (e.key === "Escape") hideSuggestions();
  if (e.key === "Enter") {
    e.preventDefault();
    if (lastResults.length && !$("suggest").hidden) choose(lastResults[0]);
    else runSearch();
  }
});
$("searchBtn").addEventListener("click", async () => {
  await runSearch();
  if (lastResults.length) choose(lastResults[0]);
});
document.addEventListener("click", (e) => { if (!e.target.closest(".search-wrap")) hideSuggestions(); });

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () =>
    loadPlace({ name: chip.dataset.name, region: "Odisha", country: "India", lat: +chip.dataset.lat, lon: +chip.dataset.lon })
  );
});

/* ---------- visitor location ---------- */
async function nameFromCoords(lat, lon) {
  try {
    const res = await fetch(`https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lon}&localityLanguage=en`);
    const g = await res.json();
    const name = g.city || g.locality || g.principalSubdivision;
    if (name) return { name, region: g.principalSubdivision || "", country: g.countryName || "", lat, lon };
  } catch (e) { /* fall through */ }
  return { name: "Your location", region: lat.toFixed(2) + ", " + lon.toFixed(2), country: "", lat, lon };
}

function useMyLocation() {
  if (!navigator.geolocation) {
    loadPlace(FALLBACK, "Location is not available here, so Bhubaneswar is shown. Search for your city above.");
    return;
  }
  setStatus("Finding your location...");
  navigator.geolocation.getCurrentPosition(
    async (pos) => loadPlace(await nameFromCoords(pos.coords.latitude, pos.coords.longitude)),
    () => loadPlace(FALLBACK, "Location access was not allowed, so Bhubaneswar is shown. Search for your city above."),
    { timeout: 10000, maximumAge: 600000 }
  );
}

$("locBtn").addEventListener("click", useMyLocation);
useMyLocation();