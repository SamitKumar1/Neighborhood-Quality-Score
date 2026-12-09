import { useState } from "react";

function Q8CounterButtons() {
  const [count, setCount] = useState(0);

  return (
    <div className="lab-card">
      <h2>State &amp; Events Counter</h2>
      <p className="count-big" id="q8-count-value">{count}</p>
      <div className="btn-row">
        <button
          id="q8-decrement"
          className="lab-btn lab-btn-secondary"
          onClick={() => setCount((c) => c - 1)}
          aria-label="Decrement"
        >
          −
        </button>
        <button
          id="q8-increment"
          className="lab-btn"
          onClick={() => setCount((c) => c + 1)}
          aria-label="Increment"
        >
          +
        </button>
      </div>
    </div>
  );
}

export default Q8CounterButtons;
