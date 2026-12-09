// Q4: Advanced JavaScript - map(), filter(), and async/await with a 2-second delay

const numbers = [1, 2, 3, 4, 5];

// 1. Use map() to double the numbers [1, 2, 3, 4, 5]
const doubled = numbers.map((num) => num * 2);
console.log("Original numbers:", numbers);
console.log("Doubled using map():", doubled);

// 2. Use filter() to keep only the even ones
const evenFromOriginal = numbers.filter((num) => num % 2 === 0);
const evenFromDoubled = doubled.filter((num) => num % 2 === 0);
console.log("Even numbers from original using filter():", evenFromOriginal);
console.log("Even numbers from doubled using filter():", evenFromDoubled);

// 3. Small async function that waits 2 seconds and prints "Done"
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function runTask() {
  console.log("Waiting 2 seconds...");
  await wait(2000);
  console.log("Done");
}

runTask();
