#!/usr/bin/env python3
"""Hero con las 4 fachadas + galería profesional (miniaturas abajo, contador, swipe,
pantalla completa con flechas). Uso:  python actualizar_galeria.py index.html
Crea index.bak2.html como respaldo y valida cada cambio."""
import sys, re, shutil, pathlib

PATCHES = [
("Icono de pantalla completa",
r"""<symbol id="i-cookie" viewBox="0 0 24 24">""",
r"""<symbol id="i-expand" viewBox="0 0 24 24"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></symbol>
  <symbol id="i-cookie" viewBox="0 0 24 24">"""),

("Lightbox: flechas y contador",
r"""<img id="lightbox-img" src="" alt="Foto completa">""",
r"""<button class="lb-nav prev" onclick="lbNav(-1)" aria-label="Foto anterior"><svg class="i"><use href="#i-chev-l"/></svg></button>
  <img id="lightbox-img" src="" alt="Foto completa">
  <button class="lb-nav next" onclick="lbNav(1)" aria-label="Foto siguiente"><svg class="i"><use href="#i-chev-r"/></svg></button>
  <div class="lb-count" id="lb-count"></div>"""),

("Lightbox: navegación con lista de fotos",
r"""// LIGHTBOX FUNCTIONS
function openLightbox(src) {
  $("#lightbox-img").src = src;
  $("#lightbox").classList.add("on");
  $("#lightbox").setAttribute("aria-hidden", "false");
}
function closeLightbox() {
  $("#lightbox").classList.remove("on");
  $("#lightbox").setAttribute("aria-hidden", "true");
}""",
r"""// LIGHTBOX
function openLightbox() {
  state.lb = galleryList(); state.lbI = state.galleryIdx;
  paintLightbox();
  $("#lightbox").classList.add("on");
  $("#lightbox").setAttribute("aria-hidden", "false");
}
function paintLightbox() {
  $("#lightbox-img").src = state.lb[state.lbI];
  $("#lb-count").textContent = `${state.lbI + 1} / ${state.lb.length}`;
}
function lbNav(d) {
  state.lbI = (state.lbI + d + state.lb.length) % state.lb.length;
  paintLightbox();
}
function closeLightbox() {
  $("#lightbox").classList.remove("on");
  $("#lightbox").setAttribute("aria-hidden", "true");
  if (state.lb) { goTo(state.lbI); state.lb = null; }
}
onSwipe($("#lightbox"), lbNav);"""),

("Teclado: flechas también dentro del lightbox",
r"""if (!state.current || !$("#modal").classList.contains("on") || $("#lightbox").classList.contains("on")) return;""",
r"""if ($("#lightbox").classList.contains("on")) {
    if (e.key === "ArrowLeft") lbNav(-1);
    if (e.key === "ArrowRight") lbNav(1);
    return;
  }
  if (!state.current || !$("#modal").classList.contains("on")) return;"""),

("Galería: lista, transición suave, precarga, contador y swipe",
r"""function navGallery(dir) {
  const c = state.current;
  const arr = state.tab === "ext" ? c.ext : state.tab === "int" ? c.int : null;
  const n = arr && arr.length ? arr.length : 4;
  if (n <= 1) return;
  state.galleryIdx = (state.galleryIdx + dir + n) % n;
  const img = $("#modal-view .big");
  if (img) {
    img.src = pick(arr, state.galleryIdx, `${c.n} · ${state.tab === "ext" ? "Exterior" : "Interior"} ${state.galleryIdx + 1}`, c.hue + state.galleryIdx * 6);
    updateThumbs();
  }
}
function updateThumbs() {
  $$(".thumbs img").forEach((t,i) => t.classList.toggle("on", i === state.galleryIdx));
}""",
r"""function galleryList(c = state.current) {
  const arr = state.tab === "ext" ? c.ext : c.int;
  const label = state.tab === "ext" ? "Exterior" : "Interior";
  const n = arr.length > 0 ? arr.length : 4;
  return Array.from({ length: n }, (_, k) => pick(arr, k, `${c.n} · ${label} ${k + 1}`, c.hue + k * 6));
}
function goTo(i) {
  const list = galleryList(), n = list.length;
  state.galleryIdx = (i + n) % n;
  const img = $("#modal-view .big");
  if (img) {
    img.style.opacity = 0;
    const pre = new Image();
    pre.onload = pre.onerror = () => { img.src = list[state.galleryIdx]; img.style.opacity = 1; };
    pre.src = list[state.galleryIdx];
    new Image().src = list[(state.galleryIdx + 1) % n];
  }
  updateThumbs();
}
function navGallery(dir) { goTo(state.galleryIdx + dir); }
function updateThumbs() {
  const thumbs = $$(".thumbs img");
  thumbs.forEach((t, i) => t.classList.toggle("on", i === state.galleryIdx));
  const on = $(".thumbs img.on");
  if (on) on.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
  const cnt = $(".g-count");
  if (cnt) cnt.textContent = `${state.galleryIdx + 1} / ${thumbs.length}`;
}
function onSwipe(el, cb) {
  let x0 = 0, y0 = 0;
  el.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  el.addEventListener("touchend", e => {
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) cb(dx < 0 ? 1 : -1);
  }, { passive: true });
}"""),

("Escenario de galería con miniaturas debajo",
r"""function renderTabContent(c) {""",
r"""function renderTabContent(c) {
  if (state.tab === "ext" || state.tab === "int") {
    const list = galleryList(c);
    const label = state.tab === "ext" ? "Exterior" : "Interior";
    return `<div class="stage">
      <img class="big" src="${list[state.galleryIdx]}" alt="${label} de ${c.n}" onclick="openLightbox()">
      <button class="nav-arrow prev" aria-label="Foto anterior">${icon('i-chev-l')}</button>
      <button class="nav-arrow next" aria-label="Foto siguiente">${icon('i-chev-r')}</button>
      <button class="g-full" onclick="openLightbox()" aria-label="Ver en pantalla completa">${icon('i-expand')}</button>
      <span class="g-count">${state.galleryIdx + 1} / ${list.length}</span>
    </div>
    <div class="thumbs">${list.map((s, k) => `<img src="${s}" data-k="${k}" class="${k === state.galleryIdx ? 'on' : ''}" alt="Foto ${k + 1}" loading="lazy" decoding="async">`).join("")}</div>`;
  }
  return `<div class="stage">${renderTabContentRaw(c)}</div>`;
}
function renderTabContentRaw(c) {"""),

("Miniaturas: usan goTo()",
r"""  $$(".thumbs img").forEach(t => t.onclick = () => {
    state.galleryIdx = +t.dataset.k;
    const arr = state.tab === "ext" ? state.current.ext : state.current.int;
    const label = state.tab === "ext" ? "Exterior" : "Interior";
    $("#modal-view .big").src = pick(arr, state.galleryIdx, `${state.current.n} · ${label} ${state.galleryIdx+1}`, state.current.hue + state.galleryIdx*6);
    updateThumbs();
  });""",
r"""  $$(".thumbs img").forEach(t => t.onclick = () => goTo(+t.dataset.k));"""),

("Swipe en la foto principal",
r"""const prev = $(".nav-arrow.prev"), next = $(".nav-arrow.next");""",
r"""const stage = $(".stage .big") && $(".stage");
  if (stage) onSwipe(stage, d => navGallery(d));
  const prev = $(".nav-arrow.prev"), next = $(".nav-arrow.next");"""),

("CSS: mosaico del hero y galería profesional",
"</style>\n</head>",
"""/* HERO: mosaico con las 4 fachadas */
.hero-mosaic{position:absolute;inset:0 0 28px 0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:14px}
.mosaic-tile{position:relative;display:block;overflow:hidden;border-radius:22px;border:1px solid var(--line);box-shadow:var(--shadow-lg);background:var(--line-2);animation:floatA 9s ease-in-out infinite}
.mosaic-tile:nth-child(even){translate:0 28px;animation-name:floatB}
.mosaic-tile:nth-child(3){animation-delay:-3s}
.mosaic-tile:nth-child(4){animation-delay:-5s}
.mosaic-tile img{width:100%;height:100%;object-fit:cover;transition:transform .8s var(--ease)}
.mosaic-tile:hover img{transform:scale(1.08)}
.mosaic-tile::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.62),transparent 55%);pointer-events:none}
.tile-label{position:absolute;left:14px;bottom:12px;z-index:1;color:#fff;display:flex;flex-direction:column;line-height:1.25}
.tile-label b{font:500 18px var(--font-display);letter-spacing:-.01em}
.tile-label small{font-size:12px;opacity:.9}
.hero-tag{z-index:2}
/* GALERÍA */
.modal-hero{aspect-ratio:auto;overflow:hidden}
.stage{position:relative;aspect-ratio:16/9;background:#0c0a07;overflow:hidden}
.stage::before{content:"";position:absolute;inset:0 0 auto 0;height:92px;background:linear-gradient(rgba(0,0,0,.5),transparent);z-index:1;pointer-events:none}
.stage .big{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;cursor:zoom-in}
.modal-tabs{top:16px;bottom:auto;left:16px;right:72px;padding:0;background:none;pointer-events:none}
.modal-tabs button{pointer-events:auto;background:rgba(0,0,0,.45);border-color:rgba(255,255,255,.25);color:#fff}
.modal-tabs button.on{background:#fff;color:#171310}
.nav-arrow{opacity:.95;width:46px;height:46px;box-shadow:0 6px 18px rgba(0,0,0,.28)}
.g-count{position:absolute;right:16px;bottom:14px;z-index:2;background:rgba(0,0,0,.55);backdrop-filter:blur(8px);color:#fff;font:500 12.5px var(--font-body);padding:6px 12px;border-radius:99px}
.g-full{position:absolute;left:16px;bottom:12px;z-index:2;width:38px;height:38px;border-radius:50%;background:rgba(0,0,0,.55);backdrop-filter:blur(8px);color:#fff;display:grid;place-items:center;transition:.2s}
.g-full:hover{background:rgba(0,0,0,.8)}
.thumbs{position:static;bottom:auto;display:flex;gap:10px;overflow-x:auto;padding:12px 18px 14px;background:var(--paper);border-bottom:1px solid var(--line);scrollbar-width:thin}
.thumbs img{width:92px;height:64px;flex:none;border-radius:10px;opacity:.6;box-shadow:none}
.thumbs img.on{opacity:1;border-color:var(--accent)}
.pano-rooms{bottom:16px}
.pano-hint{bottom:64px}
.lb-nav{position:absolute;top:50%;transform:translateY(-50%);width:52px;height:52px;border-radius:50%;background:rgba(255,255,255,.12);color:#fff;display:grid;place-items:center;transition:.2s}
.lb-nav:hover{background:rgba(255,255,255,.28)}
.lb-nav svg{font-size:24px}
.lb-nav.prev{left:20px}
.lb-nav.next{right:20px}
.lb-count{position:absolute;bottom:22px;left:50%;transform:translateX(-50%);color:#fff;font:500 13px var(--font-body);background:rgba(255,255,255,.14);padding:6px 14px;border-radius:99px}
@media(max-width:760px){
  .stage{aspect-ratio:4/3}
  .modal-tabs{top:12px;left:12px}
  .nav-arrow{width:38px;height:38px}
  .thumbs{padding:10px 14px}
  .thumbs img{width:72px;height:52px}
  .hero-mosaic{gap:10px}
  .tile-label b{font-size:15px}
  .lb-nav{width:42px;height:42px}
}
</style>
</head>"""),
]

REGEX = [
("Hero: contenedor del mosaico",
 r'<div class="hero-img hero-img-1" id="hero-img-1"></div>\s*<div class="hero-img hero-img-2" id="hero-img-2"></div>',
 '<div class="hero-mosaic" id="hero-mosaic" aria-label="Fachadas de las 4 casas"></div>'),
("Hero: render de las 4 fachadas",
 r'\$\("#hero-img-1"\)\.style\.backgroundImage = .*\n\$\("#hero-img-2"\)\.style\.backgroundImage = .*',
 '''$("#hero-mosaic").innerHTML = HOUSES.map((c, i) => `
  <a class="mosaic-tile" href="#casa-${c.id}" aria-label="Ver ${c.n}">
    <img src="${pick(c.ext,0,c.n,c.hue)}" alt="Fachada de ${c.n}" ${i < 2 ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">
    <span class="tile-label"><b>${c.n}</b><small>${money(c.price)}</small></span>
  </a>`).join("");'''),
]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    f = pathlib.Path(args[0] if args else "index.html")
    out = f.read_text(encoding="utf-8")
    shutil.copy(f, f.with_suffix(".bak2.html"))
    ok = 0
    for name, old, new in PATCHES:
        if out.count(old) != 1:
            print(f"✗ {name}: encontrado {out.count(old)} veces, se omite"); continue
        out = out.replace(old, new); ok += 1; print(f"✓ {name}")
    for name, pat, new in REGEX:
        out, n = re.subn(pat, lambda m: new, out)
        if n != 1:
            print(f"✗ {name}: encontrado {n} veces (revisa)"); continue
        ok += 1; print(f"✓ {name}")
    f.write_text(out, encoding="utf-8")
    print(f"\nListo. {ok}/{len(PATCHES) + len(REGEX)} cambios. Respaldo: {f.with_suffix('.bak2.html').name}")

if __name__ == "__main__":
    main()