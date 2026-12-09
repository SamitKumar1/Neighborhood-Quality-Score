// Q3: ES6 Features - Arrow function, Template literal, Array destructuring, Spread operator

// 1. Arrow function
const calculateAverage = (scores) => {
  const total = scores.reduce((sum, score) => sum + score, 0);
  return total / scores.length;
};

// 2. Array destructuring
const courses = ["React", "JavaScript", "HTML & CSS", "Node.js"];
const [primaryCourse, secondaryCourse, ...remainingCourses] = courses;

// 3. Spread operator (merging arrays and objects)
const coreModules = ["JSX", "Components"];
const advancedModules = ["Hooks", "Routing"];
const allModules = [...coreModules, ...advancedModules, "State Management"];

const baseStudent = { name: "Aarav Sharma", semester: 4 };
const fullStudent = { ...baseStudent, course: primaryCourse };

// 4. Template literal
const scores = [88, 92, 95];
const avg = calculateAverage(scores);

console.log("=== ES6 Features Output ===");
console.log(`Student: ${fullStudent.name} (Semester ${fullStudent.semester})`);
console.log(`Primary Course: ${primaryCourse}, Secondary: ${secondaryCourse}`);
console.log(`Remaining Courses: ${remainingCourses.join(", ")}`);
console.log(`All Modules (via spread): ${allModules.join(" -> ")}`);
console.log(`Average Score: ${avg.toFixed(2)}%`);
