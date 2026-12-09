import React, { useMemo } from 'react';
import type { Data, Layout, Shape } from 'plotly.js-dist-min';
import { PlotlyChart } from './PlotlyChart';
import { EmptyState } from '../feedback/EmptyState';

export interface TimeSeriesPoint {
  x: string;
  y: number | null;
  isPartial?: boolean;
  note?: string;
}

export interface TimeSeriesTrace {
  name: string;
  points: TimeSeriesPoint[];
  color?: string;
}

interface TimeSeriesChartProps {
  title?: string;
  unit: string;
  series: TimeSeriesTrace[];
  showRangeSelector?: boolean;
  height?: number;
}

export const TimeSeriesChart: React.FC<TimeSeriesChartProps> = ({
  title,
  unit,
  series,
  showRangeSelector = true,
  height = 320,
}) => {
  const hasAnyPoint = series.some((s) => s.points.some((p) => p.y !== null));

  const { data, layout } = useMemo(() => {
    const partialDates = new Set<string>();
    const traces: Data[] = series.map((s) => {
      const hoverTexts = s.points.map((p) => {
        if (p.y === null) return `${s.name}<br>${p.x}: Missing (NULL)`;
        if (p.isPartial) partialDates.add(p.x);
        const partialTag = p.isPartial ? ' <b>[Partial Period]</b>' : '';
        const noteTag = p.note ? `<br>${p.note}` : '';
        return `${s.name}<br>${p.x}: <b>${p.y} ${unit}</b>${partialTag}${noteTag}`;
      });

      return {
        type: 'scatter',
        mode: 'lines+markers',
        name: s.name,
        x: s.points.map((p) => p.x),
        y: s.points.map((p) => p.y),
        connectgaps: false, // Never bridge missing periods
        text: hoverTexts,
        hoverinfo: 'text',
        line: { color: s.color || '#1e3a5f', width: 2 },
        marker: { size: 5 },
      };
    });

    const shapes: Partial<Shape>[] = Array.from(partialDates).map((d) => ({
      type: 'line',
      x0: d,
      x1: d,
      y0: 0,
      y1: 1,
      yref: 'paper',
      line: { color: '#d97706', width: 1.5, dash: 'dot' },
    }));

    const chartLayout: Partial<Layout> = {
      title: title ? { text: title, font: { size: 13 } } : undefined,
      xaxis: {
        gridcolor: '#f1f5f9',
        rangeselector: showRangeSelector
          ? {
              buttons: [
                { count: 3, label: '3M', step: 'month', stepmode: 'backward' },
                { count: 1, label: '1Y', step: 'year', stepmode: 'backward' },
                { step: 'all', label: 'All' },
              ],
            }
          : undefined,
      },
      yaxis: {
        title: { text: unit },
        gridcolor: '#f1f5f9',
        rangemode: 'tozero',
      },
      legend: { orientation: 'h', y: -0.22 },
      shapes,
    };

    return { data: traces, layout: chartLayout };
  }, [series, title, unit, showRangeSelector]);

  if (!hasAnyPoint) {
    return (
      <EmptyState
        title="No observed time-series points"
        description="All observations in this period are missing/NULL and are not coerced to zero."
      />
    );
  }

  return <PlotlyChart data={data} layout={layout} height={height} />;
};
