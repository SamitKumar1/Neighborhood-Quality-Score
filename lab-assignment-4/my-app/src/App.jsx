import { useState } from "react";
import Q5Counter from "./components/Q5Counter";
import Q6JsxVsCreateElement from "./components/Q6JsxVsCreateElement";
import Q7StudentProps from "./components/Q7StudentProps";
import Q8CounterButtons from "./components/Q8CounterButtons";
import Q9FruitList from "./components/Q9FruitList";
import Q10HelloCard from "./components/Q10HelloCard";

const QUESTIONS = {
  "5": { label: "Q5: Virtual DOM Counter", component: <Q5Counter /> },
  "6": { label: "Q6: JSX vs createElement", component: <Q6JsxVsCreateElement /> },
  "7": { label: "Q7: Student Props", component: <Q7StudentProps /> },
  "8": { label: "Q8: + / - Counter", component: <Q8CounterButtons /> },
  "9": { label: "Q9: Fruit List", component: <Q9FruitList /> },
  "10": { label: "Q10: Hello Students Card", component: <Q10HelloCard /> },
};

function App() {
  const params = new URLSearchParams(window.location.search);
  const queryQ = params.get("q");
  const isSingleView = Boolean(queryQ && QUESTIONS[queryQ]);
  const [activeTab, setActiveTab] = useState(isSingleView ? queryQ : "5");

  const currentKey = isSingleView ? queryQ : activeTab;

  return (
    <div className="app-shell">
      {!isSingleView && (
        <nav className="tab-bar">
          {Object.entries(QUESTIONS).map(([key, item]) => (
            <button
              key={key}
              className={`tab-btn ${currentKey === key ? "active" : ""}`}
              onClick={() => setActiveTab(key)}
            >
              {item.label}
            </button>
          ))}
        </nav>
      )}
      <main className="stage">{QUESTIONS[currentKey].component}</main>
    </div>
  );
}

export default App;
