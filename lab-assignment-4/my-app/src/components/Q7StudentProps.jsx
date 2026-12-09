import Student from "./Student";

function Q7StudentProps() {
  return (
    <div className="lab-card">
      <h2>Students Directory (Components &amp; Props)</h2>
      <div className="student-list">
        <Student name="Aarav Sharma" course="Frontend Development Using React" />
        <Student name="Priya Nair" course="Full Stack Web Engineering" />
        <Student name="Rohan Verma" course="UI/UX &amp; Modern JavaScript" />
      </div>
    </div>
  );
}

export default Q7StudentProps;
