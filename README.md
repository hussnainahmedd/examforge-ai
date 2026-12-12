# CS344L Exam Paper Generator

**Course:** CS344L Artificial Intelligence Lab  
**Topic:** 14 - Exam Paper Generator (Genetic Algorithms, Week 8)  
**Student:** Hussnain Ahmad (242816)  
**Mode:** Solo

## Idea

A simple Python program that uses a Genetic Algorithm to select questions from a CS344 question bank and build an exam paper that balances:

- Total marks
- Topic coverage
- Difficulty spread

The Genetic Algorithm will be compared with a simple random-selection baseline using measured results. Failure cases will also be reported honestly.

## Easy Scope

- Plain Python in PyCharm
- One small CSV question bank
- Simple binary chromosome: `1` means a question is selected, `0` means it is not
- Command-line interface only
- One random baseline
- Two graphs
- One impossible-request failure test
- No website, database, API, model training, or large downloads

## Question Bank Plan

80 questions in total: 10 course groups with 8 questions each.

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

Each question will have only these fields: `id`, `question`, `topic`, `week`, `marks`, and `difficulty`.

## Course Outcomes

- **CLO-2 (Implement):** Implement a classical AI technique, the Genetic Algorithm.
- **CLO-3 (Analyze):** Analyze measured results against a baseline and explain limitations.

## Status

Repository created. Project implementation has not started yet.
