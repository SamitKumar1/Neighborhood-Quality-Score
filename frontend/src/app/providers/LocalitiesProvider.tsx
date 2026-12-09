import React, { useMemo } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { LocalitiesContext } from '../../hooks/useLocalities';

export const LocalitiesProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getLocalities(signal),
    [],
  );

  const value = useMemo(
    () => ({
      localities: data?.localities ?? [],
      disclosures: data?.disclosures ?? [],
      loading,
      error,
      refetch,
    }),
    [data, loading, error, refetch],
  );

  return (
    <LocalitiesContext.Provider value={value}>
      {children}
    </LocalitiesContext.Provider>
  );
};
