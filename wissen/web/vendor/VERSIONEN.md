# Bibliotheken (lokal, kein CDN)

Geholt mit `npm pack <name>` in einem Scratch-Ordner; kopiert wurden nur die genannten Dateien, unverändert.
Diese Datei ist Dokumentation und wird nicht auf den Server hochgeladen.

| Datei | Paket | Version | Lizenz | Quelle |
|---|---|---|---|---|
| `cytoscape.min.js` | cytoscape (`dist/cytoscape.min.js`) | 3.35.1 | MIT | https://www.npmjs.com/package/cytoscape |
| `cytoscape-fcose.js` | cytoscape-fcose (`cytoscape-fcose.js`) | 2.2.0 | MIT | https://www.npmjs.com/package/cytoscape-fcose |
| `cose-base.js` | cose-base (`cose-base.js`), Abhängigkeit von fcose | 2.2.0 | MIT | https://www.npmjs.com/package/cose-base |
| `layout-base.js` | layout-base (`layout-base.js`), Abhängigkeit von cose-base | 2.0.1 | MIT | https://www.npmjs.com/package/layout-base |
| `marked.min.js` | marked (`lib/marked.umd.js`, umbenannt) | 18.4.1 | MIT | https://www.npmjs.com/package/marked |
| `purify.min.js` | dompurify (`dist/purify.min.js`) | 3.5.1 | MPL-2.0 oder Apache-2.0 (Doppellizenz) | https://www.npmjs.com/package/dompurify |

Ladereihenfolge im Browser (UMD, globale Namen): `layout-base.js`, `cose-base.js`, `cytoscape.min.js`, `cytoscape-fcose.js`; `marked.min.js` (global `marked`); `purify.min.js` (global `DOMPurify`).
