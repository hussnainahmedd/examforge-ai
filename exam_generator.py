import csv
import random
from collections import Counter


# Question bank and paper settings
TARGET_DIFFICULTY = {"Easy": 30, "Medium": 50, "Hard": 20}


def load_questions(filename="questions.csv"):
    questions = []
    with open(filename, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            row["id"] = int(row["id"])
            row["week"] = int(row["week"])
            row["marks"] = int(row["marks"])
            questions.append(row)
    return questions


# Paper summary and fitness
def selected_questions(chromosome, questions):
    return [q for bit, q in zip(chromosome, questions) if bit == 1]


def paper_summary(chromosome, questions):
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


# Genetic algorithm operators
def random_chromosome(rng, size, select_probability=0.12):
    return [1 if rng.random() < select_probability else 0 for _ in range(size)]


def tournament_selection(population, scores, rng, tournament_size=3):
    candidates = rng.sample(range(len(population)), tournament_size)
    winner = max(candidates, key=lambda index: scores[index])
    return population[winner][:]


def crossover(parent1, parent2, rng, crossover_rate=0.8):
    if rng.random() > crossover_rate:
        return parent1[:], parent2[:]

    point = rng.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2


def mutate(chromosome, rng, mutation_rate=0.02):
    child = chromosome[:]
    for i in range(len(child)):
        if rng.random() < mutation_rate:
            child[i] = 1 - child[i]
    return child


# Genetic algorithm and random-search baseline
def run_ga(
    questions,
    seed=42,
    target_marks=50,
    min_topics=8,
    population_size=60,
    generations=150,
):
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
