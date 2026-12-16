// Menú superior común a todo el sitio (páginas Jekyll y ejemplos).
(() => {
  const root = new URL("..", document.currentScript.src).href;
  const links = [
    ["Edición 2026", "https://sites.google.com/upr.edu/dhhub/inicio", []],
    ["Programa 2027", "PROGRAMA.html", ["PROGRAMA.html", "2027/"]],
    ["Ejemplos", "ejemplos/", ["ejemplos/"]],
  ];
  const here = location.href.replace(root, "");

  const style = document.createElement("style");
  style.textContent = `
    :root { --nav-h: 48px; }
    .site-nav { position: sticky; top: 0; z-index: 3000; height: var(--nav-h);
      display: flex; align-items: center; gap: 4px; padding: 0 20px;
      background: #1d2433; font: 500 14px/1 "Inter", system-ui, -apple-system, "Segoe UI", sans-serif; }
    .site-nav a { color: #cfd5e1; text-decoration: none; padding: 8px 10px; border-radius: 6px; white-space: nowrap; }
    .site-nav a:hover { color: #fff; background: rgba(255,255,255,.08); }
    .site-nav a[aria-current] { color: #fff; box-shadow: inset 0 -2px 0 #2dd4bf; border-radius: 0; }
    .site-nav .brand { color: #fff; font-weight: 700; margin-right: auto; padding-left: 0; }
    @media (max-width: 520px) { .site-nav { padding: 0 8px; font-size: 13px; } .site-nav a { padding: 8px 6px; } }
    body.full .site-nav { position: fixed; left: 0; right: 0; }
    body.full .leaflet-container { top: var(--nav-h) !important; }
    body.full .overlay-panel { margin-top: var(--nav-h); }
  `;
  document.head.append(style);

  const nav = document.createElement("nav");
  nav.className = "site-nav";
  nav.setAttribute("aria-label", "Sitio");
  nav.innerHTML = `<a class="brand" href="${root}">DH Hub</a>` + links.map(([label, href, match]) =>
    `<a href="${new URL(href, root)}"${match.some(m => here.startsWith(m)) ? ' aria-current="page"' : ""}${href.startsWith("http") ? ' target="_blank" rel="noopener"' : ""}>${label}</a>`
  ).join("");
  document.body.prepend(nav);
  // Los mapas a pantalla completa (Leaflet) recalculan su tamaño al encoger el contenedor.
  if (document.body.classList.contains("full")) dispatchEvent(new Event("resize"));
})();
