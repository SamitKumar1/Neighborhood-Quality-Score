import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';

export const TermsAndPrivacyPage: React.FC = () => (
  <div className="space-y-6 max-w-4xl">
    <div>
      <h1 className="text-lg font-bold text-slate-900">
        Terms, Disclaimer &amp; Privacy Note
      </h1>
      <p className="text-xs text-slate-500">
        Ghaziabad V1 Limited Pilot • Informational Research Platform
      </p>
    </div>

    <DisclosureBanner
      title="Important Pilot Scope Notice"
      tone="warning"
      items={[
        'The five pilot localities (Vasundhara, Vaishali, Indirapuram, Pratap Vihar, and Mohan Nagar) represent a limited demonstration scope and must not be interpreted as comprehensive NCR coverage.',
        'Selection-Effect Disclosure: These localities were selected as a Ghaziabad data-availability cohort, not a random or representative sample of Delhi NCR.',
      ]}
    />

    <Card
      title="Terms and Disclaimer"
      subtitle="Please read carefully before interpreting any score, map layer, or market benchmark."
    >
      <ul className="list-disc pl-5 space-y-2 text-xs text-slate-700 leading-relaxed">
        <li>
          <strong>Informational Research Tool:</strong> This platform is an informational
          neighbourhood research tool designed to surface environmental, accessibility, and
          contextual indicators transparently.
        </li>
        <li>
          <strong>Not a Property Valuation:</strong> The Current Neighbourhood Quality Score is
          not a property valuation, appraisal, or price estimate.
        </li>
        <li>
          <strong>No Investment, Financial, or Legal Advice:</strong> Nothing on this platform
          constitutes investment, financial, legal, or real-estate brokerage advice. No combined
          score or investment recommendation is provided.
        </li>
        <li>
          <strong>No Guarantee of Future Performance:</strong> Historical market benchmarks and
          infrastructure milestone analysis do not guarantee future property appreciation or
          neighbourhood outcomes.
        </li>
        <li>
          <strong>Data Limitations &amp; Approximate Resolution:</strong> Underlying data may be
          incomplete, delayed, geographically approximate (e.g., proxy coordinates or nearest
          monitoring station), or unavailable (such as water availability and power reliability
          in V1).
        </li>
        <li>
          <strong>Locality vs. Individual Property:</strong> A locality-level score or context
          indicator does not establish the structural, legal, or living quality of an individual
          property, society, or building.
        </li>
        <li>
          <strong>Independent Verification Required:</strong> Users should independently verify
          all material facts, civic approvals, title records, and on-ground conditions before
          making any property decision.
        </li>
        <li>
          <strong>Governance &amp; Legal Review Notice:</strong> This Terms and Disclaimer text was
          prepared by the project team as an operational transparency notice and has not undergone
          formal external legal review.
        </li>
      </ul>
    </Card>

    <Card
      title="Privacy Note (Pilot &amp; DPDP Context)"
      subtitle="Privacy-first defaults for the limited controlled pilot."
    >
      <div className="space-y-3 text-xs text-slate-700 leading-relaxed">
        <p>
          <strong>Zero Trackers &amp; No Account Registration:</strong> The public platform uses
          no third-party advertising or behavioural trackers, sets no tracking cookies, and
          requires no user account or login to browse locality profiles, maps, or methodology.
        </p>
        <p>
          <strong>Anonymous Pilot Feedback:</strong> Structured usability pilot feedback and
          issue reports are collected anonymously wherever practical without requiring names,
          phone numbers, or email addresses. If a participant voluntarily provides contact
          details during a moderated usability session, they are collected solely for session
          coordination, are optional, are accessible only to the project team, are retained only
          for the duration of the pilot evaluation, and can be deleted upon request to the pilot
          administrators.
        </p>
        <p>
          <strong>Indian Data Protection Context:</strong> Where any personal data is
          incidentally processed during moderated pilot sessions, the project seeks to follow
          data-minimization and purpose-limitation principles aligned with India&apos;s Digital
          Personal Data Protection (DPDP) framework. Publishing this privacy note is an
          operational transparency measure and does not by itself constitute a formal legal
          compliance certification.
        </p>
      </div>
    </Card>

    <div className="text-xs text-slate-500">
      See also:{' '}
      <Link to="/sources" className="text-blue-600 hover:underline font-medium">
        Sources, Licences and Attribution →
      </Link>
    </div>
  </div>
);
