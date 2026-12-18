# ExamForge AI

### Genetic Algorithm Exam Paper Generator

**Course:** CS344L Artificial Intelligence Lab
**Topic:** 14 - Exam Paper Generator (Genetic Algorithms, Week 8)
**Student:** Hussnain Ahmad (242816), BSCS V-C
**University:** Air University, Islamabad, Pakistan
**Mode:** Solo
**Live Interface:** https://examforge-paper.vercel.app

## The Problem

Making a balanced exam paper by hand takes time. The teacher has to hit the
exact total marks, cover enough topics from the course outline, and keep a
fair mix of easy, medium and hard questions. ExamForge AI uses a Genetic
Algorithm (GA) to search for a good combination of questions from a small
CS344 question bank.

Target paper:

- Total marks: **50**
- Topic coverage: **at least 8 out of 10** course topics
- Difficulty mix by marks: **Easy 30%, Medium 50%, Hard 20%**

## How It Works (simple words)

- One **chromosome** = one possible paper. It is 80 bits long, one bit per
  question in the bank. `1` = question selected, `0` = not selected.
- **Fitness** starts at 100 and subtracts penalties: 2 points per mark away
  from 50, 5 points per missing topic (below 8), and 0.4 x the total
  difficulty difference from the 30/50/20 target. 100 is a perfect paper.
- **Selection:** tournament selection (pick 3 random papers, fittest wins).
- **Crossover:** single-point crossover with rate 0.8.
- **Mutation:** each bit flips with probability 0.02.
- **Elitism:** the best 2 papers of each generation survive unchanged.
- Population 60, generations 150.

## Baseline

To check if the GA is actually useful, it is compared with **random search**:
generate completely random papers and keep the best one. The comparison is
fair because both methods evaluate the same number of papers
(GA: 60 x 151 = 9060, random search: 9060 trials), using the same seeds.

## Question Bank

`questions.csv` has **80 questions**: 10 course groups x 8 questions each,
following the CS344 outline. Total bank marks = 440.
Each question has: `id`, `question`, `topic`, `week`, `marks`, `difficulty`.

1. Introduction and Agents (Weeks 1-2)
2. Search (Weeks 3-4)
3. Constraint Satisfaction Problems (Week 5)
4. Markov Models (Week 6)
5. Adversarial Search (Week 7)
6. Genetic Algorithms (Week 8)
7. Knowledge-Based Agents (Weeks 9-10)
8. Neural Networks (Week 11)
9. Generative Models and NLP (Weeks 12-13)
10. Machine Learning (Weeks 14-15)

## Measured Results (20 runs, seeds 0-19)

| Method | Mean best fitness | Perfect papers (100) | Mean time |
|---|---|---|---|
| Genetic Algorithm | 100.00 | 20/20 | ~0.20 s |
| Random Search | 99.38 | 16/20 | ~0.16 s |

Honest reading: random search is close, because this bank is small and many
perfect papers exist in it. The GA's advantage is **reliability** - it found
a perfect paper in every run, random search missed in 4 out of 20 runs.
Random search is slightly faster per run.

Demo paper (interface Generate button, seed 42): 11 questions, 50/50 marks, 8/10 topics,
Easy 30% / Medium 50% / Hard 20%, fitness 100.00.

Failure test (interface Failure Test button): asking for a 500-mark paper fails - the whole
bank only has 440 marks, so the GA selects all 80 questions and reaches
440/500. The GA cannot create marks that do not exist in the bank.

## Files

| File | Purpose |
|---|---|
| `index.html` | Web interface frontend (deployed on Vercel) |
| `api/` | Python serverless API functions for Vercel |
| `app.py` | Local interface server, no extra library needed |
| `main.py` | Command-line menu (offline backup) |
| `exam_generator.py` | GA, fitness function, random-search baseline |
| `questions.csv` | 80-question CS344 question bank |
| `convergence.png` | Best fitness per generation graph |
| `comparison.png` | GA vs random search graph |
| `242816_ExamForge_AI_Report.docx` | Project report |
| `242816_ExamForge_AI_Viva_Prep.docx` | Viva preparation notes |

## Interface

Live on Vercel: https://examforge-paper.vercel.app

The interface lets you change total marks, minimum topics, seed, population
size and generations. It shows the generated paper, fitness score, difficulty
mix, GA convergence graph, GA vs random comparison, failure test, and a
full-paper PDF download button and a text download button.

- `index.html` is the frontend.
- `api/generate.py`, `api/compare.py`, `api/failure.py` and `api/pdf.py` are
  self-contained Python serverless functions on Vercel. The question bank is
  embedded in the GA functions so deployment does not depend on file bundling.
- `exam_generator.py` contains the actual Genetic Algorithm logic.
- `api/pdf.py` generates the complete exam paper as a proper PDF.

## How to Run Locally (Windows)

Clone the project:

```powershell
git clone https://github.com/hussnainahmedd/examforge-ai.git
cd examforge-ai
pip install -r requirements.txt
```

Web interface:

```powershell
python app.py
```

Then open http://localhost:8000 in your browser.

PyCharm:

1. Open the cloned `examforge-ai` folder in PyCharm.
2. Right-click `main.py` and choose **Run 'main'**, or run `app.py` for the web interface.

VS Code:

1. Open the cloned `examforge-ai` folder in VS Code.
2. Open `main.py` and press the Run button, or use the terminal commands above.

Menu: `1` generate 50-mark paper, `2` compare GA with random search
(20 runs, also saves the two graphs), `3` failure test, `4` exit.
Only menu option 2 needs matplotlib, which is listed in `requirements.txt`.

## Course Outcomes

- **CLO-2 (Implement):** Implement a classical AI technique, the Genetic
  Algorithm (Week 8).
- **CLO-3 (Analyze):** Analyze measured results against a baseline and
  explain limitations honestly.
