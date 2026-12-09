import React from 'react';
import { Link } from 'react-router-dom';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { Button } from '../../components/common/Button';
import { MethodologySection } from './MethodologySection';

export const MethodologyPage: React.FC = () => {
  const { localities } = useLocalities();

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">
            Methodology, Confidence &amp; Data Limitations
          </h1>
          <p className="text-xs text-slate-500">
            Authoritative specification separating implemented V1 evidence pipelines from deferred Phase 5–6 scoring and ML models.
          </p>
        </div>
        <Link to="/sources">
          <Button size="sm" variant="secondary">
            View Data Source Registry →
          </Button>
        </Link>
      </div>

      <MethodologySection />

      {localities.length > 0 && (
        <Card
          title="Consolidated Printable Locality Reports"
          subtitle="Generate a 15-section evidence-backed dossier (with Print / Save PDF) preserving source attribution and missingness."
        >
          <div className="flex flex-wrap gap-2">
            {localities.map((loc) => (
              <Link key={loc.locality_code} to={`/report/${loc.locality_code}`}>
                <Button size="sm" variant="primary">
                  Open {loc.name} Report
                </Button>
              </Link>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};
