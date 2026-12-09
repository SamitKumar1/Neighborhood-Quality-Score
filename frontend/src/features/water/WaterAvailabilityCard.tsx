import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';

interface WaterAvailabilityCardProps {
  localityName?: string;
}

export const WaterAvailabilityCard: React.FC<WaterAvailabilityCardProps> = ({
  localityName,
}) => (
  <Card
    title="Water Availability"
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
        No verified, historical, locality-level municipal water supply duration,
        pressure, or groundwater quality time-series dataset exists for the pilot
        localities. Public municipal portals currently expose administrative billing
        details rather than telemetry or service-reliability logs.
      </p>
      <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-[11px] text-slate-600">
        <p>
          <strong>Integrity Policy:</strong> Missing indicators are never imputed as
          zero or estimated from unverified hearsay. Future activation requires separate
          source collection, validation, and methodology approval.
        </p>
      </div>
    </div>
  </Card>
);
