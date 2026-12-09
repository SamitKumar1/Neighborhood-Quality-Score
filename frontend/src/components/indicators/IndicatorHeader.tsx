import React from 'react';
import { Badge } from '../common/Badge';
import { confidenceToTone } from '../../utils/confidence';
import type { IndicatorMetadata } from '../../types/api';

interface IndicatorHeaderProps {
  title: string;
  confidence?: string;
  metadata?: IndicatorMetadata;
}

export const IndicatorHeader: React.FC<IndicatorHeaderProps> = ({
  title,
  confidence,
  metadata,
}) => (
  <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
    <h2 className="text-base font-bold text-slate-900">{title}</h2>
    <div className="flex flex-wrap items-center gap-2">
      {confidence && (
        <Badge tone={confidenceToTone(confidence)}>
          {confidence.toUpperCase()} Coord. Confidence
        </Badge>
      )}
      {metadata && (
        <>
          <Badge tone="info">Resolution: {metadata.geographic_resolution}</Badge>
          <Badge tone="neutral">Status: {metadata.validation_status}</Badge>
        </>
      )}
    </div>
  </div>
);
