// Kleine Hilfe zum Bauen von DOM-Elementen ohne innerHTML (Inhalte kommen aus Nutzerdaten).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
export function el(tag, attribute, ...kinder) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attribute || {})) {
    if (v === false || v === null || v === undefined) continue;
    if (k === 'text') e.textContent = v;
    else if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const kind of kinder.flat()) {
    if (kind === null || kind === undefined || kind === false) continue;
    e.append(kind.nodeType ? kind : document.createTextNode(String(kind)));
  }
  return e;
}
