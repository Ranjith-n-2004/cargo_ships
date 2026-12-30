"""Phase 9 cells 12 and 13 adapted for variable-size registered fleets.

Each gene indexes a vessel option for one voyage. The algorithms see scores
only for sampled assignments. An overlapping schedule has no feasible score.
"""
import numpy as np

POPULATION = 12
GENERATIONS = 10


def dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


class Search:
    def __init__(self, scores):
        self.scores = scores
        self.visited = set()
        self.archive = {}
        self.evaluations = 0

    def visit(self, solution):
        self.evaluations += 1
        key = tuple(solution)
        value = self.scores.get(key)
        if value is None:
            return (float('inf'),) * 4
        if key not in self.visited:
            self.visited.add(key)
            if not any(dominates(old, value) for old in self.archive.values()):
                self.archive = {k: old for k, old in self.archive.items() if not dominates(value, old)}
                self.archive[key] = value
        return value

    def report(self):
        return dict(evaluations=self.evaluations, uniqueFeasible=len(self.visited),
                    archiveSize=len(self.archive))


def qiea(counts, scores, seed):
    rng = np.random.default_rng(seed)
    run = Search(scores)
    probabilities = [[np.full(n, 1 / n) for n in counts] for _ in range(POPULATION)]
    for generation in range(GENERATIONS):
        archive = list(run.archive)
        guide = archive[rng.integers(len(archive))] if archive else None
        strength = 0.12 * (1 - generation / GENERATIONS) + 0.015
        for individual in probabilities:
            measured = [rng.choice(len(p), p=p / p.sum()) for p in individual]
            run.visit(measured)
            if guide is None:
                continue
            for p, actual, target in zip(individual, measured, guide):
                if actual != target:
                    p *= 1 - strength
                    p[target] += strength
                np.maximum(p, 0.005, out=p)
                p /= p.sum()
    return run


def moqpso(counts, scores, seed):
    rng = np.random.default_rng(seed)
    run = Search(scores)
    dims = len(counts)

    def encode(solution):
        return (np.asarray(solution) + rng.random(dims)) / counts

    positions = np.zeros((POPULATION, dims))
    best = []
    for i in range(POPULATION):
        solution = [rng.integers(n) for n in counts]
        positions[i] = encode(solution)
        best.append(run.visit(solution))
    personal = positions.copy()
    for generation in range(1, GENERATIONS):
        archive = list(run.archive)
        mean = personal.mean(axis=0)
        beta = 1 - 0.5 * generation / GENERATIONS
        for i, position in enumerate(positions):
            if archive:
                leader = encode(archive[rng.integers(len(archive))])
                phi = rng.random(dims)
                attractor = phi * personal[i] + (1 - phi) * leader
                u = np.maximum(rng.random(dims), 1e-12)
                direction = np.where(rng.random(dims) < 0.5, -1, 1)
                step = direction * beta * np.abs(mean - position) * np.log(1 / u)
                updated = np.clip(attractor + step, 0, 1 - 1e-12)
            else:
                # No feasible leader yet. Sample again without using the exact front.
                updated = rng.random(dims)
            solution = (updated * counts).astype(int)
            value = run.visit(solution)
            if dominates(value, best[i]) or (not dominates(best[i], value) and rng.random() < 0.5):
                personal[i] = encode(solution)
                best[i] = value
            positions[i] = updated
    return run
