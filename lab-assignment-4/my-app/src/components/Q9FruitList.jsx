import "./Q9FruitList.css";

function Q9FruitList() {
  const fruits = ["Apple", "Banana", "Mango", "Orange", "Strawberry"];

  return (
    <div className="lab-card">
      <h2>Fruit List (map &amp; key + CSS Styling)</h2>
      <ul className="fruit-list">
        {fruits.map((fruit) => (
          <li key={fruit} className="fruit-item">
            {fruit}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Q9FruitList;
