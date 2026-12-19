// Page actions
let currentPaper = null;
function setBusy(isBusy, message = "", isError = false) {
  document.querySelectorAll("button").forEach((btn) => (btn.disabled = isBusy));
  const box = document.getElementById("statusBox");
  box.className = "status" + (isError ? " error" : "");
  if (message) {
    box.textContent = message;
    box.style.display = "block";
  } else if (!isBusy) {
    box.style.display = "none";
  }
}
async function postJson(url, data = {}) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!response.ok) throw new Error("Server error " + response.status);
  return response.json();
}
function setPreset(marks) {
  document.getElementById("targetMarks").value = marks;
  document.getElementById("preset50").classList.toggle("active", marks === 50);
  document
    .getElementById("preset100")
    .classList.toggle("active", marks === 100);
  generatePaper();
}
function drawChart(history) {
  const canvas = document.getElementById("chart"),
    ctx = canvas.getContext("2d"),
    w = canvas.width,
    h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  if (!history || !history.length) return;
  const padL = 48,
    padR = 22,
    padT = 28,
    padB = 42,
    min = Math.min(...history, 0),
    max = Math.max(...history, 100);
  const x = (i) =>
    padL + (i * (w - padL - padR)) / Math.max(1, history.length - 1);
  const y = (v) =>
    h - padB - ((v - min) * (h - padT - padB)) / Math.max(1, max - min);
  ctx.font = "600 14px Arial";
  ctx.fillStyle = "#66786f";
  ctx.strokeStyle = "#e1eae4";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const value = min + ((max - min) * i) / 4,
      yy = y(value);
    ctx.beginPath();
    ctx.moveTo(padL, yy);
    ctx.lineTo(w - padR, yy);
    ctx.stroke();
    ctx.fillText(value.toFixed(0), 8, yy + 5);
  }
  const gradient = ctx.createLinearGradient(0, padT, 0, h - padB);
  gradient.addColorStop(0, "rgba(10,168,102,.28)");
  gradient.addColorStop(1, "rgba(10,168,102,.02)");
  ctx.beginPath();
  history.forEach((value, i) =>
    i === 0 ? ctx.moveTo(x(i), y(value)) : ctx.lineTo(x(i), y(value)),
  );
  ctx.lineTo(x(history.length - 1), h - padB);
  ctx.lineTo(x(0), h - padB);
  ctx.closePath();
  ctx.fillStyle = gradient;
  ctx.fill();
  ctx.beginPath();
  history.forEach((value, i) =>
    i === 0 ? ctx.moveTo(x(i), y(value)) : ctx.lineTo(x(i), y(value)),
  );
  ctx.strokeStyle = "#087a4b";
  ctx.lineWidth = 4;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  ctx.stroke();
  const lastX = x(history.length - 1),
    lastY = y(history[history.length - 1]);
  ctx.beginPath();
  ctx.arc(lastX, lastY, 6, 0, Math.PI * 2);
  ctx.fillStyle = "#087a4b";
  ctx.fill();
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.fillStyle = "#66786f";
  ctx.fillText("Generation 0", padL, h - 12);
  ctx.fillText("Generation " + (history.length - 1), w - 132, h - 12);
}
function showPaper(data, title = "Generated Exam Paper", subtitle = "") {
  currentPaper = data;
  document
    .getElementById("fitnessRing")
    .style.setProperty("--score", Math.max(0, Math.min(100, data.score)));
  document.getElementById("fitness").textContent = data.score.toFixed(2);
  document.getElementById("verdict").textContent =
    data.target_marks > 440
      ? "Target could not be reached — bank total is 440"
      : data.score >= 100
        ? "Perfect paper found"
        : data.score >= 90
          ? "Very good paper"
          : data.score >= 70
            ? "Good paper, some penalties"
            : "Target could not be fully reached";
  document.getElementById("resultTitle").textContent =
    title === "Generated Exam Paper" ? "Result" : title;
  document.getElementById("resultText").textContent = "";
  document.getElementById("marks").textContent =
    `${data.total_marks} / ${data.target_marks}`;
  document.getElementById("marksNote").textContent =
    data.total_marks === data.target_marks
      ? "Exact target"
      : data.target_marks > 440
        ? "Bank total is only 440 marks"
        : "Below target";
  document.getElementById("topics").textContent = `${data.topics_covered} / 10`;
  document.getElementById("count").textContent = data.question_count;
  document.getElementById("paperTitle").textContent = title;
  document.getElementById("paperSub").textContent = subtitle;
  document.getElementById("paperBadge").textContent =
    data.seed !== undefined ? "Seed " + data.seed : "Failure test";
  const covered = [...new Set(data.questions.map((q) => q.topic))];
  document.getElementById("topicChips").innerHTML = covered
    .map((topic) => `<span class="topic-chip">${topic}</span>`)
    .join("");
  const diff = data.difficulty_percent;
  document.getElementById("easyBar").style.width = diff.Easy + "%";
  document.getElementById("mediumBar").style.width = diff.Medium + "%";
  document.getElementById("hardBar").style.width = diff.Hard + "%";
  document.getElementById("easyText").textContent = diff.Easy.toFixed(1) + "%";
  document.getElementById("mediumText").textContent =
    diff.Medium.toFixed(1) + "%";
  document.getElementById("hardText").textContent = diff.Hard.toFixed(1) + "%";
  document.getElementById("paperList").innerHTML = data.questions
    .map(
      (q, i) => `
<article class="question">
  <div class="qnum">${i + 1}</div>
  <div><p>${q.question}</p><div class="qmeta"><span>${q.topic}</span><span>Week ${q.week}</span><span class="badge ${q.difficulty}">${q.difficulty}</span></div></div>
  <div class="marks"><strong>${q.marks}</strong><span>marks</span></div>
</article>`,
    )
    .join("");
  drawChart(data.history);
}
async function generatePaper() {
  setBusy(
    true,
    "Evolving exam papers… selection, crossover and mutation are running.",
  );
  try {
    const data = await postJson("/api/generate", {
      target_marks: Number(document.getElementById("targetMarks").value),
      min_topics: Number(document.getElementById("minTopics").value),
      seed: Number(document.getElementById("seed").value),
      population_size: Number(document.getElementById("population").value),
      generations: Number(document.getElementById("generations").value),
    });
    showPaper(data);
    setBusy(false);
  } catch (error) {
    setBusy(
      false,
      "Paper could not be generated. Please check the deployment and try again.",
      true,
    );
  }
}
async function compareMethods() {
  setBusy(
    true,
    "Running GA and random search 20 times each with equal evaluations…",
  );
  try {
    const data = await postJson("/api/compare"),
      panel = document.getElementById("comparePanel");
    panel.style.display = "block";
    document.getElementById("gaMean").textContent = data.ga_mean.toFixed(2);
    document.getElementById("randomMean").textContent =
      data.random_mean.toFixed(2);
    document.getElementById("gaDetail").textContent =
      `Mean best fitness · Perfect papers ${data.ga_perfect}/${data.runs} · ${data.ga_time}s average`;
    document.getElementById("randomDetail").textContent =
      `Mean best fitness · Perfect papers ${data.random_perfect}/${data.runs} · ${data.random_time}s average`;
    document.getElementById("gaMeter").style.width =
      Math.max(0, Math.min(100, data.ga_mean)) + "%";
    document.getElementById("randomMeter").style.width =
      Math.max(0, Math.min(100, data.random_mean)) + "%";
    drawChart(data.history);
    setBusy(false);
    panel.scrollIntoView({ behavior: "smooth", block: "center" });
  } catch (error) {
    setBusy(false, "Comparison could not run. Please try again.", true);
  }
}
async function failureTest() {
  setBusy(true, "Running the impossible 500-mark failure test…");
  try {
    const data = await postJson("/api/failure");
    showPaper(
      data,
      "Failure Test Result",
      "Requested 500 marks, but the complete bank contains only 440 marks.",
    );
    setBusy(
      false,
      `${data.message} Achieved ${data.total_marks} / 500 marks with fitness ${data.score.toFixed(2)}.`,
    );
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (error) {
    setBusy(false, "Failure test could not run.", true);
  }
}
async function downloadPdf() {
  if (!currentPaper) return;
  setBusy(true, "Preparing your full exam paper PDF…");
  try {
    const response = await fetch("/api/pdf", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(currentPaper),
    });
    if (!response.ok) throw new Error("PDF failed");
    const blob = await response.blob(),
      link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "ExamForge-AI-Paper.pdf";
    link.click();
    URL.revokeObjectURL(link.href);
    setBusy(false);
  } catch (error) {
    setBusy(false, "PDF could not be generated. Please try again.", true);
  }
}
function downloadPaper() {
  if (!currentPaper) return;
  const lines = [
    "ExamForge AI - Generated Exam Paper",
    "Hussnain Ahmad (242816) | BSCS V-C | Air University Islamabad",
    "",
    ...currentPaper.questions.map(
      (q, i) =>
        `${i + 1}. [${q.topic} | Week ${q.week} | ${q.difficulty} | ${q.marks} marks] ${q.question}`,
    ),
    "",
    `Total marks: ${currentPaper.total_marks} / ${currentPaper.target_marks}`,
    `Topics covered: ${currentPaper.topics_covered} / 10`,
    `Fitness score: ${currentPaper.score.toFixed(2)}`,
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/plain" }),
    link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "examforge-paper.txt";
  link.click();
  URL.revokeObjectURL(link.href);
}
generatePaper();
