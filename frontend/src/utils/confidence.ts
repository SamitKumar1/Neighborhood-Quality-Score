import type { BadgeTone } from '../components/common/Badge';

export function confidenceToTone(confidence?: string): BadgeTone {
  const c = (confidence || '').toLowerCase();
  if (c === 'high') return 'high';
  if (c === 'medium') return 'medium';
  if (c === 'low') return 'low';
  return 'neutral';
}
