import React from "react";

function Q6JsxVsCreateElement() {
  // Way 1: Using JSX
  const jsxHeading = <h1 className="welcome-heading">Welcome to React</h1>;

  // Way 2: Using React.createElement
  const createElementHeading = React.createElement(
    "h1",
    { className: "welcome-heading" },
    "Welcome to React"
  );

  return (
    <div className="lab-card">
      <h2>JSX vs React.createElement</h2>

      <div className="compare-box">
        <span className="badge">Way 1: JSX</span>
        {jsxHeading}
      </div>

      <div className="compare-box">
        <span className="badge">Way 2: React.createElement</span>
        {createElementHeading}
      </div>

      <p className="lab-note">
        Both produce identical React element objects (type: &quot;{jsxHeading.type}&quot;,
        children: &quot;{jsxHeading.props.children}&quot;) and identical DOM nodes.
      </p>
    </div>
  );
}

export default Q6JsxVsCreateElement;
