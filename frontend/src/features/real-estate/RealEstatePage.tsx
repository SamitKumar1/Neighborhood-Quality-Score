import React from 'react';
import { useSearchParams } from 'react-router-dom';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { Button } from '../../components/common/Button';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { RealEstateDashboard } from './RealEstateDashboard';

export const RealEstatePage: React.FC = () => {
  const { localities, loading, error, refetch } = useLocalities();
  const [searchParams, setSearchParams] = useSearchParams();

  const paramCode = searchParams.get('locality');
  const selected =
    localities.find((l) => l.locality_code === paramCode) ?? localities[0] ?? null;

  if (loading) return <LoadingState message="Loading canonical localities…" />;
  if (error || !selected) {
    return (
      <ErrorState
        message={error || 'Unable to load localities for real-estate context.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <Card
        title="Locality Publication Gate Selector"
        subtitle="Verify per-locality publication eligibility alongside city-level NHB RESIDEX (Ghaziabad) and RBI HPI (Delhi) benchmarks."
      >
        <div className="flex flex-wrap gap-2">
          {localities.map((loc) => (
            <Button
              key={loc.locality_code}
              size="sm"
              variant={
                loc.locality_code === selected.locality_code ? 'primary' : 'secondary'
              }
              onClick={() => setSearchParams({ locality: loc.locality_code })}
            >
              {loc.name}
            </Button>
          ))}
        </div>
      </Card>

      <RealEstateDashboard localityCode={selected.locality_code} />
    </div>
  );
};
