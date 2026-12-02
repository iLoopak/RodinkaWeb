const maxFileBytes = 32 * 1024 * 1024;
const maxSourcePixels = 50_000_000;
const maxCropPixels = 6_000_000;

export function coverCrop(sourceWidth, sourceHeight, width, height, {zoom = 1, x = 0.5, y = 0.5} = {}) {
  const scale = Math.max(width / sourceWidth, height / sourceHeight) * Math.max(1, zoom);
  const cropWidth = width / scale;
  const cropHeight = height / scale;
  const position = (value) => Math.min(1, Math.max(0, value));
  return {
    x: (sourceWidth - cropWidth) * position(x),
    y: (sourceHeight - cropHeight) * position(y),
    width: cropWidth,
    height: cropHeight,
  };
}

async function decodePhoto(file) {
  if (!file.size || file.size > maxFileBytes) throw new Error('too_large');
  // SVG is intentionally excluded. Browsers can decode their other local image formats.
  if (!/^image\/(?:jpeg|png|webp|avif|gif|bmp|heic|heif|tiff|x-ms-bmp)$/.test(file.type)
      && (file.type || !/\.(?:jpe?g|png|webp|avif|gif|bmp|heic|heif|tiff?)$/i.test(file.name))) {
    throw new Error('image_decode');
  }
  const url = URL.createObjectURL(file);
  const image = new Image();
  try {
    image.src = url;
    await image.decode();
    if (image.naturalWidth * image.naturalHeight > maxSourcePixels) throw new Error('too_large');
    return {image, release() { image.removeAttribute('src'); URL.revokeObjectURL(url); }};
  } catch (error) {
    image.removeAttribute('src');
    URL.revokeObjectURL(url);
    throw new Error(error.message === 'too_large' ? 'too_large' : 'image_decode');
  }
}

export function cropPhotoSource(image, sourceWidth, sourceHeight, width, height,
  {fit = 'cover', background = '#ffffff', ...position} = {}) {
  if (!Number.isInteger(width) || !Number.isInteger(height) || width < 1 || height < 1
      || width * height > maxCropPixels) throw new RangeError('crop_size');
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const graphics = canvas.getContext('2d');
  graphics.fillStyle = background;
  graphics.fillRect(0, 0, width, height);
  if (fit === 'contain') {
    const scale = Math.min(width / sourceWidth, height / sourceHeight);
    const drawnWidth = sourceWidth * scale;
    const drawnHeight = sourceHeight * scale;
    graphics.drawImage(image, (width - drawnWidth) / 2, (height - drawnHeight) / 2, drawnWidth, drawnHeight);
    return {canvas, lowResolution: scale > 1};
  }
  const crop = coverCrop(sourceWidth, sourceHeight, width, height, position);
  graphics.drawImage(image, crop.x, crop.y, crop.width, crop.height, 0, 0, width, height);
  return {canvas, lowResolution: crop.width < width || crop.height < height};
}

export async function cropPhoto(file, width, height, options) {
  const {image, release} = await decodePhoto(file);
  try {
    return cropPhotoSource(image, image.naturalWidth, image.naturalHeight, width, height, options);
  } finally {
    release();
  }
}

export async function preparePhotoPreview(file, maxSide = 1200) {
  const {image, release} = await decodePhoto(file);
  try {
    const {naturalWidth: width, naturalHeight: height} = image;
    const scale = Math.min(1, maxSide / Math.max(width, height));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(width * scale));
    canvas.height = Math.max(1, Math.round(height * scale));
    canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
    return {canvas, width, height};
  } finally {
    release();
  }
}
