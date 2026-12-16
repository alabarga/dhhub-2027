# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Not a software project: there's no build, lint, or test tooling. It's a document workspace for **DH Hub**, the first Digital Humanities center in the Hispanic Caribbean (UPR, a continuation of UPR Caribe Digital). Content is in Spanish. Write in Spanish unless asked otherwise.

## Context

- DH Hub works in a **post-custodial** model: community organizations own and manage their own archives, and the Hub supports them through horizontal, non-extractive collaboration. Keep this framing in any material you produce.
- There are three lines of work: (1) a 4-day **Summer Institute** where participants develop a digital-project *micropropuesta*, (2) a year-long **Residency Program** for 4 selected projects, (3) an open collaborative space.
- Every cohort through 2029 is about the environment, and each year pairs a theme with a medium:
  - **2026**: land rights and food sovereignty, in **sound** ("Habitar la tierra: Sonoridades de un archivo vivo"). The day-by-day schedule is in `PROGRAMA_2026.md`.
  - **2027** (in planning): climate justice, with non-human living beings as subjects and **digital visualizations** as the medium ("Archivo climático invisible: Paisajes de la memoria en transformación"). `README.md` lists the candidate community groups and the visualization references.

## Layout

The folder is a public GitHub Pages site (repo `alabarga/dhhub-2027`, Jekyll with the default theme), published as the 2027 proposal.

- `README.md`: the site's home page (project overview, 2027 links, example thumbnails).
- `PROGRAMA.md`: the 2027 Summer Institute program. `PROGRAMA_2026.md` is the 2026 one.
- `2026/README.md`: summaries of the 2026 micropropuestas. The source `.pptx`/`.pdf` files stay local and are git-ignored: they belong to the groups and must not be published. They all follow the DH Hub template whose sections define the micropropuesta structure, so use them as the model for 2027 material.
- `2027/README.md`: profiles of the candidate groups (what data and visualizations each already has), with images in `2027/img/`.
- `ejemplos/`: static D3/Leaflet prototypes with no build step. Each `<slug>/` has `index.html`, local `data/`, a stdlib `obtener_datos.py` to re-download the data, a `preview.png` screenshot and a `thumb.jpg` for the gallery (`ejemplos/index.html`). Pages share `ejemplos/assets/style.css` and must use relative paths, since the site lives under a subpath.
- `assets/nav.js`: the site-wide top menu, defined once. Both `_layouts/default.html` (Markdown pages) and every example page load it; full-screen map pages use `body.full`.

## Working notes

- Preview examples with `python3 -m http.server` from the repo root, and screenshot them with headless Chrome (`--headless=new --screenshot`). Markdown pages only render on GitHub Pages: Jekyll isn't installed locally.
- The python.org Python here has no CA certificates. Run the data scripts with `SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py`.
- Web search goes through the Brave MCP on the free plan, so keep queries few and sequential.
