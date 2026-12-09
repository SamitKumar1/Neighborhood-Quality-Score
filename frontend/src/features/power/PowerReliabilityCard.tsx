import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';

interface PowerReliabilityCardProps {
  localityName?: string;
}

export const PowerReliabilityCard: React.FC<PowerReliabilityCardProps> = ({
  localityName,
}) => (
  <Card
    title="Power Reliability"
    subtitle={
      localityName
        ? `Intended V1 indicator scope for ${localityName}`
        : 'Intended product indicator'
    }
    action={<Badge tone="unavailable">Unavailable</Badge>}
    className="border-dashed bg-slate-50/70"
  >
    <div className="space-y-3 text-xs text-slate-700 leading-relaxed">
      <p className="font-semibold text-slate-900">
        Status: Not yet available — data collection and methodology pending.
      </p>
      <p>
        Regional electricity distribution utilities publish ad-hoc planned shutdown
        notices without structured historical archives or unplanned feeder fault and
        outage-duration logs, and regulatory reports are aggregated at DISCOM level
        rather than locality level.
      </p>
      <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-[11px] text-slate-600">
        <p>
          <strong>Integrity Policy:</strong> No assumed outage frequency, duration, or
          reliability percentage is displayed. Future activation requires separate
          data collection, validation, and methodology approval.
        </p>
      </div>
    </div>
  </Card>
);
