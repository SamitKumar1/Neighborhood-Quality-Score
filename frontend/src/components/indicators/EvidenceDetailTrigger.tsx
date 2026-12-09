import React, { useState } from 'react';
import { Button } from '../common/Button';
import { Drawer } from '../common/Drawer';
import { EvidencePanel, type EvidencePanelProps } from './EvidencePanel';

interface EvidenceDetailTriggerProps extends EvidencePanelProps {
  buttonLabel?: string;
}

export const EvidenceDetailTrigger: React.FC<EvidenceDetailTriggerProps> = ({
  buttonLabel = 'Inspect Evidence',
  ...panelProps
}) => {
  const [open, setOpen] = useState(false);

  return (
    <>
      <Button size="sm" variant="ghost" onClick={() => setOpen(true)}>
        {buttonLabel}
      </Button>
      <Drawer
        open={open}
        title={panelProps.title || 'Indicator Evidence & Provenance'}
        onClose={() => setOpen(false)}
      >
        <EvidencePanel {...panelProps} />
      </Drawer>
    </>
  );
};
