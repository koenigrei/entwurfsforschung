// Bild vor dem Hochladen verkleinern: längste Kante höchstens maxKante; JPEG mit Qualität 0,85, PNG nur mit echter Transparenz
// bleibt PNG (ein deckendes PNG wird JPEG), WebP bleibt WebP. Ein kleines JPEG oder WebP (höchstens 4,5 MB) geht unverändert hoch.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
const ERLAUBT = { 'image/jpeg': ['image/jpeg', 'jpg'], 'image/png': ['image/png', 'png'], 'image/webp': ['image/webp', 'webp'] };
const UNVERAENDERT_BIS = 4.5 * 1024 * 1024;

function blobAusCanvas(canvas, typ, qualitaet) {
  return new Promise((ok, fehl) => canvas.toBlob((b) => (b ? ok(b) : fehl(new Error('Bild konnte nicht umgewandelt werden'))), typ, qualitaet));
}

export function hatTransparenz(canvas) {
  const d = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
  for (let i = 3; i < d.length; i += 4) if (d[i] < 255) return true;
  return false;
}

export async function verkleinern(datei, maxKante = 2000) {
  const stamm = (datei.name || 'bild').replace(/\.[^.]*$/, '') || 'bild';
  let bitmap;
  try {
    bitmap = await createImageBitmap(datei);
  } catch (e) {
    throw new Error('Dieses Bild lässt sich nicht lesen (erlaubt: JPEG, PNG, WebP).');
  }
  try {
    const faktor = Math.min(1, maxKante / Math.max(bitmap.width, bitmap.height));
    const bekannt = ERLAUBT[datei.type];
    if (faktor === 1 && bekannt && datei.type !== 'image/png' && datei.size <= UNVERAENDERT_BIS) return { blob: datei, name: stamm + '.' + bekannt[1] };
    let [typ, endung] = bekannt || ERLAUBT['image/jpeg'];
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(bitmap.width * faktor));
    canvas.height = Math.max(1, Math.round(bitmap.height * faktor));
    const g = canvas.getContext('2d');
    if (typ === 'image/jpeg') { g.fillStyle = '#fff'; g.fillRect(0, 0, canvas.width, canvas.height); }   // JPEG kennt keine Transparenz
    g.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    if (typ === 'image/png' && !hatTransparenz(canvas)) [typ, endung] = ERLAUBT['image/jpeg'];   // deckendes PNG: als JPEG deutlich kleiner
    return { blob: await blobAusCanvas(canvas, typ, typ === 'image/png' ? undefined : 0.85), name: stamm + '.' + endung };
  } finally {
    if (bitmap.close) bitmap.close();
  }
}
