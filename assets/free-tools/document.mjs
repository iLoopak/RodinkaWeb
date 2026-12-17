const paper = {a4: [210, 297], a5: [148, 210], a6: [105, 148]};
const maxCanvasPixels = 9_000_000;
let pdfLibrary;

export function paperSize(size, orientation = 'portrait') {
  if (!Object.hasOwn(paper, size)) throw new RangeError('paper_size');
  if (!['portrait', 'landscape'].includes(orientation)) throw new RangeError('orientation');
  const [short, long] = paper[size];
  return orientation === 'landscape' ? {width: long, height: short} : {width: short, height: long};
}

export function translatedGraphics(g, x, y) {
  return {
    ...g,
    rect(px, py, width, height, color) { g.rect(x + px, y + py, width, height, color); },
    circle(px, py, radius, color) { g.circle(x + px, y + py, radius, color); },
    line(x1, y1, x2, y2, color, weight) { g.line(x + x1, y + y1, x + x2, y + y2, color, weight); },
    polygon(points, color) { g.polygon(points.map(([px, py]) => [x + px, y + py]), color); },
    text(value, px, py, style) { g.text(value, x + px, y + py, style); },
    image(photo, px, py, width, height) { return g.image(photo, x + px, y + py, width, height); },
  };
}

export function trimMarks(g, x, y, width, height, gap = 1.5, length = 3) {
  for (const directionX of [-1, 1]) {
    for (const directionY of [-1, 1]) {
      const cornerX = directionX < 0 ? x : x + width;
      const cornerY = directionY < 0 ? y : y + height;
      g.line(cornerX + directionX * gap, cornerY, cornerX + directionX * (gap + length), cornerY, '#222222');
      g.line(cornerX, cornerY + directionY * gap, cornerX, cornerY + directionY * (gap + length), '#222222');
    }
  }
}

function validatePage(page) {
  for (const dimension of [page.width, page.height]) {
    if (!Number.isFinite(dimension) || dimension < 10 || dimension > 420) throw new RangeError('page_size');
  }
}

function canvasBlob(canvas, type, quality) {
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => blob ? resolve(blob) : reject(new Error('export_failed')), type, quality);
  });
}

export async function renderCanvas(page, dpi = 96) {
  validatePage(page);
  if (!Number.isFinite(dpi) || dpi <= 0) throw new RangeError('dpi');
  const scale = Math.min(dpi / 25.4, Math.sqrt(maxCanvasPixels / (page.width * page.height)));
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.floor(page.width * scale));
  canvas.height = Math.max(1, Math.floor(page.height * scale));
  if (document.fonts) await document.fonts.load('500 16px Manrope');
  const ctx = canvas.getContext('2d', {alpha: false});
  ctx.scale(canvas.width / page.width, canvas.height / page.height);
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, page.width, page.height);
  ctx.textBaseline = 'alphabetic';

  await page.draw({
    rect(x, y, width, height, color) {
      ctx.fillStyle = color;
      ctx.fillRect(x, y, width, height);
    },
    line(x1, y1, x2, y2, color, width = 0.25) {
      ctx.strokeStyle = color;
      ctx.lineWidth = width;
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();
    },
    polygon(points, color) {
      ctx.beginPath();
      ctx.moveTo(...points[0]);
      for (const point of points.slice(1)) ctx.lineTo(...point);
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();
    },
    circle(x, y, radius, color) {
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, 2 * Math.PI);
      ctx.fillStyle = color;
      ctx.fill();
    },
    measure(value, size) {
      ctx.font = `500 ${size}px Manrope, sans-serif`;
      return ctx.measureText(value).width;
    },
    text(value, x, y, {size, color, align = 'left'}) {
      ctx.font = `500 ${size}px Manrope, sans-serif`;
      ctx.fillStyle = color;
      ctx.textAlign = align;
      ctx.fillText(value, x, y);
    },
    async image(photo, x, y, width, height) {
      ctx.drawImage(photo, x, y, width, height);
    },
  }, {dpi});
  return canvas;
}

export async function exportPng(page, dpi = 300) {
  const canvas = await renderCanvas(page, dpi);
  try {
    return await canvasBlob(canvas, 'image/png');
  } finally {
    canvas.width = canvas.height = 1;
  }
}

async function loadPdfLibrary() {
  if (!pdfLibrary) {
    pdfLibrary = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = new URL('./vendor/jspdf-4.2.1.js', import.meta.url).href;
      const failed = () => {
        script.remove();
        pdfLibrary = undefined;
        reject(new Error('export_failed'));
      };
      script.onload = () => globalThis.jspdf?.jsPDF ? resolve(globalThis.jspdf.jsPDF) : failed();
      script.onerror = failed;
      document.head.append(script);
    });
  }
  return pdfLibrary;
}

export async function exportPdf(pages, {signal, onProgress = () => {}, eagerImages = false} = {}) {
  if (!pages.length) throw new RangeError('pages');
  pages.forEach(validatePage);
  signal?.throwIfAborted();
  const [JsPdf, {default: font}] = await Promise.all([
    loadPdfLibrary(), import('./vendor/manrope-500.mjs'),
  ]);
  const dimensions = ({width, height}) => [width, height];
  const orientation = ({width, height}) => width > height ? 'landscape' : 'portrait';
  const pdf = new JsPdf({
    unit: 'mm', format: dimensions(pages[0]), orientation: orientation(pages[0]),
    compress: true, putOnlyUsedFonts: true,
  });
  pdf.addFileToVFS('Manrope.ttf', font);
  pdf.addFont('Manrope.ttf', 'Manrope', 'normal');
  pdf.setFont('Manrope', 'normal');

  function setText(value, size) {
    for (const character of value) {
      if (!pdf.getFont().metadata.characterToGlyph(character.codePointAt(0))) {
        throw new Error('unsupported_text');
      }
    }
    pdf.setFontSize(size * 72 / 25.4);
  }

  const draw = {
    rect(x, y, width, height, color) {
      pdf.setFillColor(color).rect(x, y, width, height, 'F');
    },
    line(x1, y1, x2, y2, color, width = 0.25) {
      pdf.setDrawColor(color).setLineWidth(width).line(x1, y1, x2, y2);
    },
    polygon(points, color) {
      const [[x, y]] = points;
      const segments = points.slice(1).map(([nextX, nextY], index) => [
        nextX - points[index][0], nextY - points[index][1],
      ]);
      pdf.setFillColor(color).lines(segments, x, y, [1, 1], 'F', true);
    },
    circle(x, y, radius, color) {
      pdf.setFillColor(color).circle(x, y, radius, 'F');
    },
    measure(value, size) {
      setText(value, size);
      return pdf.getTextWidth(value);
    },
    text(value, x, y, {size, color, align = 'left'}) {
      setText(value, size);
      pdf.setTextColor(color).text(value, x, y, {align});
    },
    async image(photo, x, y, width, height) {
      // Small, bounded illustrations in an embedded editor can be encoded directly:
      // deferred canvas callbacks may be paused in a mobile/hidden frame.
      if (eagerImages) {
        const jpeg = photo.toDataURL('image/jpeg', 0.9);
        if (!jpeg.startsWith('data:image/jpeg;base64,')) throw new Error('export_failed');
        pdf.addImage(jpeg, 'JPEG', x, y, width, height);
        return;
      }
      const blob = await canvasBlob(photo, 'image/jpeg', 0.9);
      pdf.addImage(new Uint8Array(await blob.arrayBuffer()), 'JPEG', x, y, width, height);
    },
  };
  for (const [index, page] of pages.entries()) {
    signal?.throwIfAborted();
    if (index) pdf.addPage(dimensions(page), orientation(page));
    await page.draw(draw, {dpi: 300, signal});
    onProgress(index + 1, pages.length);
    await new Promise((resolve) => setTimeout(resolve, 0));
  }
  signal?.throwIfAborted();
  return pdf.output('blob');
}

export function wrapText(draw, value, size, maxWidth) {
  const lines = [];
  for (const paragraph of value.normalize('NFC').replace(/\r\n?/g, '\n').split('\n')) {
    let line = '';
    for (const word of paragraph.trim().split(/\s+/)) {
      const next = line ? `${line} ${word}` : word;
      if (draw.measure(next, size) <= maxWidth) {
        line = next;
        continue;
      }
      if (line) lines.push(line);
      line = '';
      for (const character of word) {
        if (line && draw.measure(line + character, size) > maxWidth) {
          lines.push(line);
          line = '';
        }
        line += character;
      }
    }
    lines.push(line);
  }
  return lines;
}
