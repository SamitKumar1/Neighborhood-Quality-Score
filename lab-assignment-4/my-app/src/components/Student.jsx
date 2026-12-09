function Student({ name, course }) {
  return (
    <div className="student-card">
      <h3>{name}</h3>
      <p>Course: <strong>{course}</strong></p>
    </div>
  );
}

export default Student;
