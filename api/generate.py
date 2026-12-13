"""Self-contained Vercel function for ExamForge AI.

The question bank and GA logic are embedded in this file so Vercel does
not need to bundle questions.csv or import another project module.
The readable source version remains in exam_generator.py + questions.csv.
"""

import json
import random
import statistics
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler

QUESTIONS = [
    {
        "id": 1,
        "question": "Define Artificial Intelligence in your own words.",
        "topic": "Introduction and Agents",
        "week": 1,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 2,
        "question": "What is a rational agent?",
        "topic": "Introduction and Agents",
        "week": 2,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 3,
        "question": "Differentiate between weak AI and strong AI with examples.",
        "topic": "Introduction and Agents",
        "week": 1,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 4,
        "question": "Explain the structure of a simple reflex agent.",
        "topic": "Introduction and Agents",
        "week": 2,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 5,
        "question": "Compare model-based and goal-based agents.",
        "topic": "Introduction and Agents",
        "week": 2,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 6,
        "question": "Design a utility-based agent for a smart traffic system and explain its components.",
        "topic": "Introduction and Agents",
        "week": 2,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 7,
        "question": "Analyze ethical issues of AI in the Pakistan context.",
        "topic": "Introduction and Agents",
        "week": 1,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 8,
        "question": "Evaluate which agent type is best for a self-driving car and justify your answer.",
        "topic": "Introduction and Agents",
        "week": 2,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 9,
        "question": "Define state space and goal test in problem solving.",
        "topic": "Search",
        "week": 3,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 10,
        "question": "What is the difference between BFS and DFS?",
        "topic": "Search",
        "week": 3,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 11,
        "question": "Explain iterative deepening depth-first search.",
        "topic": "Search",
        "week": 3,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 12,
        "question": "Compare uniform cost search and A star search.",
        "topic": "Search",
        "week": 4,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 13,
        "question": "Explain admissible and consistent heuristics.",
        "topic": "Search",
        "week": 4,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 14,
        "question": "Apply A star search on a given graph and show all steps.",
        "topic": "Search",
        "week": 4,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 15,
        "question": "Analyze when bidirectional search is better than BFS.",
        "topic": "Search",
        "week": 4,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 16,
        "question": "Evaluate completeness and optimality of major search strategies.",
        "topic": "Search",
        "week": 4,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 17,
        "question": "Define a Constraint Satisfaction Problem.",
        "topic": "CSP",
        "week": 5,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 18,
        "question": "What are variables domains and constraints in a CSP?",
        "topic": "CSP",
        "week": 5,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 19,
        "question": "Explain map coloring as a CSP.",
        "topic": "CSP",
        "week": 5,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 20,
        "question": "Explain backtracking search for CSPs.",
        "topic": "CSP",
        "week": 5,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 21,
        "question": "Differentiate between forward checking and arc consistency.",
        "topic": "CSP",
        "week": 5,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 22,
        "question": "Solve a given N-Queens problem using backtracking and show the search tree.",
        "topic": "CSP",
        "week": 5,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 23,
        "question": "Analyze why variable ordering matters in CSPs.",
        "topic": "CSP",
        "week": 5,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 24,
        "question": "Evaluate CSP methods for university timetabling.",
        "topic": "CSP",
        "week": 5,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 25,
        "question": "Define a Markov chain.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 26,
        "question": "What is the Markov assumption?",
        "topic": "Markov Models",
        "week": 6,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 27,
        "question": "Explain transition probabilities with a weather example.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 28,
        "question": "Differentiate between Markov chains and Hidden Markov Models.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 29,
        "question": "Explain states actions and rewards in a Markov Decision Process.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 30,
        "question": "Apply the Viterbi idea to find the most likely hidden state sequence in a given example.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 31,
        "question": "Analyze limitations of the Markov assumption in real systems.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 32,
        "question": "Evaluate HMMs for Roman-Urdu part-of-speech tagging.",
        "topic": "Markov Models",
        "week": 6,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 33,
        "question": "Define adversarial search.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 34,
        "question": "What is a game tree?",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 35,
        "question": "Explain the minimax algorithm.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 36,
        "question": "Explain alpha-beta pruning with an example.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 37,
        "question": "Differentiate between minimax and expectimax.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 38,
        "question": "Apply minimax with alpha-beta pruning on a given game tree and mark pruned branches.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 39,
        "question": "Analyze the effect of move ordering on alpha-beta pruning.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 40,
        "question": "Evaluate evaluation functions for an Othello playing agent.",
        "topic": "Adversarial Search",
        "week": 7,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 41,
        "question": "Define a Genetic Algorithm.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 42,
        "question": "What is a chromosome in a Genetic Algorithm?",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 43,
        "question": "Explain selection crossover and mutation.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 44,
        "question": "Differentiate between fitness and objective function.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 45,
        "question": "Explain elitism and tournament selection.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 46,
        "question": "Apply a Genetic Algorithm to the Eight Queens problem and explain encoding and fitness.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 47,
        "question": "Analyze the effect of very high and very low mutation rates.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 48,
        "question": "Evaluate Genetic Algorithms for exam paper generation against random selection.",
        "topic": "Genetic Algorithms",
        "week": 8,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 49,
        "question": "Define a knowledge base.",
        "topic": "Knowledge-Based Agents",
        "week": 9,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 50,
        "question": "What is propositional logic?",
        "topic": "Knowledge-Based Agents",
        "week": 9,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 51,
        "question": "Explain entailment and inference.",
        "topic": "Knowledge-Based Agents",
        "week": 9,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 52,
        "question": "Compare forward chaining and backward chaining.",
        "topic": "Knowledge-Based Agents",
        "week": 10,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 53,
        "question": "Explain knowledge representation in expert systems.",
        "topic": "Knowledge-Based Agents",
        "week": 10,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 54,
        "question": "Convert given sentences to CNF and apply resolution to prove a conclusion.",
        "topic": "Knowledge-Based Agents",
        "week": 9,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 55,
        "question": "Analyze limitations of rule-based expert systems.",
        "topic": "Knowledge-Based Agents",
        "week": 10,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 56,
        "question": "Evaluate a crop disease advisory expert system with explanation facility.",
        "topic": "Knowledge-Based Agents",
        "week": 10,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 57,
        "question": "Define a perceptron.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 58,
        "question": "What is an activation function?",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 59,
        "question": "Explain weights and bias in a neural network.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 60,
        "question": "Differentiate between perceptron and multi-layer perceptron.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 61,
        "question": "Explain gradient descent in simple words.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 62,
        "question": "Explain backpropagation step by step for a small neural network.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 63,
        "question": "Analyze why a single perceptron cannot solve XOR.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 64,
        "question": "Evaluate neural networks for image classification with advantages and limitations.",
        "topic": "Neural Networks",
        "week": 11,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 65,
        "question": "Define Natural Language Processing.",
        "topic": "Generative Models and NLP",
        "week": 13,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 66,
        "question": "What is a large language model?",
        "topic": "Generative Models and NLP",
        "week": 12,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 67,
        "question": "Explain sentiment analysis with an example.",
        "topic": "Generative Models and NLP",
        "week": 13,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 68,
        "question": "Differentiate between BERT and GPT models.",
        "topic": "Generative Models and NLP",
        "week": 13,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 69,
        "question": "Explain prompting techniques for generative AI.",
        "topic": "Generative Models and NLP",
        "week": 12,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 70,
        "question": "Explain the transformer idea and attention in simple words.",
        "topic": "Generative Models and NLP",
        "week": 13,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 71,
        "question": "Analyze challenges and ethics of generative models.",
        "topic": "Generative Models and NLP",
        "week": 12,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 72,
        "question": "Evaluate agentic NLP applications with risks and benefits.",
        "topic": "Generative Models and NLP",
        "week": 12,
        "marks": 10,
        "difficulty": "Hard"
    },
    {
        "id": 73,
        "question": "Define supervised and unsupervised learning.",
        "topic": "Machine Learning",
        "week": 14,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 74,
        "question": "What is regression?",
        "topic": "Machine Learning",
        "week": 15,
        "marks": 2,
        "difficulty": "Easy"
    },
    {
        "id": 75,
        "question": "Explain K-means clustering with an example.",
        "topic": "Machine Learning",
        "week": 15,
        "marks": 5,
        "difficulty": "Easy"
    },
    {
        "id": 76,
        "question": "Differentiate between classification and regression.",
        "topic": "Machine Learning",
        "week": 14,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 77,
        "question": "Explain decision trees and overfitting.",
        "topic": "Machine Learning",
        "week": 15,
        "marks": 5,
        "difficulty": "Medium"
    },
    {
        "id": 78,
        "question": "Apply KNN and logistic regression ideas to a given dataset problem and compare them.",
        "topic": "Machine Learning",
        "week": 14,
        "marks": 10,
        "difficulty": "Medium"
    },
    {
        "id": 79,
        "question": "Analyze why scaling matters for distance-based models.",
        "topic": "Machine Learning",
        "week": 15,
        "marks": 5,
        "difficulty": "Hard"
    },
    {
        "id": 80,
        "question": "Evaluate Bayesian methods for prediction with advantages and limitations.",
        "topic": "Machine Learning",
        "week": 15,
        "marks": 10,
        "difficulty": "Hard"
    }
]

TARGET_DIFFICULTY = {"Easy": 30, "Medium": 50, "Hard": 20}


def selected_questions(chromosome, questions):
    """Return only the questions whose bit is 1 in the chromosome."""
    return [q for bit, q in zip(chromosome, questions) if bit == 1]


def paper_summary(chromosome, questions):
    """Calculate marks, topic coverage and difficulty mix of a paper."""
    selected = selected_questions(chromosome, questions)
    total_marks = sum(q["marks"] for q in selected)
    topics = {q["topic"] for q in selected}
    difficulty_marks = Counter()

    for q in selected:
        difficulty_marks[q["difficulty"]] += q["marks"]

    if total_marks == 0:
        difficulty_percent = {name: 0 for name in TARGET_DIFFICULTY}
    else:
        difficulty_percent = {
            name: difficulty_marks[name] * 100 / total_marks
            for name in TARGET_DIFFICULTY
        }

    return {
        "selected": selected,
        "question_count": len(selected),
        "total_marks": total_marks,
        "topics_covered": len(topics),
        "difficulty_percent": difficulty_percent,
    }


def fitness(chromosome, questions, target_marks=50, min_topics=8):
    """
    Fitness score of one paper. Higher is better, 100 is perfect.

    Start from 100 and subtract penalties:
      - marks penalty:      2 points for every mark away from the target
      - topic penalty:      5 points for every missing topic (below 8)
      - difficulty penalty: 0.4 x total difference from the 30/50/20 mix
    An empty paper gets -100 so it is never selected.
    """
    summary = paper_summary(chromosome, questions)

    if summary["question_count"] == 0:
        return -100

    marks_penalty = 2 * abs(summary["total_marks"] - target_marks)
    missing_topics = max(0, min_topics - summary["topics_covered"])
    topic_penalty = 5 * missing_topics

    difficulty_difference = sum(
        abs(summary["difficulty_percent"][name] - TARGET_DIFFICULTY[name])
        for name in TARGET_DIFFICULTY
    )
    difficulty_penalty = 0.4 * difficulty_difference

    return 100 - marks_penalty - topic_penalty - difficulty_penalty


def random_chromosome(rng, size, select_probability=0.12):
    """
    Make one random paper. Each question is selected with probability
    0.12, so a random paper has about 80 x 0.12 = 9.6 questions, which
    is close to the size of a real 50-mark paper in this bank.
    """
    return [1 if rng.random() < select_probability else 0 for _ in range(size)]


def tournament_selection(population, scores, rng, tournament_size=3):
    """Pick 3 random papers and return the fittest one as a parent."""
    candidates = rng.sample(range(len(population)), tournament_size)
    winner = max(candidates, key=lambda index: scores[index])
    return population[winner][:]


def crossover(parent1, parent2, rng, crossover_rate=0.8):
    """
    Single-point crossover: choose one cut point and swap the tails of
    the two parents to make two children. With probability 0.2 the
    parents are copied unchanged.
    """
    if rng.random() > crossover_rate:
        return parent1[:], parent2[:]

    point = rng.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2


def mutate(chromosome, rng, mutation_rate=0.02):
    """Flip each bit with probability 0.02 (add/remove a question)."""
    child = chromosome[:]
    for i in range(len(child)):
        if rng.random() < mutation_rate:
            child[i] = 1 - child[i]
    return child


def run_ga(
    questions,
    seed=42,
    target_marks=50,
    min_topics=8,
    population_size=60,
    generations=150,
):
    """
    Run the Genetic Algorithm.

    Population = 60 papers, generations = 150.
    Elitism: the best 2 papers of every generation go to the next
    generation unchanged, so the best fitness never goes down.
    Returns the best chromosome and the best-fitness history
    (used for the convergence graph).
    """
    rng = random.Random(seed)
    population = [
        random_chromosome(rng, len(questions)) for _ in range(population_size)
    ]
    history = []

    for generation in range(generations + 1):
        scores = [
            fitness(chromosome, questions, target_marks, min_topics)
            for chromosome in population
        ]
        best_index = max(range(population_size), key=lambda i: scores[i])
        history.append(scores[best_index])

        if generation == generations:
            break

        ranked = sorted(
            range(population_size), key=lambda i: scores[i], reverse=True
        )
        # Elitism: keep the top 2 papers as they are.
        new_population = [population[ranked[0]][:], population[ranked[1]][:]]

        while len(new_population) < population_size:
            parent1 = tournament_selection(population, scores, rng)
            parent2 = tournament_selection(population, scores, rng)
            child1, child2 = crossover(parent1, parent2, rng)
            new_population.append(mutate(child1, rng))
            if len(new_population) < population_size:
                new_population.append(mutate(child2, rng))

        population = new_population

    best_chromosome = population[best_index]
    return best_chromosome, history


def run_random_search(
    questions,
    seed=42,
    target_marks=50,
    min_topics=8,
    trials=9060,
):
    """
    Baseline method: generate completely random papers and keep the
    best one. trials = 9060 because the GA evaluates
    60 papers x 151 generations = 9060 papers, so both methods get
    the same number of chances (equal-evaluation comparison).
    """
    rng = random.Random(seed)
    best_chromosome = None
    best_score = -10**9

    for _ in range(trials):
        chromosome = random_chromosome(rng, len(questions))
        score = fitness(chromosome, questions, target_marks, min_topics)
        if score > best_score:
            best_score = score
            best_chromosome = chromosome

    return best_chromosome, best_score


def paper_payload(chromosome, target_marks=50, min_topics=8, history=None):
    summary = paper_summary(chromosome, QUESTIONS)
    return {
        "score": round(fitness(chromosome, QUESTIONS, target_marks, min_topics), 2),
        "question_count": summary["question_count"],
        "total_marks": summary["total_marks"],
        "target_marks": target_marks,
        "topics_covered": summary["topics_covered"],
        "difficulty_percent": {k: round(v, 1) for k, v in summary["difficulty_percent"].items()},
        "questions": summary["selected"],
        "history": [round(v, 2) for v in (history or [])],
    }

def generate_paper(data):
    target_marks = max(10, min(200, int(data.get("target_marks", 50))))
    min_topics = max(1, min(10, int(data.get("min_topics", 8))))
    seed = int(data.get("seed", 42))
    population_size = max(10, min(120, int(data.get("population_size", 60))))
    generations = max(10, min(300, int(data.get("generations", 150))))
    start = time.time()
    chromosome, history = run_ga(QUESTIONS, seed=seed, target_marks=target_marks,
        min_topics=min_topics, population_size=population_size, generations=generations)
    result = paper_payload(chromosome, target_marks, min_topics, history)
    result["time_seconds"] = round(time.time() - start, 3)
    result["seed"] = seed
    return result

def compare_methods(runs=20):
    ga_scores, random_scores, ga_times, random_times = [], [], [], []
    first_history = []
    for seed in range(runs):
        start = time.time(); chromosome, history = run_ga(QUESTIONS, seed=seed)
        ga_times.append(time.time() - start); ga_scores.append(fitness(chromosome, QUESTIONS))
        if seed == 0: first_history = history
        start = time.time(); _, score = run_random_search(QUESTIONS, seed=seed)
        random_times.append(time.time() - start); random_scores.append(score)
    return {"runs": runs, "ga_mean": round(statistics.mean(ga_scores), 2),
        "random_mean": round(statistics.mean(random_scores), 2),
        "ga_perfect": sum(1 for s in ga_scores if s == 100),
        "random_perfect": sum(1 for s in random_scores if s == 100),
        "ga_time": round(statistics.mean(ga_times), 3),
        "random_time": round(statistics.mean(random_times), 3),
        "ga_scores": [round(s, 2) for s in ga_scores],
        "random_scores": [round(s, 2) for s in random_scores],
        "history": [round(v, 2) for v in first_history]}

def failure_test():
    chromosome, history = run_ga(QUESTIONS, seed=42, target_marks=500)
    result = paper_payload(chromosome, target_marks=500, history=history)
    result["bank_total_marks"] = sum(q["marks"] for q in QUESTIONS)
    result["message"] = ("The complete question bank contains only 440 marks, so a "
        "500-mark paper is impossible. The GA cannot create marks that do not exist in the bank.")
    return result

def read_json(handler):
    length = int(handler.headers.get("Content-Length", 0))
    raw = handler.rfile.read(length) if length else b"{}"
    try: return json.loads(raw.decode("utf-8") or "{}")
    except Exception: return {}

def send_json(handler, data, status=200):
    body = json.dumps(data).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers(); handler.wfile.write(body)

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try: send_json(self, generate_paper(read_json(self)))
        except Exception as error: send_json(self, {"error": str(error)}, status=500)
    def do_GET(self): send_json(self, generate_paper({}))
