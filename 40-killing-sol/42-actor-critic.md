---
marp: true
theme: imt
paginate: true
backgroundImage: url('../style/bg-imt.svg')
---

# Reinforcement with <br /> Deep Learning
### a Discussion

<br />
<br />

**Guillaume.Lozenguez**
[@imt-nord-europe.fr](mailto:guillaume.lozenguez@imt-nord-europe.fr)

![bg](../style/bg-tittle-lite.svg)

<br />

---
<!-- --------------------------------------------------------------- -->

## Basic approach - Random Exploration Tree

#### Explore locally possible evolution from the current state.

![](./deep-decision-arch.svg)

---
<!-- --------------------------------------------------------------- -->

## Monte Carlo Tree Search: The Idea

<br />

![width:720](./mcts-tree.svg)

- **Plan by sampling** many simulated games from the current state
- Build a **partial tree**: nodes are states, edges are actions
- Focus simulations on the most promising branches
- Requires a **simulator** (potentially incomplete model)

---
<!-- --------------------------------------------------------------- -->

## MCTS: Four Steps

<br />

![width:1050](./mcts-cycle.svg)

<br />

1. **Selection** — follow the tree policy until a leaf
2. **Expansion** — add one child to the tree
3. **Simulation** — play a rollout to a terminal state
4. **Backpropagation** — update $Q$ and $N$ along the path

<br />

> Repeat thousands of times; choose the most visited child.

---
<!-- --------------------------------------------------------------- -->

## Basic approach - Incorporate Neural Networks

<br />

#### Incorporate Intuition as Deep Learning based Estimation

![](./deep-decision-arch1.svg)

<br />
<br />

- Cut exploration branches based on a heuristic value function


---
<!-- --------------------------------------------------------------- -->

## The "Killing Architecture" - Actor-Critic Learning

<br />

#### Use both policy and value estimation.


![](./deep-decision-arch2.svg)

<br />

1. Iterative process as for classical DRL
2. Suppose a model of the system (game)
> (see [PPO](https://en.wikipedia.org/wiki/Proximal_policy_optimization) algorithm for example).
