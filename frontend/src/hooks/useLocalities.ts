import { createContext, useContext } from 'react';
import type { LocalitySummary } from '../types/api';

export interface LocalitiesContextValue {
  localities: LocalitySummary[];
  disclosures: string[];
  loading: boolean;
  error: string | null;
  refetch: () => void;
}

export const LocalitiesContext = createContext<LocalitiesContextValue | null>(null);

export function useLocalities(): LocalitiesContextValue {
  const ctx = useContext(LocalitiesContext);
  if (!ctx) {
    throw new Error('useLocalities must be used inside LocalitiesProvider');
  }
  return ctx;
}
