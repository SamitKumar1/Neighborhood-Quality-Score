import React, { useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';

export const ReportIssuePage: React.FC = () => {
  const [affectedTarget, setAffectedTarget] = useState('Vasundhara / General');
  const [issueCategory, setIssueCategory] = useState('data_accuracy');
  const [description, setDescription] = useState('');
  const [optionalContact, setOptionalContact] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submittedCode, setSubmittedCode] = useState<string | null>(null);

  const { data, refetch } = useApiQuery((signal) => apiClient.getIssues(signal), []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError(null);
    setSubmittedCode(null);
    setSubmitting(true);
    try {
      const res = await apiClient.createIssue({
        affected_target: affectedTarget,
        issue_category: issueCategory,
        description,
        optional_contact: optionalContact.trim() || undefined,
      });
      setSubmittedCode(res.issue_code);
      setDescription('');
      setOptionalContact('');
      refetch();
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : 'Unable to submit issue.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-lg font-bold text-slate-900">Report a Data Issue</h1>
        <p className="text-xs text-slate-500">
          Flag inaccurate coordinates, outdated facilities, AQI/NDVI anomalies, or unclear disclosures.
        </p>
      </div>

      <DisclosureBanner
        title="Anonymous Reporting &amp; 5-Working-Day Acknowledgement Target"
        tone="info"
        items={[
          'Use this form for data corrections, incorrect locality associations, licensing/attribution concerns, takedown requests, or material publication issues.',
          'Acknowledgement Target: The two-developer team aims to acknowledge reports within 5 working days (this is an acknowledgement target, not a promise that every investigation completes within 5 days).',
          'No personal information is required. If you optionally provide a contact email/handle, it is used solely to clarify your report and is never displayed publicly.',
        ]}
      />

      <Card title="Submit a Trackable Issue">
        <form onSubmit={handleSubmit} className="space-y-4 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block font-medium text-slate-700 mb-1">
                Affected Locality or Dataset
              </label>
              <select
                value={affectedTarget}
                onChange={(e) => setAffectedTarget(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
              >
                <option value="Vasundhara">Vasundhara</option>
                <option value="Vaishali">Vaishali</option>
                <option value="Indirapuram">Indirapuram</option>
                <option value="Pratap Vihar">Pratap Vihar</option>
                <option value="Mohan Nagar">Mohan Nagar</option>
                <option value="General / Dataset">General / Dataset</option>
              </select>
            </div>
            <div>
              <label className="block font-medium text-slate-700 mb-1">Issue Category</label>
              <select
                value={issueCategory}
                onChange={(e) => setIssueCategory(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
              >
                <option value="data_accuracy">Data accuracy / facility closed</option>
                <option value="coordinate_proxy">Coordinate or boundary proxy issue</option>
                <option value="missingness_disclosure">Missingness / disclosure clarity</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block font-medium text-slate-700 mb-1">
              Description (min 10 characters)
            </label>
            <textarea
              required
              minLength={10}
              maxLength={2000}
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe what looks incorrect or unclear..."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
            />
          </div>

          <div>
            <label className="block font-medium text-slate-700 mb-1">
              Optional Contact (not required; never published)
            </label>
            <input
              type="text"
              maxLength={160}
              value={optionalContact}
              onChange={(e) => setOptionalContact(e.target.value)}
              placeholder="Optional email or handle if you want follow-up"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
            />
          </div>

          {submitError && (
            <p className="text-xs text-rose-600 font-medium">{submitError}</p>
          )}
          {submittedCode && (
            <p className="text-xs text-emerald-700 font-medium">
              Issue recorded with tracking ID <span className="font-mono">{submittedCode}</span>.
            </p>
          )}

          <Button type="submit" size="sm" variant="primary" disabled={submitting}>
            {submitting ? 'Submitting…' : 'Submit Issue Report'}
          </Button>
        </form>
      </Card>

      {data && data.issues.length > 0 && (
        <Card title={`Recent Issue Tracker (${data.count})`}>
          <div className="space-y-3">
            {data.issues.map((iss) => (
              <div
                key={iss.issue_code}
                className="rounded-lg border border-slate-200 p-3 text-xs space-y-1"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono font-semibold text-slate-900">
                    {iss.issue_code} • {iss.affected_target}
                  </span>
                  <Badge tone={iss.status === 'resolved' ? 'high' : 'info'}>
                    {iss.status}
                  </Badge>
                </div>
                <p className="text-slate-700">{iss.description}</p>
                {iss.resolution_note && (
                  <p className="text-slate-500">
                    <strong>Resolution:</strong> {iss.resolution_note}
                  </p>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};
