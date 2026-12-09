import React, { useMemo } from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import type { LocalityOverviewResponse } from '../../types/api';

interface ComparabilitySafeguardsCardProps {
  localities: LocalityOverviewResponse[];
}

interface SafeguardItem {
  title: string;
  severity: 'warning' | 'info';
  explanation: string;
}

export const ComparabilitySafeguardsCard: React.FC<ComparabilitySafeguardsCardProps> = ({
  localities,
}) => {
  const safeguards = useMemo<SafeguardItem[]>(() => {
    const items: SafeguardItem[] = [];

    const lowConfLocs = localities.filter(
      (l) => l.locality.coordinate_confidence.toLowerCase() === 'low',
    );
    const otherConfLocs = localities.filter(
      (l) => l.locality.coordinate_confidence.toLowerCase() !== 'low',
    );
    if (lowConfLocs.length > 0 && otherConfLocs.length > 0) {
      items.push({
        title: 'Geographic Reference Confidence Mismatch',
        severity: 'warning',
        explanation: `${lowConfLocs.map((l) => l.locality.name).join(', ')} uses a low-confidence OSM station proxy (node:6397652318) with no verified boundary, whereas ${otherConfLocs.map((l) => `${l.locality.name} (${l.locality.coordinate_confidence})`).join(', ')} have residential reference points. Buffer counts are not identically centered.`,
      });
    }

    const aqiStations = new Set(
      localities
        .map((l) => l.aqi_context.nearest_station?.station_code)
        .filter(Boolean),
    );
    const weakAqi = localities.filter(
      (l) => (l.aqi_context.nearest_station?.distance_km ?? 0) > 5,
    );
    if (weakAqi.length > 0 || aqiStations.size > 1) {
      items.push({
        title: 'AQI Station Coverage & Resolution Warning',
        severity: weakAqi.length > 0 ? 'warning' : 'info',
        explanation: `AQI values originate from nearest CPCB monitoring stations, not in-locality sensors.${weakAqi.length > 0 ? ` ${weakAqi.map((l) => `${l.locality.name} (${l.aqi_context.nearest_station?.distance_km} km)`).join(', ')} exceed 5 km station separation (weak coverage).` : ''} Station dates and pollutants must not be compared as direct ambient readings.`,
      });
    }

    items.push({
      title: 'Non-Comparable Macro Indicators (Crime & Real Estate)',
      severity: 'info',
      explanation:
        'Crime Context (Ghaziabad District & Metro City) and Eligible Real Estate Benchmarks (NHB RESIDEX Ghaziabad city HPI; RBI Delhi city HPI) apply at macro city/district levels — they cannot differentiate one Ghaziabad pilot locality from another.',
    });

    items.push({
      title: 'Distinct Units, Methodologies & Unavailability Safeguards',
      severity: 'info',
      explanation:
        'Sentinel-2 NDVI (% vegetated 10 m pixels) is independent from OSM green-space counts; hospitals and clinics remain separate; geodesic distances (km) are not road travel times; Water, Power, and 99acres asking prices remain marked Unavailable (never zero).',
    });

    return items;
  }, [localities]);

  return (
    <Card
      title="Comparability Safeguards & Non-Equivalence Notices"
      subtitle="Flags differences in geographic resolution, reference confidence, units, and coverage before comparing values."
      action={<Badge tone="medium">{safeguards.length} Active Notices</Badge>}
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs">
        {safeguards.map((s) => (
          <div
            key={s.title}
            className={`rounded-lg border p-3.5 space-y-1 ${
              s.severity === 'warning'
                ? 'border-amber-300 bg-amber-50/70 text-amber-950'
                : 'border-slate-200 bg-slate-50/70 text-slate-800'
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="font-semibold">{s.title}</span>
              <Badge tone={s.severity === 'warning' ? 'medium' : 'info'}>
                {s.severity === 'warning' ? 'Caution' : 'Methodology'}
              </Badge>
            </div>
            <p className="text-[11px] leading-relaxed opacity-90">{s.explanation}</p>
          </div>
        ))}
      </div>
    </Card>
  );
};
