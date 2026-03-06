import { describe, it, expect } from 'vitest';
import { randomColor, normalizeRect, pctX, pctY, ANNOTATION_COLORS, MIN_RECT_SIZE } from './drawing.js';
import { statusLabel, statusClass } from './utils.js';

describe('drawing utilities', () => {
  it('randomColor returns a color from the palette', () => {
    for (let i = 0; i < 20; i++) {
      expect(ANNOTATION_COLORS).toContain(randomColor());
    }
  });

  it('normalizeRect handles any drag direction', () => {
    expect(normalizeRect({ x: 100, y: 200 }, { x: 50, y: 300 }))
      .toEqual({ x: 50, y: 200, w: 50, h: 100 });

    expect(normalizeRect({ x: 10, y: 10 }, { x: 20, y: 20 }))
      .toEqual({ x: 10, y: 10, w: 10, h: 10 });
  });

  it('pctX/pctY compute percentages', () => {
    const img = { naturalWidth: 1000, naturalHeight: 2000 };
    expect(pctX(500, img)).toBe(50);
    expect(pctY(500, img)).toBe(25);
  });

  it('pctX/pctY return 0 when imgEl is null', () => {
    expect(pctX(100, null)).toBe(0);
    expect(pctY(100, null)).toBe(0);
  });

  it('MIN_RECT_SIZE is 5', () => {
    expect(MIN_RECT_SIZE).toBe(5);
  });
});

describe('status utilities', () => {
  it('statusLabel maps known statuses', () => {
    expect(statusLabel('new')).toBe('New');
    expect(statusLabel('in_progress')).toBe('In Progress');
    expect(statusLabel('completed')).toBe('Completed');
  });

  it('statusLabel returns raw value for unknown status', () => {
    expect(statusLabel('unknown')).toBe('unknown');
  });

  it('statusClass maps known statuses', () => {
    expect(statusClass('new')).toBe('status-new');
    expect(statusClass('in_progress')).toBe('status-progress');
    expect(statusClass('completed')).toBe('status-done');
  });

  it('statusClass returns empty string for unknown', () => {
    expect(statusClass('unknown')).toBe('');
  });
});
