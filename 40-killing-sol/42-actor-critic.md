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

## Basic approach - Incorporate Neural Networks

#### Incorporate Intuition as Deep Learning based Estimation

![](./deep-decision-arch1.svg)

- Cut exploration branches based on a heuristic value function

---
<!-- --------------------------------------------------------------- -->

## Monte Carlo Tree Search: The Idea

<br />

![width:720](./mcts-tree.svg)

- **Plan by sampling** many simulated games from the current state
- Build a **partial tree**: nodes are states, edges are actions
- Focus simulations on the most promising branches
- Requires a **simulator**; choose an action from the root statistics

---
<!-- --------------------------------------------------------------- -->

## MCTS: Four Steps

<br />

![width:850](./mcts-cycle.svg)

<br />

1. **Selection** — follow the tree policy until a leaf
2. **Expansion** — add one child to the tree
3. **Simulation** — play a rollout to a terminal state
4. **Backpropagation** — update $Q$ and $N$ along the path

<br />

> Repeat thousands of times; choose the most visited child.

---
<!-- --------------------------------------------------------------- -->

## Selection: UCT

<br />

### Upper Confidence bounds applied to Trees

$$\mathit{UCT}(s,a)=\frac{Q(s,a)}{N(s,a)}+c\sqrt{\frac{\ln N(s)}{N(s,a)}}$$

<br />

- $N(s,a)$: number of visits to action $a$ from state $s$
- $Q(s,a)$: accumulated value of action $a$
- **Exploitation:** average value $Q/N$
- **Exploration:** bonus for rarely visited actions
- Unvisited action $\rightarrow$ infinite priority
- $c$ controls the exploration budget

<br />

> MCTS grows an asymmetric tree: promising branches are explored deeper.

---
<!-- --------------------------------------------------------------- -->

## MCTS + Neural Networks

<br />

- Vanilla MCTS relies on **random rollouts**: noisy and expensive
- AlphaZero replaces them with a **policy prior** and a **value network**

<br />

$$a^*=\arg\max_a\left(Q(s,a)+c\,P(s,a)\frac{\sqrt{N(s)}}{1+N(s,a)}\right)$$

<br />

- $P(s,a)$: prior from the policy network $p_\theta(a|s)$
- $v_\theta(s)$: value estimate used at a leaf
- Visit counts become a policy target; the game outcome becomes a value target

<br />

> The network guides the search; the search improves the network.

---
<!-- --------------------------------------------------------------- -->

## The "Killing Architecture" - AlphaZero

#### Use both policy and value estimation.

![](./deep-decision-arch2.svg)

1. Iterative process: (Play phase // Analysis phase)
2. Suppose a model of the system (game)

---
<!-- --------------------------------------------------------------- -->

## Deep Reinforcement Learning

#### Both policy and value estimation, but in Reinforcement Learning approach 

![](./deep-learning-arch.svg)

Classical _Actor-Critic architecture_ (see [PPO](https://en.wikipedia.org/wiki/Proximal_policy_optimization) algorithm for example).
