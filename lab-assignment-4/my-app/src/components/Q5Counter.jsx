import { useState } from "react";

function Q5Counter() {
  const [count, setCount] = useState(0);

  return (
    <div className="lab-card">
      <h2>React Counter (Virtual DOM + useState)</h2>
      <p className="count-display">
        Clicks: <span id="react-count">{count}</span>
      </p>
      <button
        id="react-increment-btn"
        className="lab-btn"
        onClick={() => setCount((prev) => prev + 1)}
      >
        Click Me
      </button>
      <p className="lab-note">
        Updates only the text node inside &lt;span id="react-count"&gt; via React Virtual DOM diffing
      </p>
    </div>
  );
}

export default Q5Counter;
