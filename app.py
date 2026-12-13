"""
ExamForge AI - web frontend (interface).

CS344L Artificial Intelligence Lab, Topic 14 - Exam Paper Generator
Hussnain Ahmad (242816), BSCS V-C, Air University Islamabad

How to run:
    python app.py

Then open http://localhost:8000 in your browser.
No extra library is needed: this file uses only Python's built-in
http.server, and all Genetic Algorithm logic stays in exam_generator.py.
"""

import json
import statistics
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from exam_generator import (
    fitness,
    load_questions,
    paper_summary,
    run_ga,
    run_random_search,
)

BASE_DIR = Path(__file__).resolve().parent
QUESTIONS = load_questions(str(BASE_DIR / "questions.csv"))


def paper_payload(chromosome, target_marks=50, min_topics=8, history=None):
    summary = paper_summary(chromosome, QUESTIONS)
    return {
        "score": round(fitness(chromosome, QUESTIONS, target_marks, min_topics), 2),
        "question_count": summary["question_count"],
        "total_marks": summary["total_marks"],
        "target_marks": target_marks,
        "topics_covered": summary["topics_covered"],
        "difficulty_percent": {
            name: round(value, 1)
            for name, value in summary["difficulty_percent"].items()
        },
        "questions": summary["selected"],
        "history": [round(value, 2) for value in (history or [])],
    }


def generate_paper(data):
    target_marks = int(data.get("target_marks", 50))
    min_topics = int(data.get("min_topics", 8))
    seed = int(data.get("seed", 42))
    population_size = int(data.get("population_size", 60))
    generations = int(data.get("generations", 150))

    target_marks = max(10, min(200, target_marks))
    min_topics = max(1, min(10, min_topics))
    population_size = max(10, min(120, population_size))
    generations = max(10, min(300, generations))

    start = time.time()
    chromosome, history = run_ga(
        QUESTIONS,
        seed=seed,
        target_marks=target_marks,
        min_topics=min_topics,
        population_size=population_size,
        generations=generations,
    )
    result = paper_payload(chromosome, target_marks, min_topics, history)
    result["time_seconds"] = round(time.time() - start, 3)
    result["seed"] = seed
    return result


def compare_methods(runs=20):
    ga_scores = []
    random_scores = []
    ga_times = []
    random_times = []
    first_history = []

    for seed in range(runs):
        start = time.time()
        chromosome, history = run_ga(QUESTIONS, seed=seed)
        ga_times.append(time.time() - start)
        ga_scores.append(fitness(chromosome, QUESTIONS))
        if seed == 0:
            first_history = history

        start = time.time()
        _, score = run_random_search(QUESTIONS, seed=seed)
        random_times.append(time.time() - start)
        random_scores.append(score)

    return {
        "runs": runs,
        "ga_mean": round(statistics.mean(ga_scores), 2),
        "random_mean": round(statistics.mean(random_scores), 2),
        "ga_perfect": sum(1 for score in ga_scores if score == 100),
        "random_perfect": sum(1 for score in random_scores if score == 100),
        "ga_time": round(statistics.mean(ga_times), 3),
        "random_time": round(statistics.mean(random_times), 3),
        "ga_scores": [round(score, 2) for score in ga_scores],
        "random_scores": [round(score, 2) for score in random_scores],
        "history": [round(value, 2) for value in first_history],
    }


def failure_test():
    chromosome, history = run_ga(QUESTIONS, seed=42, target_marks=500)
    result = paper_payload(chromosome, target_marks=500, history=history)
    result["bank_total_marks"] = sum(q["marks"] for q in QUESTIONS)
    result["message"] = (
        "The complete question bank contains only 440 marks, so a "
        "500-mark paper is impossible. The GA cannot create marks "
        "that do not exist in the bank."
    )
    return result


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ExamForge AI | CS344L</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: Inter, "Segoe UI", Arial, sans-serif;
    background: #eef4f1;
    color: #17251f;
  }
  .hero {
    background:
      radial-gradient(circle at 88% 18%, rgba(255,255,255,.20), transparent 25%),
      linear-gradient(135deg, #063d2a 0%, #087a4b 58%, #0b9b63 100%);
    color: white;
    padding: 34px 5vw 30px;
  }
  .hero-top {
    display: flex;
    justify-content: space-between;
    gap: 18px;
    align-items: flex-start;
    flex-wrap: wrap;
  }
  .eyebrow {
    letter-spacing: .16em;
    text-transform: uppercase;
    font-size: 12px;
    font-weight: 800;
    opacity: .88;
  }
  h1 {
    margin: 8px 0 8px;
    font-size: clamp(38px, 6vw, 68px);
    line-height: .95;
    letter-spacing: -.04em;
  }
  .subtitle {
    max-width: 760px;
    font-size: 17px;
    line-height: 1.55;
    opacity: .94;
  }
  .student-card {
    background: rgba(255,255,255,.13);
    border: 1px solid rgba(255,255,255,.28);
    border-radius: 18px;
    padding: 16px 18px;
    min-width: 255px;
    backdrop-filter: blur(8px);
    line-height: 1.55;
  }
  .student-card strong { font-size: 17px; }
  .layout {
    display: grid;
    grid-template-columns: 315px 1fr;
    gap: 22px;
    padding: 24px 5vw 42px;
    align-items: start;
  }
  .panel {
    background: white;
    border: 1px solid #dce7e1;
    border-radius: 20px;
    box-shadow: 0 14px 36px rgba(6,61,42,.08);
    padding: 21px;
  }
  .controls { position: sticky; top: 18px; }
  h2 { margin: 0 0 8px; font-size: 21px; }
  h3 { margin: 0 0 12px; font-size: 17px; }
  .muted { color: #64756d; line-height: 1.5; }
  label {
    display: block;
    margin-top: 15px;
    font-size: 13px;
    font-weight: 750;
    color: #365247;
  }
  input {
    width: 100%;
    margin-top: 6px;
    padding: 11px 12px;
    border: 1px solid #cbdad2;
    border-radius: 11px;
    font-size: 15px;
    outline: none;
  }
  input:focus { border-color: #087a4b; box-shadow: 0 0 0 3px rgba(8,122,75,.14); }
  button {
    width: 100%;
    border: 0;
    border-radius: 12px;
    padding: 13px 15px;
    margin-top: 13px;
    font-size: 15px;
    font-weight: 800;
    cursor: pointer;
    transition: transform .15s ease, opacity .15s ease;
  }
  button:hover { transform: translateY(-1px); }
  button:disabled { opacity: .58; cursor: wait; transform: none; }
  .primary { background: #087a4b; color: white; }
  .secondary { background: #e8f3ee; color: #075c39; }
  .danger { background: #fff0ec; color: #9a3412; }
  .metrics {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 18px;
  }
  .metric {
    background: white;
    border: 1px solid #dce7e1;
    border-radius: 17px;
    padding: 17px;
    box-shadow: 0 10px 28px rgba(6,61,42,.06);
  }
  .metric span {
    display: block;
    color: #64756d;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .08em;
    text-transform: uppercase;
  }
  .metric strong {
    display: block;
    margin-top: 7px;
    font-size: 29px;
    letter-spacing: -.03em;
  }
  .grid-two {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    margin-bottom: 18px;
  }
  .bar-row {
    display: grid;
    grid-template-columns: 72px 1fr 58px;
    gap: 10px;
    align-items: center;
    margin: 12px 0;
    font-size: 14px;
  }
  .track {
    height: 12px;
    background: #e7efea;
    border-radius: 999px;
    overflow: hidden;
  }
  .fill { height: 100%; border-radius: 999px; background: #0b9b63; }
  .fill.medium { background: #f2b705; }
  .fill.hard { background: #dc5a2e; }
  canvas { width: 100%; height: 190px; display: block; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th, td {
    text-align: left;
    padding: 12px 10px;
    border-bottom: 1px solid #e5ede9;
    vertical-align: top;
  }
  th {
    color: #52665d;
    font-size: 12px;
    letter-spacing: .07em;
    text-transform: uppercase;
  }
  .badge {
    display: inline-block;
    padding: 4px 8px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 800;
    white-space: nowrap;
  }
  .Easy { background: #dcf5e8; color: #087a4b; }
  .Medium { background: #fff2bf; color: #8a6100; }
  .Hard { background: #ffe2d6; color: #9a3412; }
  .status {
    display: none;
    margin-bottom: 18px;
    padding: 15px 17px;
    border-radius: 15px;
    background: #fff7e6;
    border: 1px solid #f2d492;
    color: #6b4e00;
    line-height: 1.5;
  }
  .compare-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
  }
  .compare-card {
    border-radius: 16px;
    padding: 17px;
    background: #f2f8f5;
  }
  .compare-card.random { background: #f6f6f3; }
  .compare-card strong { font-size: 30px; }
  .footer {
    padding: 0 5vw 34px;
    color: #64756d;
    font-size: 13px;
  }
  @media (max-width: 900px) {
    .layout { grid-template-columns: 1fr; }
    .controls { position: static; }
    .metrics { grid-template-columns: repeat(2, 1fr); }
    .grid-two { grid-template-columns: 1fr; }
    .table-wrap { overflow-x: auto; }
  }
</style>
</head>
<body>
<header class="hero">
  <div class="hero-top">
    <div>
      <div class="eyebrow">Air University Islamabad · CS344L Artificial Intelligence Lab</div>
      <h1>ExamForge AI</h1>
      <div class="subtitle">
        A Genetic Algorithm that builds a balanced CS344 exam paper from an
        80-question bank — checking total marks, topic coverage and difficulty mix.
      </div>
    </div>
    <div class="student-card">
      <strong>Hussnain Ahmad</strong><br>
      Roll No. 242816 · BSCS V-C<br>
      Topic 14 · Exam Paper Generator<br>
      Week 8 · Genetic Algorithms
    </div>
  </div>
</header>

<main class="layout">
  <aside class="panel controls">
    <h2>Paper Settings</h2>
    <div class="muted">Change the settings and generate a new paper. Default paper is 50 marks.</div>

    <label>Total marks
      <input id="targetMarks" type="number" value="50" min="10" max="200">
    </label>
    <label>Minimum topics covered
      <input id="minTopics" type="number" value="8" min="1" max="10">
    </label>
    <label>Random seed
      <input id="seed" type="number" value="42">
    </label>
    <label>Population size
      <input id="population" type="number" value="60" min="10" max="120">
    </label>
    <label>Generations
      <input id="generations" type="number" value="150" min="10" max="300">
    </label>

    <button class="primary" id="generateBtn" onclick="generatePaper()">Generate Exam Paper</button>
    <button class="secondary" id="compareBtn" onclick="compareMethods()">Compare GA vs Random (20 runs)</button>
    <button class="danger" id="failureBtn" onclick="failureTest()">Run Failure Test</button>
    <button class="secondary" onclick="downloadPaper()">Download Paper (.txt)</button>

    <p class="muted">
      Fitness target: exact marks, at least 8 topics, and difficulty mix
      Easy 30% · Medium 50% · Hard 20%.
    </p>
  </aside>

  <section>
    <div class="status" id="statusBox"></div>

    <div class="metrics">
      <div class="metric"><span>Fitness score</span><strong id="fitness">—</strong></div>
      <div class="metric"><span>Total marks</span><strong id="marks">—</strong></div>
      <div class="metric"><span>Topics covered</span><strong id="topics">—</strong></div>
      <div class="metric"><span>Questions</span><strong id="count">—</strong></div>
    </div>

    <div class="grid-two">
      <div class="panel">
        <h3>Difficulty Mix by Marks</h3>
        <div class="bar-row"><span>Easy</span><div class="track"><div class="fill" id="easyBar"></div></div><strong id="easyText">—</strong></div>
        <div class="bar-row"><span>Medium</span><div class="track"><div class="fill medium" id="mediumBar"></div></div><strong id="mediumText">—</strong></div>
        <div class="bar-row"><span>Hard</span><div class="track"><div class="fill hard" id="hardBar"></div></div><strong id="hardText">—</strong></div>
        <p class="muted">Target mix is 30% Easy, 50% Medium and 20% Hard.</p>
      </div>

      <div class="panel">
        <h3>GA Convergence</h3>
        <canvas id="chart" width="700" height="300"></canvas>
        <p class="muted">Best fitness in every generation. Elitism keeps the best papers, so the line should not fall.</p>
      </div>
    </div>

    <div class="panel" id="comparePanel" style="display:none; margin-bottom:18px;">
      <h3>Measured Comparison — 20 Runs</h3>
      <div class="compare-grid">
        <div class="compare-card">
          <div class="muted">Genetic Algorithm</div>
          <strong id="gaMean">—</strong>
          <div id="gaDetail" class="muted"></div>
        </div>
        <div class="compare-card random">
          <div class="muted">Random Search Baseline</div>
          <strong id="randomMean">—</strong>
          <div id="randomDetail" class="muted"></div>
        </div>
      </div>
      <p class="muted">
        Both methods receive 9,060 paper evaluations. Random search is close;
        the GA advantage is reliability.
      </p>
    </div>

    <div class="panel">
      <h3 id="paperTitle">Generated Exam Paper</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>#</th><th>Question</th><th>Topic</th><th>Week</th><th>Difficulty</th><th>Marks</th></tr>
          </thead>
          <tbody id="paperBody"></tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  ExamForge AI · CS344L Topic 14 · Hussnain Ahmad (242816), BSCS V-C, Air University Islamabad, Pakistan.
</footer>

<script>
let currentPaper = null;

function setBusy(isBusy, message = "") {
  document.querySelectorAll("button").forEach(btn => btn.disabled = isBusy);
  const box = document.getElementById("statusBox");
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
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });
  if (!response.ok) throw new Error("Server error: " + response.status);
  return response.json();
}

function drawChart(history) {
  const canvas = document.getElementById("chart");
  const ctx = canvas.getContext("2d");
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  if (!history || history.length === 0) return;

  const pad = 42;
  const min = Math.min(...history, 0);
  const max = Math.max(...history, 100);
  const x = i => pad + i * (w - pad * 2) / Math.max(1, history.length - 1);
  const y = v => h - pad - (v - min) * (h - pad * 2) / Math.max(1, max - min);

  ctx.strokeStyle = "#dce7e1";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const yy = pad + i * (h - pad * 2) / 4;
    ctx.beginPath(); ctx.moveTo(pad, yy); ctx.lineTo(w - pad, yy); ctx.stroke();
  }

  ctx.strokeStyle = "#087a4b";
  ctx.lineWidth = 4;
  ctx.lineJoin = "round";
  ctx.beginPath();
  history.forEach((value, i) => i === 0 ? ctx.moveTo(x(i), y(value)) : ctx.lineTo(x(i), y(value)));
  ctx.stroke();

  ctx.fillStyle = "#365247";
  ctx.font = "600 15px Arial";
  ctx.fillText("Generation 0", pad, h - 12);
  ctx.fillText("Generation " + (history.length - 1), w - 150, h - 12);
  ctx.fillText("Fitness " + max.toFixed(0), pad, 22);
}

function showPaper(data, title = "Generated Exam Paper") {
  currentPaper = data;
  document.getElementById("paperTitle").textContent = title;
  document.getElementById("fitness").textContent = data.score.toFixed(2);
  document.getElementById("marks").textContent = data.total_marks + " / " + data.target_marks;
  document.getElementById("topics").textContent = data.topics_covered + " / 10";
  document.getElementById("count").textContent = data.question_count;

  const diff = data.difficulty_percent;
  document.getElementById("easyBar").style.width = diff.Easy + "%";
  document.getElementById("mediumBar").style.width = diff.Medium + "%";
  document.getElementById("hardBar").style.width = diff.Hard + "%";
  document.getElementById("easyText").textContent = diff.Easy.toFixed(1) + "%";
  document.getElementById("mediumText").textContent = diff.Medium.toFixed(1) + "%";
  document.getElementById("hardText").textContent = diff.Hard.toFixed(1) + "%";

  document.getElementById("paperBody").innerHTML = data.questions.map((q, i) => `
    <tr>
      <td>${i + 1}</td>
      <td>${q.question}</td>
      <td>${q.topic}</td>
      <td>${q.week}</td>
      <td><span class="badge ${q.difficulty}">${q.difficulty}</span></td>
      <td><strong>${q.marks}</strong></td>
    </tr>
  `).join("");

  drawChart(data.history);
}

async function generatePaper() {
  setBusy(true, "Genetic Algorithm is evolving exam papers...");
  try {
    const data = await postJson("/api/generate", {
      target_marks: Number(document.getElementById("targetMarks").value),
      min_topics: Number(document.getElementById("minTopics").value),
      seed: Number(document.getElementById("seed").value),
      population_size: Number(document.getElementById("population").value),
      generations: Number(document.getElementById("generations").value)
    });
    showPaper(data);
    setBusy(false);
  } catch (error) {
    setBusy(false, "Could not generate paper. Please check that app.py is running.");
  }
}

async function compareMethods() {
  setBusy(true, "Running GA and random search 20 times each. This takes a few seconds...");
  try {
    const data = await postJson("/api/compare");
    document.getElementById("comparePanel").style.display = "block";
    document.getElementById("gaMean").textContent = data.ga_mean.toFixed(2);
    document.getElementById("randomMean").textContent = data.random_mean.toFixed(2);
    document.getElementById("gaDetail").textContent =
      `Perfect papers: ${data.ga_perfect}/${data.runs} · Mean time: ${data.ga_time}s`;
    document.getElementById("randomDetail").textContent =
      `Perfect papers: ${data.random_perfect}/${data.runs} · Mean time: ${data.random_time}s`;
    drawChart(data.history);
    setBusy(false);
    document.getElementById("comparePanel").scrollIntoView({behavior: "smooth", block: "center"});
  } catch (error) {
    setBusy(false, "Comparison failed. Please try again.");
  }
}

async function failureTest() {
  setBusy(true, "Running impossible 500-mark failure test...");
  try {
    const data = await postJson("/api/failure");
    showPaper(data, "Failure Test — Requested 500 Marks");
    setBusy(false, data.message + ` Achieved ${data.total_marks} / 500 marks with fitness ${data.score.toFixed(2)}.`);
  } catch (error) {
    setBusy(false, "Failure test could not run.");
  }
}

function downloadPaper() {
  if (!currentPaper) return;
  const lines = [
    "ExamForge AI - Generated Exam Paper",
    "CS344L Artificial Intelligence Lab | Topic 14",
    "Hussnain Ahmad (242816) | BSCS V-C | Air University Islamabad",
    "",
    ...currentPaper.questions.map((q, i) =>
      `${i + 1}. [${q.topic} | Week ${q.week} | ${q.difficulty} | ${q.marks} marks] ${q.question}`
    ),
    "",
    `Total marks: ${currentPaper.total_marks} / ${currentPaper.target_marks}`,
    `Topics covered: ${currentPaper.topics_covered} / 10`,
    `Fitness score: ${currentPaper.score.toFixed(2)}`
  ];
  const blob = new Blob([lines.join("\n")], {type: "text/plain"});
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "examforge-paper.txt";
  link.click();
  URL.revokeObjectURL(link.href);
}

generatePaper();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/questions":
            self.send_json({"questions": QUESTIONS})
        else:
            self.send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            data = {}

        try:
            if self.path == "/api/generate":
                self.send_json(generate_paper(data))
            elif self.path == "/api/compare":
                self.send_json(compare_methods(runs=20))
            elif self.path == "/api/failure":
                self.send_json(failure_test())
            else:
                self.send_json({"error": "Not found"}, status=404)
        except Exception as error:
            self.send_json({"error": str(error)}, status=500)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("ExamForge AI frontend is running at http://localhost:8000")
    print("Press Ctrl+C to stop.")
    webbrowser.open("http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nExamForge AI stopped.")


if __name__ == "__main__":
    main()
