/* Fill the generated regions of the hub pages from tools/models.json.
 *
 *   node tools/gen-lists.js
 *
 * Each region in src/ is bracketed by markers:
 *
 *   <!--GEN:idx-racing-->  ...generated...  <!--/GEN:idx-racing-->
 *
 * Everything between them is replaced; everything else in the page is left
 * exactly as it is. Regions:
 *
 *   idx-racing   racing.html      the racing index rows
 *   idx-rigid    leisure.html     the rigid-hull index rows
 *   idx-rib      leisure.html     the RIB index rows
 *   idx-all      models.html      every boat, with filter attributes
 *   rail-range   index.html       the range rail on the home page
 *   opt-models   index + contact  the <option> list of the enquiry form
 */
const fs = require("fs");
const path = require("path");

const root = path.join(__dirname, "..");
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "models.json"), "utf8"));
const esc = s => String(s).replace(/&(?!(amp|lt|gt|quot|#\d+);)/g, "&amp;");

/* Rigid hulls before RIBs, each keeping the order of the client's own sheet. */
const ordered = [
  ...data.models.filter(m => !m.families.includes("rib")),
  ...data.models.filter(m => m.families.includes("rib")),
];

const ARROW = `<svg viewBox="0 0 20 10" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M0 5h18M14 1l4 4-4 4"/></svg>`;

/* The name to print in a given context: a hull sold in both trims is called
 * one thing on the racing page and another on the leisure page. */
function label(m, trim) {
  if (trim && m.trims && m.trims[trim]) {
    const t = m.trims[trim];
    return /^(Racing|Leisure)$/.test(t) ? m.name : t;
  }
  return m.name;
}

function kickerFor(m, trim) {
  let k = m.kicker;
  if (trim === "racing" && m.families.length > 1) k = "Racing \u00b7 also in leisure trim";
  if (trim === "leisure" && m.families.includes("racing")) k = "Leisure \u00b7 also raced";
  if (m.isNew) k += " \u00b7 New model";
  return k;
}

function idxRow(m, { trim = null, cat = false } = {}) {
  const stats = m.facts.slice(0, 2).map(f =>
    `          <div><span class="idx__sk">${esc(f.k)}</span><span class="idx__sv">${esc(f.v)}</span></div>`
  ).join("\n");
  const attr = cat ? ` data-cat="${m.families.join(" ")}"` : "";

  return `      <a class="idx__r idx--model" href="${m.slug}.html"${attr} data-r>
        <div class="idx__m px-wrap"><img class="px" data-px="0.04" src="${m.img.hero}" alt="Bernico ${esc(label(m, trim))}"></div>
        <div>
          <div class="t-lbl idx__k">${esc(kickerFor(m, trim))}</div>
          <div class="t-h3">${esc(label(m, trim))}</div>
          <p class="idx__d mt1">${esc(m.tagline)}</p>
        </div>
        <div class="idx__s">
${stats}
        </div>
        <div class="idx__cta"><span class="lk">Discover ${ARROW}</span></div>
      </a>`;
}

function idxBlock(models, opts) {
  return "\n" + models.map(m => idxRow(m, opts)).join("\n\n") + "\n";
}

/* The home-page rail: one card per boat in the current range. */
function railBlock() {
  return "\n" + ordered.map(m =>
    `      <a class="card card--model card--w" href="${m.slug}.html">
        <div class="card__m px-wrap"><img class="px" data-px="0.05" src="${m.img.hero}" alt="Bernico ${esc(m.name)}"></div>
        <div class="card__b">
          <div class="t-lbl card__k">${esc(m.kicker)}</div>
          <div class="t-h3 card__t">${esc(m.name)}</div>
          <p class="card__d">${esc(m.tagline)}</p>
        </div>
      </a>`
  ).join("\n") + "\n";
}

/* The enquiry form's model list, grouped the way the range is grouped. */
function optBlock() {
  const groups = [
    ["Racing", data.models.filter(m => m.families.includes("racing")), "racing"],
    ["Leisure — rigid hull", data.models.filter(m => m.families.includes("rigid")), "leisure"],
    ["Leisure — RIB", data.models.filter(m => m.families.includes("rib")), null],
  ];
  let out = "\n";
  for (const [title, models, trim] of groups) {
    if (!models.length) continue;
    out += `            <optgroup label="${title}">\n`;
    for (const m of models) {
      out += `              <option>${esc(label(m, trim))}</option>\n`;
    }
    out += `            </optgroup>\n`;
  }
  out += `            <optgroup label="Other">\n              <option>Pre-owned Bernico</option>\n              <option>Services</option>\n              <option>Not sure yet</option>\n            </optgroup>\n`;
  return out;
}

const REGIONS = {
  "idx-racing": () => idxBlock(data.models.filter(m => m.families.includes("racing")), { trim: "racing" }),
  "idx-rigid": () => idxBlock(data.models.filter(m => m.families.includes("rigid")), { trim: "leisure" }),
  "idx-rib": () => idxBlock(data.models.filter(m => m.families.includes("rib"))),
  "idx-all": () => idxBlock(ordered, { cat: true }),
  "rail-range": railBlock,
  "opt-models": optBlock,
};

let changed = 0, found = 0;
for (const file of fs.readdirSync(path.join(root, "src")).filter(f => f.endsWith(".html"))) {
  const p = path.join(root, "src", file);
  let s = fs.readFileSync(p, "utf8");
  const before = s;
  for (const [id, build] of Object.entries(REGIONS)) {
    const open = `<!--GEN:${id}-->`, close = `<!--/GEN:${id}-->`;
    const i = s.indexOf(open);
    if (i === -1) continue;
    const j = s.indexOf(close, i);
    if (j === -1) { console.error(`! ${file}: ${open} has no closing marker`); process.exitCode = 1; continue; }
    found++;
    s = s.slice(0, i + open.length) + build() + s.slice(j);
  }
  if (s !== before) { fs.writeFileSync(p, s, "utf8"); console.log("fill   src/" + file); changed++; }
}
console.log(`\n${found} region(s) in ${changed} file(s) updated. Now run: bash build.sh`);
