import React, { useEffect, useRef } from 'react';
import Plotly from 'plotly.js-dist-min';
import type { Config, Data, Layout } from 'plotly.js-dist-min';

interface PlotlyChartProps {
  data: Data[];
  layout?: Partial<Layout>;
  config?: Partial<Config>;
  className?: string;
  height?: number;
  ariaLabel?: string;
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data,
  layout,
  config,
  className = '',
  height = 320,
  ariaLabel,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const mergedLayout: Partial<Layout> = {
      autosize: true,
      height,
      margin: { l: 52, r: 20, t: 32, b: 44 },
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: '#ffffff',
      font: {
        family: 'ui-sans-serif, system-ui, sans-serif',
        size: 11,
        color: '#334155',
      },
      ...layout,
    };

    const mergedConfig: Partial<Config> = {
      responsive: true,
      displaylogo: false,
      modeBarButtonsToRemove: ['lasso2d', 'select2d'],
      ...config,
    };

    void Plotly.newPlot(el, data, mergedLayout, mergedConfig);

    return () => {
      Plotly.purge(el);
    };
  }, [data, layout, config, height]);

  return (
    <div
      ref={containerRef}
      role="img"
      aria-label={ariaLabel || 'Interactive data visualization; see accompanying table for exact values.'}
      className={`w-full ${className}`}
    />
  );
};
