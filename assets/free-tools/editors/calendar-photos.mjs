import {coverCrop, cropPhoto, cropPhotoSource, preparePhotoPreview} from '../photos.mjs';

export function calendarPhotoRenderer(reportQuality) {
  let queue = Promise.resolve();
  let cached;

  function releasePreview() {
    if (cached) cached.canvas.width = cached.canvas.height = 1;
    cached = undefined;
  }

  window.addEventListener('pagehide', (event) => {
    if (!event.persisted) releasePreview();
  });

  return {
    releasePreview,
    picture(photo, {label, isCurrent} = {}) {
      if (!photo) return undefined;
      const {file, ...position} = photo;
      return (graphics, {dpi, signal}, box) => {
        const job = queue.then(async () => {
          signal?.throwIfAborted();
          if (isCurrent && !isCurrent()) return;
          const pixels = (dimension) => Math.round(dimension * dpi / 25.4);
          let bitmap;
          try {
            if (isCurrent) {
              if (cached?.file !== file) {
                releasePreview();
                const prepared = await preparePhotoPreview(file);
                if (!isCurrent()) {
                  prepared.canvas.width = prepared.canvas.height = 1;
                  return;
                }
                cached = {...prepared, file};
              }
              if (!isCurrent()) return;
              const {canvas: source, width, height} = cached;
              const crop = coverCrop(width, height, box.width, box.height, position);
              const quality = Math.floor(Math.min(crop.width / box.width, crop.height / box.height) * 25.4);
              reportQuality(quality);
              bitmap = cropPhotoSource(source, source.width, source.height, pixels(box.width), pixels(box.height), position);
            } else {
              bitmap = await cropPhoto(file, pixels(box.width), pixels(box.height), position);
            }
            signal?.throwIfAborted();
            await graphics.image(bitmap.canvas, box.x, box.y, box.width, box.height);
          } catch (error) {
            error.pageLabel = label;
            throw error;
          } finally {
            if (bitmap) bitmap.canvas.width = bitmap.canvas.height = 1;
          }
        });
        queue = job.catch(() => {});
        return job;
      };
    },
  };
}
