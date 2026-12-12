#!/usr/bin/env python3
"""Aplica mejoras profesionales a index.html sin cambiar su diseño ni funciones.
Uso:  python mejorar.py index.html [--webp]
Crea index.bak.html como respaldo. Cada cambio se valida (debe existir una sola vez)."""
import sys, shutil, pathlib

PATCHES = [
("Safari modo privado: localStorage seguro (tema)",
r"""  var saved = localStorage.getItem('theme');""",
r"""  var saved = null; try { saved = localStorage.getItem('theme'); } catch (e) {}"""),

("SEO: Open Graph, canonical y precarga de imagen principal",
r"""<meta name="theme-color" content="#131009" media="(prefers-color-scheme: dark)">""",
r"""<meta name="theme-color" content="#131009" media="(prefers-color-scheme: dark)">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://casashuimanguillo.ztp.workers.dev/">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:title" content="Casas en venta · Huimanguillo, Tabasco">
<meta property="og:description" content="4 casas nuevas en Huimanguillo, Tabasco. 2 recámaras, 2 baños y acabados de lujo. Trato directo.">
<meta property="og:url" content="https://casashuimanguillo.ztp.workers.dev/">
<meta property="og:image" content="https://casashuimanguillo.ztp.workers.dev/img/Casa1/fachada.jpeg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" as="image" href="img/Casa1/fachada.jpeg" fetchpriority="high">"""),

("CSS: diálogo legal y mensaje sin JavaScript",
"</style>\n</head>",
""".legal-dialog{border:1px solid var(--line);border-radius:var(--radius);background:var(--paper);color:var(--ink);padding:28px;max-width:380px;box-shadow:var(--shadow-lg)}
.legal-dialog::backdrop{background:rgba(20,16,12,.6);backdrop-filter:blur(4px)}
.legal-dialog h3{font-size:22px;margin-bottom:8px}
.legal-dialog p{color:var(--muted);margin:0 0 20px}
.nojs{text-align:center;color:var(--muted);padding:24px 0}
</style>
</head>"""),

("HTML: respaldo sin JavaScript",
r"""<div class="grid" id="grid"></div>""",
r"""<div class="grid" id="grid"></div>
      <noscript><p class="nojs">Activa JavaScript para ver las casas o escríbenos directo por WhatsApp.</p></noscript>"""),

("JS: almacenamiento seguro",
r"""const icon = (id, cls="") => `<svg class="i ${cls}"><use href="#${id}"/></svg>`;""",
r"""const icon = (id, cls="") => `<svg class="i ${cls}"><use href="#${id}"/></svg>`;
const ls = {
  get: k => { try { return localStorage.getItem(k); } catch { return null; } },
  set: (k, v) => { try { localStorage.setItem(k, v); } catch {} }
};"""),

("JS: fallback de imágenes y detección de contenido 360°",
r"""const pick = (arr, i, label, hue) => arr && arr[i] ? arr[i] : ph(label, hue);""",
r"""const pick = (arr, i, label, hue) => arr && arr[i] ? arr[i] : ph(label, hue);
const hasTour = c => !!(c.tour || Object.values(c.pano || {}).some(Boolean));
document.addEventListener("error", e => {
  const t = e.target;
  if (t.tagName === "IMG" && !t.dataset.fb) { t.dataset.fb = "1"; t.src = ph("Foto no disponible", 32); }
}, true);"""),

("JS: tema con almacenamiento seguro",
r"""localStorage.setItem("theme", next);""",
r"""ls.set("theme", next);"""),
("JS: cookies (lectura)",
r"""if (!localStorage.getItem("cookies-ok")) {""",
r"""if (!ls.get("cookies-ok")) {"""),
("JS: cookies (escritura)",
r"""localStorage.setItem("cookies-ok", "1");""",
r"""ls.set("cookies-ok", "1");"""),

("Tarjetas: alt descriptivo, dimensiones y decode async",
r"""<img src="${pick(c.ext,0,c.n,c.hue)}" alt="${c.n}" loading="lazy">""",
r"""<img src="${pick(c.ext,0,c.n,c.hue)}" alt="Fachada de ${c.n}" width="800" height="600" loading="lazy" decoding="async">"""),

("Modal: URL compartible (#casa-N), foco y fondo inerte",
r"""function openModal(id) {
  state.current = HOUSES.find(c => c.id === id);
  state.tab = "ext"; state.galleryIdx = 0;
  state.panoRoom = Object.keys(state.current.pano)[0];
  $("#modal").classList.add("on");
  document.body.style.overflow = "hidden";
  renderModal();
}
function closeModal() {
  $("#modal").classList.remove("on");
  document.body.style.overflow = "";
  cancelAnimationFrame(state.panoRAF);
}""",
r"""function openModal(id) {
  if (location.hash !== `#casa-${id}`) { location.hash = `casa-${id}`; return; }
  state.current = HOUSES.find(c => c.id === id);
  if (!state.current) return closeModal();
  state.opener = document.activeElement;
  state.tab = "ext"; state.galleryIdx = 0;
  state.panoRoom = Object.keys(state.current.pano)[0];
  $("#modal").classList.add("on");
  document.body.style.overflow = "hidden";
  setBackgroundInert(true);
  renderModal();
  $(".modal-close").focus();
}
function setBackgroundInert(on) {
  ["#main", "#nav", "footer", "#bottom-nav", "#fab-wa"].forEach(s => { const el = $(s); if (el) el.inert = on; });
}
function closeModal() {
  if (/^#casa-/.test(location.hash)) history.replaceState(null, "", location.pathname + location.search);
  $("#modal").classList.remove("on");
  document.body.style.overflow = "";
  setBackgroundInert(false);
  cancelAnimationFrame(state.panoRAF);
  if (state.opener && state.opener.focus) state.opener.focus();
}"""),

("Modal: ocultar pestañas Planos y 360° si no hay contenido",
r"""        <button data-tab="dis" class="${state.tab==='dis'?'on':''}">${icon('i-ruler')}Planos</button>
        <button data-tab="tour" class="${state.tab==='tour'?'on':''}">${icon('i-rotate')}Vista 360°</button>""",
r"""        ${c.plano ? `<button data-tab="dis" class="${state.tab==='dis'?'on':''}">${icon('i-ruler')}Planos</button>` : ""}
        ${hasTour(c) ? `<button data-tab="tour" class="${state.tab==='tour'?'on':''}">${icon('i-rotate')}Vista 360°</button>` : ""}"""),

("Miniaturas: carga diferida",
r"""class="${k===state.galleryIdx?'on':''}" alt="">""",
r"""class="${k===state.galleryIdx?'on':''}" alt="Foto ${k+1}" loading="lazy" decoding="async">"""),

("Panorama: respeta 'reducir movimiento'",
r"""applyBg(); state.panoX = 0; state.panoAuto = true;""",
r"""applyBg(); state.panoX = 0; state.panoAuto = !matchMedia("(prefers-reduced-motion: reduce)").matches;"""),

("Legal sin alert(), rutas #casa-N y datos estructurados SEO",
r"""document.querySelectorAll("[data-legal]").forEach(a => {
  a.addEventListener("click", e => {
    e.preventDefault();
    alert("Documento legal en preparación.\n\nPara consultas escribe por WhatsApp.");
  });
});""",
r"""const legal = document.createElement("dialog");
legal.className = "legal-dialog";
legal.innerHTML = `<h3>Documento en preparación</h3><p>Para cualquier consulta escríbenos por WhatsApp.</p><form method="dialog"><button class="btn btn-primary btn-sm">Entendido</button></form>`;
document.body.appendChild(legal);
$$("[data-legal]").forEach(a => a.addEventListener("click", e => { e.preventDefault(); legal.showModal(); }));

/* ==================== RUTAS (#casa-N) ==================== */
function route() {
  const m = /^#casa-(\d+)$/.exec(location.hash);
  if (m) openModal(+m[1]);
  else if ($("#modal").classList.contains("on")) closeModal();
}
addEventListener("hashchange", route);
route();

/* ==================== SEO: DATOS ESTRUCTURADOS ==================== */
const ld = document.createElement("script");
ld.type = "application/ld+json";
ld.textContent = JSON.stringify({
  "@context": "https://schema.org",
  "@graph": HOUSES.map(c => ({
    "@type": "House",
    name: c.n, description: c.desc,
    numberOfBedrooms: c.beds, numberOfBathroomsTotal: c.baths,
    floorSize: { "@type": "QuantitativeValue", value: c.area, unitCode: "MTK" },
    address: { "@type": "PostalAddress", addressLocality: "Huimanguillo", addressRegion: "Tabasco", addressCountry: "MX" },
    image: c.ext[0] ? new URL(c.ext[0], location.href).href : undefined,
    url: new URL("#casa-" + c.id, location.href).href,
    offers: { "@type": "Offer", price: c.price, priceCurrency: "MXN", availability: "https://schema.org/InStock" }
  }))
});
document.head.appendChild(ld);"""),
]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    f = pathlib.Path(args[0] if args else "index.html")
    out = f.read_text(encoding="utf-8")
    shutil.copy(f, f.with_suffix(".bak.html"))
    fails = 0
    for name, old, new in PATCHES:
        n = out.count(old)
        if n != 1:
            print(f"✗ {name}: encontrado {n} veces, se omite"); fails += 1; continue
        out = out.replace(old, new); print(f"✓ {name}")
    if "--webp" in sys.argv:
        out = "\n".join(l if "og:image" in l else l.replace(".jpeg", ".webp") for l in out.split("\n"))
        print("✓ Rutas de imágenes cambiadas a .webp (corre optimizar_imagenes.py)")
    f.write_text(out, encoding="utf-8")
    print(f"\nListo. {len(PATCHES) - fails}/{len(PATCHES)} cambios. Respaldo: {f.with_suffix('.bak.html').name}")

if __name__ == "__main__":
    main()