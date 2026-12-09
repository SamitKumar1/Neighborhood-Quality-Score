import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import type { LocalitySummary } from '../../types/api';
import { confidenceToTone } from '../../utils/confidence';

interface ComparisonSelectorProps {
  allLocalities: LocalitySummary[];
  selectedIds: string[];
  onChangeSelection: (nextIds: string[]) => void;
}

export const ComparisonSelector: React.FC<ComparisonSelectorProps> = ({
  allLocalities,
  selectedIds,
  onChangeSelection,
}) => {
  const toggleLocality = (code: string) => {
    const exists = selectedIds.includes(code);
    if (exists) {
      onChangeSelection(selectedIds.filter((id) => id !== code));
    } else if (selectedIds.length < 5) {
      onChangeSelection([...selectedIds, code]);
    }
  };

  return (
    <Card
      title="Select Localities to Compare (2 to 5 Canonical Pilot Localities)"
      subtitle="Uses canonical backend locality identifiers without creating alternative coordinates or rankings."
      action={
        <div className="flex flex-wrap gap-1.5">
          <Button
            size="sm"
            variant="secondary"
            onClick={() => onChangeSelection(allLocalities.slice(0, 3).map((l) => l.locality_code))}
          >
            Select 3
          </Button>
          <Button
            size="sm"
            variant="secondary"
            onClick={() => onChangeSelection(allLocalities.slice(0, 5).map((l) => l.locality_code))}
          >
            Select All ({Math.min(5, allLocalities.length)})
          </Button>
        </div>
      }
    >
      <div className="space-y-3">
        <div className="flex flex-wrap gap-2">
          {allLocalities.map((loc) => {
            const active = selectedIds.includes(loc.locality_code);
            return (
              <button
                key={loc.locality_code}
                type="button"
                onClick={() => toggleLocality(loc.locality_code)}
                className={`inline-flex items-center gap-2 px-3 py-2 rounded-lg border text-xs font-medium transition-colors cursor-pointer ${
                  active
                    ? 'bg-[#1e3a5f] text-white border-[#1e3a5f]'
                    : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-50'
                }`}
              >
                <span>{active ? '✓' : '+'}</span>
                <span>{loc.name}</span>
                <Badge tone={active ? 'neutral' : confidenceToTone(loc.coordinate_confidence)}>
                  {loc.coordinate_confidence}
                </Badge>
              </button>
            );
          })}
        </div>

        <p className="text-[11px] text-slate-500">
          Selected: <strong>{selectedIds.length}</strong> of 5 maximum
          {selectedIds.length < 2 && (
            <span className="text-amber-700 font-semibold ml-2">
              — Select at least 2 localities to run a side-by-side comparison.
            </span>
          )}
        </p>
      </div>
    </Card>
  );
};
