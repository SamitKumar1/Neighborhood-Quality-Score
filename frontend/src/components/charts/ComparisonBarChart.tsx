import React, { useMemo } from 'react';
import type { Data, Layout } from 'plotly.js-dist-min';
import { PlotlyChart } from './PlotlyChart';

export interface ComparisonSeries {
  name: string;
  categories: string[];
  values: (number | null)[];
  color?: string;
}

interface ComparisonBarChartProps {
  title?: string;
  unit: string;
  series: ComparisonSeries[];
  height?: number;
}

export const ComparisonBarChart: React.FC<ComparisonBarChartProps> = ({
  title,
  unit,
  series,
  height = 300,
}) => {
  const data = useMemo<Data[]>(
    () =>
      series.map((s) => ({
        type: 'bar',
        name: s.name,
        x: s.categories,
        y: s.values,
        marker: { color: s.color || '#1d4ed8' },
        hovertemplate: `%{x}<br>${s.name}: %{y} ${unit}<extra></extra>`,
      })),
    [series, unit],
  );

  const layout = useMemo<Partial<Layout>>(
    () => ({
      title: title ? { text: title, font: { size: 13 } } : undefined,
      barmode: 'group',
      yaxis: { title: { text: unit }, gridcolor: '#f1f5f9' },
      xaxis: { gridcolor: '#f1f5f9' },
      legend: { orientation: 'h', y: -0.22 },
    }),
    [title, unit],
  );

  return <PlotlyChart data={data} layout={layout} height={height} />;
};
