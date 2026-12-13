"""
ExamForge AI - main program (command-line menu).

CS344L Artificial Intelligence Lab, Topic 14 - Exam Paper Generator
Hussnain Ahmad (242816), BSCS V-C, Air University Islamabad

How to run (PyCharm):
    1. Open this project folder in PyCharm.
    2. Make sure questions.csv is in the same folder as main.py.
    3. Right-click main.py -> Run 'main'   (or press the green Run button)
    4. Use the menu: 1 = generate paper, 2 = GA vs random comparison,
       3 = failure test, 4 = exit.
    Note: option 2 also saves convergence.png and comparison.png.
    It needs matplotlib (pip install matplotlib). Options 1 and 3 work
    without it.
"""

import statistics
import time

from exam_generator import (
    fitness,
    load_questions,
    paper_summary,
    run_ga,
    run_random_search,
)


def print_paper(chromosome, questions, target_marks=50, min_topics=8):
    """Print the generated paper in a simple readable format."""
    summary = paper_summary(chromosome, questions)
    score = fitness(chromosome, questions, target_marks, min_topics)

    print("\nGenerated Exam Paper")
    print("-" * 70)
    for number, q in enumerate(summary["selected"], start=1):
        print(
            f"{number}. [{q['topic']} | Week {q['week']} | "
            f"{q['difficulty']} | {q['marks']} marks] {q['question']}"
        )

    print("-" * 70)
    print(f"Questions selected: {summary['question_count']}")
    print(f"Total marks: {summary['total_marks']} / {target_marks}")
    print(f"Topics covered: {summary['topics_covered']} / 10")
    print(
        "Difficulty by marks: "
        f"Easy {summary['difficulty_percent']['Easy']:.1f}%, "
        f"Medium {summary['difficulty_percent']['Medium']:.1f}%, "
        f"Hard {summary['difficulty_percent']['Hard']:.1f}%"
    )
    print(f"Fitness score: {score:.2f}")


def save_graphs(history, ga_scores, random_scores):
    """Save the two result graphs as PNG files (needs matplotlib)."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed, so graphs were not saved.")
        return

    # Graph 1: best fitness of the GA in every generation.
    plt.figure()
    plt.plot(history)
    plt.xlabel("Generation")
    plt.ylabel("Best fitness")
    plt.title("Genetic Algorithm Convergence")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("convergence.png", dpi=150)
    plt.close()

    # Graph 2: mean best fitness, GA vs random search.
    plt.figure()
    means = [statistics.mean(ga_scores), statistics.mean(random_scores)]
    bars = plt.bar(["Genetic Algorithm", "Random Search"], means)
    for bar, value in zip(bars, means):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value + 1,
            f"{value:.2f}",
            ha="center",
        )
    plt.ylim(0, 110)
    plt.ylabel("Mean best fitness")
    plt.title("GA vs Random Search")
    plt.tight_layout()
    plt.savefig("comparison.png", dpi=150)
    plt.close()

    print("Graphs saved: convergence.png and comparison.png")


def compare_methods(questions, runs=20):
    """
    Fair comparison: run GA and random search with the same seeds.
    Random search gets 9060 trials, the same number of papers the GA
    evaluates (60 x 151), so neither method gets extra chances.
    """
    ga_scores = []
    random_scores = []
    ga_times = []
    random_times = []
    first_history = None

    for seed in range(runs):
        start = time.time()
        chromosome, history = run_ga(questions, seed=seed)
        ga_times.append(time.time() - start)
        ga_scores.append(fitness(chromosome, questions))
        if first_history is None:
            first_history = history

        start = time.time()
        chromosome, score = run_random_search(questions, seed=seed)
        random_times.append(time.time() - start)
        random_scores.append(score)

    print(f"\nComparison over {runs} runs (seeds 0-{runs - 1})")
    print("-" * 70)
    print(f"GA mean best fitness:     {statistics.mean(ga_scores):.2f}")
    print(f"Random mean best fitness: {statistics.mean(random_scores):.2f}")
    print(f"GA best fitness:          {max(ga_scores):.2f}")
    print(f"Random best fitness:      {max(random_scores):.2f}")
    print(f"GA perfect papers (100):  {sum(1 for s in ga_scores if s == 100)}/{runs}")
    print(
        "Random perfect papers:    "
        f"{sum(1 for s in random_scores if s == 100)}/{runs}"
    )
    print(f"GA mean time:             {statistics.mean(ga_times):.3f} seconds")
    print(f"Random mean time:         {statistics.mean(random_times):.3f} seconds")

    save_graphs(first_history, ga_scores, random_scores)
    return ga_scores, random_scores


def failure_test(questions):
    """
    Honest failure case: ask for a 500-mark paper when the whole bank
    only has 440 marks. The GA can only select what exists, so it
    fails to reach the target. This shows the limit of the method:
    the quality of the paper depends on the quality/size of the bank.
    """
    print("\nFailure Test: requesting a 500-mark paper")
    print("The complete question bank contains only 440 marks.")
    chromosome, _ = run_ga(questions, seed=42, target_marks=500)
    summary = paper_summary(chromosome, questions)
    score = fitness(chromosome, questions, target_marks=500)
    print(f"Questions selected: {summary['question_count']} / 80")
    print(f"Total marks achieved: {summary['total_marks']} / 500")
    print(f"Topics covered: {summary['topics_covered']} / 10")
    print(f"Fitness score: {score:.2f}")
    print("Result: the GA cannot create marks that do not exist in the bank.")


def main():
    questions = load_questions("questions.csv")
    print("=" * 70)
    print("ExamForge AI - Genetic Algorithm Exam Paper Generator")
    print("CS344L Artificial Intelligence Lab | Topic 14")
    print("Hussnain Ahmad (242816) | BSCS V-C | Air University Islamabad")
    print("=" * 70)
    print(f"Loaded {len(questions)} questions from questions.csv")

    while True:
        print("\nMenu")
        print("1. Generate 50-mark paper")
        print("2. Compare GA with random search (20 runs)")
        print("3. Run failure test")
        print("4. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            chromosome, _ = run_ga(questions, seed=42)
            print_paper(chromosome, questions)
        elif choice == "2":
            compare_methods(questions, runs=20)
        elif choice == "3":
            failure_test(questions)
        elif choice == "4":
            print("Goodbye.")
            break
        else:
            print("Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
