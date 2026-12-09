import type { BadgeTone } from '../../components/common/Badge';

const STATUS_LABELS: Record<string, string> = {
  proposed: 'Proposed',
  announced: 'Announced',
  approved: 'Approved',
  land_acquisition: 'Land Acquisition',
  under_construction: 'Under Construction',
  testing: 'Testing',
  operational: 'Operational',
  on_hold: 'On Hold',
  cancelled: 'Cancelled',
  unverified: 'Unverified',
};

export function formatProjectStatus(status: string): string {
  const key = status.toLowerCase();
  return STATUS_LABELS[key] || `Unverified (${status})`;
}

export function projectStatusToTone(status: string): BadgeTone {
  switch (status.toLowerCase()) {
    case 'operational':
      return 'high';
    case 'testing':
    case 'under_construction':
    case 'approved':
      return 'info';
    case 'proposed':
    case 'announced':
    case 'land_acquisition':
    case 'on_hold':
      return 'medium';
    case 'cancelled':
      return 'low';
    default:
      return 'unavailable';
  }
}

export function formatVerificationDate(isoString?: string | null): string {
  if (!isoString) return 'Not verified';
  return isoString.slice(0, 10);
}
