import React from 'react';
import { Button } from '../common/Button';

interface ErrorStateProps {
  title?: string;
  message: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({
  title = 'Unable to load data',
  message,
  onRetry,
}) => (
  <div className="rounded-xl border border-rose-200 bg-rose-50/70 p-5 text-sm text-rose-900">
    <p className="font-semibold">{title}</p>
    <p className="text-xs text-rose-800 mt-1">{message}</p>
    {onRetry && (
      <div className="mt-3">
        <Button variant="secondary" size="sm" onClick={onRetry}>
          Retry request
        </Button>
      </div>
    )}
  </div>
);
