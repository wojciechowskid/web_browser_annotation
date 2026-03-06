export const ANNOTATION_COLORS = ['#e53935','#8e24aa','#1e88e5','#00897b','#f4511e','#6d4c41','#3949ab','#00acc1','#7cb342','#c0ca33'];
export const MIN_RECT_SIZE = 5;

export function randomColor() {
  return ANNOTATION_COLORS[Math.floor(Math.random() * ANNOTATION_COLORS.length)];
}

export function toImageCoords(e, imgEl) {
  const rect = imgEl.getBoundingClientRect();
  const scaleX = imgEl.naturalWidth / imgEl.clientWidth;
  const scaleY = imgEl.naturalHeight / imgEl.clientHeight;
  return {
    x: Math.round((e.clientX - rect.left) * scaleX),
    y: Math.round((e.clientY - rect.top) * scaleY),
  };
}

export function normalizeRect(a, b) {
  return {
    x: Math.min(a.x, b.x),
    y: Math.min(a.y, b.y),
    w: Math.abs(b.x - a.x),
    h: Math.abs(b.y - a.y),
  };
}

export function pctX(x, imgEl) {
  return imgEl ? (x / imgEl.naturalWidth) * 100 : 0;
}

export function pctY(y, imgEl) {
  return imgEl ? (y / imgEl.naturalHeight) * 100 : 0;
}
