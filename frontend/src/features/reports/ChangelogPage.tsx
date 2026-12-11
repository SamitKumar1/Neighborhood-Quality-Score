import React from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';

export const ChangelogPage: React.FC = () => {
  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getChangelog(signal),
    [],
  );

  if (loading) return <LoadingState message="Loading data & methodology changelog…" />;
  if (error || !data) {
    return <ErrorState message={error || 'Unable to load changelog.'} onRetry={refetch} />;
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">Data Changelog &amp; Errata</h1>
          <p className="text-xs text-slate-500">
            Versioned record of methodology updates, source corrections, and publication changes.
          </p>
        </div>
        <Link
          to="/report-issue"
          className="text-xs font-medium text-blue-600 hover:underline"
        >
          Report a data issue →
        </Link>
      </div>

      <div className="space-y-4">
        {data.entries.map((entry) => (
          <Card
            key={`${entry.version_id}-${entry.published_date}`}
            title={entry.version_id}
            subtitle={`Published ${entry.published_date} • ${entry.source_or_methodology_change}`}
            action={<Badge tone="info">{entry.affected_scope}</Badge>}
          >
            <div className="space-y-2 text-xs text-slate-700 leading-relaxed">
              <p>{entry.change_description}</p>
              <p className="text-slate-500">
                <strong>Reason:</strong> {entry.reason}
              </p>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
};
