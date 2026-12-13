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
import importlib.util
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



# Reuse the same PDF builder that Vercel uses in api/pdf.py.
_pdf_spec = importlib.util.spec_from_file_location("examforge_pdf", BASE_DIR / "api" / "pdf.py")
_pdf_module = importlib.util.module_from_spec(_pdf_spec)
_pdf_spec.loader.exec_module(_pdf_module)
build_pdf = _pdf_module.build_pdf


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
            body = (BASE_DIR / "index.html").read_bytes()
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
            elif self.path == "/api/pdf":
                pdf = build_pdf(data)
                self.send_response(200)
                self.send_header("Content-Type", "application/pdf")
                self.send_header("Content-Disposition", 'attachment; filename="ExamForge-AI-Paper.pdf"')
                self.send_header("Content-Length", str(len(pdf)))
                self.end_headers()
                self.wfile.write(pdf)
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
