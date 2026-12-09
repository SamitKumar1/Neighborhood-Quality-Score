import React, { useMemo } from 'react';
import type { Data, Layout } from 'plotly.js-dist-min';
import { PlotlyChart } from './PlotlyChart';
import { EmptyState } from '../feedback/EmptyState';

interface DistributionChartProps {
  title?: string;
  unit?: string;
  categories: string[];
  counts: number[];
  height?: number;
}

export const DistributionChart: React.FC<DistributionChartProps> = ({
  title,
  unit = 'count',
  categories,
  counts,
  height = 280,
}) => {
  const data = useMemo<Data[]>(
    () => [
      {
        type: 'bar',
        orientation: 'h',
        y: categories,
        x: counts,
        marker: { color: '#0f766e' },
        hovertemplate: `%{y}: %{x} ${unit}<extra></extra>`,
      },
    ],
    [categories, counts, unit],
  );

  const layout = useMemo<Partial<Layout>>(
    () => ({
      title: title ? { text: title, font: { size: 13 } } : undefined,
      margin: { l: 130, r: 20, t: 32, b: 36 },
      xaxis: { title: { text: unit }, gridcolor: '#f1f5f9' },
    }),
    [title, unit],
  );

  if (!categories.length) {
    return (
      <EmptyState
        title="No category distribution available"
        description="No mapped records exist for the selected radius or filters."
      />
    );
  }

  return <PlotlyChart data={data} layout={layout} height={height} />;
};
