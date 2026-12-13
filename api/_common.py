"""Shared backend logic for ExamForge AI Vercel serverless functions."""

import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from exam_generator import (  # noqa: E402
    fitness,
    load_questions,
    paper_summary,
    run_ga,
    run_random_search,
)

QUESTIONS = load_questions(str(ROOT / "questions.csv"))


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
    target_marks = max(10, min(200, int(data.get("target_marks", 50))))
    min_topics = max(1, min(10, int(data.get("min_topics", 8))))
    seed = int(data.get("seed", 42))
    population_size = max(10, min(120, int(data.get("population_size", 60))))
    generations = max(10, min(300, int(data.get("generations", 150))))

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
    ga_scores, random_scores = [], []
    ga_times, random_times = [], []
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


def read_json(handler):
    length = int(handler.headers.get("Content-Length", 0))
    raw = handler.rfile.read(length) if length else b"{}"
    try:
        return json.loads(raw.decode("utf-8") or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def send_json(handler, data, status=200):
    body = json.dumps(data).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)
