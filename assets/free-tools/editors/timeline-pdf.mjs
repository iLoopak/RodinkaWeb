const FORMATS = Object.freeze({a4: [210, 297], a3: [297, 420]});
const MM_TO_PT = 72 / 25.4;
let pdfLibrary;

function loadPdfLibrary() {
  if (globalThis.jspdf?.jsPDF) return Promise.resolve(globalThis.jspdf.jsPDF);
  if (!pdfLibrary) {
    pdfLibrary = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = new URL('../vendor/jspdf-4.2.1.js', import.meta.url).href;
      const fail = () => {
        script.remove();
        pdfLibrary = undefined;
        reject(new Error('timeline_pdf_unavailable'));
      };
      script.onload = () => globalThis.jspdf?.jsPDF ? resolve(globalThis.jspdf.jsPDF) : fail();
      script.onerror = fail;
      document.head.append(script);
    });
  }
  return pdfLibrary;
}

const visible = (paint) => Boolean(paint && paint !== 'none');

export async function exportTimelinePdf(scene, paper = 'a4') {
  if (!Object.hasOwn(FORMATS, paper)) throw new RangeError('paper_size');
  const {width, height, items} = scene;
  const landscape = width === 297 && height === 210;
  if (!landscape && (width !== 210 || height !== 297)) throw new RangeError('scene_size');
  const [short, long] = FORMATS[paper];
  const format = landscape ? [long, short] : [short, long];
  const scale = Math.min(format[0] / width, format[1] / height);
  const x = (n) => (format[0] - width * scale) / 2 + n * scale;
  const y = (n) => (format[1] - height * scale) / 2 + n * scale;
  const [JsPdf, {default: manrope}, {default: sacramento}] = await Promise.all([
    loadPdfLibrary(), import('../vendor/manrope-500.mjs'), import('../vendor/sacramento-regular.mjs'),
  ]);
  const pdf = new JsPdf({
    unit: 'mm', format, orientation: landscape ? 'landscape' : 'portrait',
    compress: true, putOnlyUsedFonts: true,
  });
  for (const [family, data] of [['Manrope', manrope], ['Sacramento', sacramento]]) {
    pdf.addFileToVFS(family + '.ttf', data);
    pdf.addFont(family + '.ttf', family, 'normal');
  }
  pdf.setProperties({title: 'Rodinná časová osa'});
  pdf.setLineCap('round');
  pdf.setLineJoin('round');

  for (const item of items) {
    const {fill, stroke} = item;
    if (item.kind === 'text') {
      if (!visible(fill) || !item.text) continue;
      const value = item.text.normalize('NFC');
      pdf.setFont(item.font === 'sacramento' ? 'Sacramento' : 'Manrope', 'normal');
      for (const character of value) {
        if (!pdf.getFont().metadata.characterToGlyph(character.codePointAt(0))) {
          throw new Error('unsupported_text');
        }
      }
      pdf.setFontSize(item.size * scale * MM_TO_PT);
      pdf.setTextColor(fill);
      pdf.text(value, x(item.x), y(item.y), {align: item.align || 'left'});
      continue;
    }
    const filled = visible(fill);
    const outlined = visible(stroke) && item.sw !== 0;
    if (!filled && !outlined) continue;
    if (filled) pdf.setFillColor(fill);
    if (outlined) pdf.setDrawColor(stroke).setLineWidth((item.sw ?? 0.3) * scale);
    const mode = filled ? (outlined ? 'FD' : 'F') : 'S';
    if (item.kind === 'rect') {
      const w = item.w * scale, h = item.h * scale;
      const radius = Math.max(0, Math.min(item.rx ?? 0, item.w / 2, item.h / 2)) * scale;
      if (radius) pdf.roundedRect(x(item.x), y(item.y), w, h, radius, radius, mode);
      else pdf.rect(x(item.x), y(item.y), w, h, mode);
    } else if (item.kind === 'circle') {
      pdf.circle(x(item.cx), y(item.cy), item.r * scale, mode);
    } else if (item.kind === 'path') {
      pdf.path(item.segs.map(([op, ...coords]) => {
        if (op === 'Z') return {op: 'h'};
        if (op !== 'M' && op !== 'L' && op !== 'C') throw new Error('invalid_path');
        return {op: op.toLowerCase(), c: coords.map((n, i) => i % 2 ? y(n) : x(n))};
      }));
      if (filled && outlined) pdf.fillStroke();
      else if (filled) pdf.fill();
      else pdf.stroke();
    } else {
      throw new Error('invalid_item');
    }
  }
  return pdf.output('blob');
}
