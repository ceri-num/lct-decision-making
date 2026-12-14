---
marp: true
theme: imt
paginate: true
backgroundImage: url('../style/bg-imt.svg')
---

# AI and Games

### Markov Decision Process

Guillaume Lozenguez

[@imt-nord-europe.fr](mailto:guillaume.lozenguez@imt-nord-europe.fr)

![bg](../style/bg-tittle-lite.svg)


---
## Discussion ChatGPT (GPT-4)

_me:_ Are you able to play Go?

_ChatGPT:_ Yes, I can explain the rules of Go, discuss strategies, and answer questions about the game. However, I cannot play Go in real time like a human player or a dedicated program. If you have questions about the game or want to learn more, feel free to ask!

--- 


## Discussion ChatGPT (GPT-4)

<br />
<br />
<br />

_me:_ no, I am exploring your knowledge of your own limits

_ChatGPT:_ I understand better now! Indeed, I have certain limits. [...] I cannot play interactively or run game simulations [...].

_me:_ So, are you able to play Go?

_ChatGPT:_ No, [...]

<br />
<br />

Today IAs add: **Reasoning (Chain of Thought)** and **modular AI Tools**

Example in chess game - Julien Song _VS_ Claud  : [On YouTube (French)](https://www.youtube.com/watch?v=hxExkqkL0C0)

---

## Model-based learning

### Main Idea:

- Random trajectories (a lot)
- Until each transition is visited several times.
- Compute an optimal policy.

### Potentially:

- Require drived exploration to go in every 'niche' 
- But generally: only incomplete exploration can be performed

---

## But first the Model

### Markov Decision Process

A framework for modeling stochastic evolution of the system to control.

### Bellman equation

Recursive evaluation of states to compute expected gains.

### Solving algorithms

- Value iteration
- Policy iteration

---

## Markov Decision Process (MDP) 

<br />

<div class="line">
<div class="one2">

**MDP:** $\langle S, A, T, R \rangle$:

- *S:* set of system's states
- *A:* set of possible actions
- *T:* S × A × S → [0, 1] : transitions
- *R:* S × A → R : average cost/rewards

**Optimal policy:**

*$\pi$:* S → A : a policy function
returning the action to perform.

*$\pi^*$:* the optimal policy.

</div>
<div class="one2">

![](../figs/MDP.svg)


</div>
</div>

---

## Bellman Equation

### State evaluation for a given policy $\pi$ :

$$V^\pi(s)= R(s, a) + \gamma \sum_{s'\in S} T(s,a,s') \times V^\pi(s')$$
$$\text{with :} \ a=\pi(s) \text{ and } \gamma \in [0, 1] \text{ the discount factor (typically 0.99)}$$

### As a sum of gains:

- The immediate reward: $R(s, a)$.
- The future gains $V^{\pi}(s')$, for all possible next states $s' \in S$,
- proportionally to the probability to reach them $T(s, a, s')$

---

## Solving MDP: Value Iteration

<br />

*Input:* an **MDP:** $\langle S, A, T, R \rangle$ ; precision error: *$\epsilon$* ; discount factor: *$\gamma$* ; initial **V(s)**

1. Repeat until: **maximal delta < $\epsilon$** <br /> For each state **$s \in S$**

   - Search the action **$a^*$** maximizing the Bellman Equation on **$s$**
   - Update _$\pi(s)$_ and _$V(s)$_ by considering action **$a^*$** 
   - Compute the delta value between the previous and the new _$V(s)$_

*Output:* an optimal $\pi^*$ and associated V-values

**Bellman Equation:** 
$$a^*= \arg\max_{a \in A}\left( R(s, a) + \gamma \sum_{s'\in S} T(s,a,s') \times V(s') \right)$$

---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-dilema.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Probleme definition

---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi1.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: first iteration

---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi2.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: second iteration


---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi4.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: $4^{th}$ iteration


---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi6.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: $6^{th}$ iteration


---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi7.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: $7^{th}$ iteration


---

## Example: Dangerous move.

![bg 40%](../figs/risky-move-vi8.svg)

<br /><br />
<br /><br />
<br /><br />
<br /><br />
<br />

### Value-Iteration: $8^{th}$ iteration

---

## Solving MDP: Policy Iteration

<br />

*Input:* an **MDP:** $\langle S, A, T, R \rangle$ ; precision error: *$\epsilon$* ; discount factor: *$\gamma$* ; initial **V(s)**

1. Compute **$\pi(s)$** according to **$V(s)$**, for each state **$s \in S$**
1. Repeat until $\pi(s)$ is stable:
   - Update **$V(s)$** with **$\pi(s)$** at **$\epsilon$** error, for each state **$s \in S$** 
   - Update **$\pi(s)$** according to **$V(s)$**, for each state **$s \in S$**

*Output:* an optimal $\pi^*$ and associated V-values

---

## Ok now learn the model...

<br />
<br />
<br />

- Define the state-space (small but covering).
- Define the action-space.
- Explore the system:
   - Compute the average rewards $R(s,a)$.
   - Compute all transition probability $T(s,a,s')$

---

## Learn the transition

<br >
<br >

### The transition function is the core object to learn.

It is a 3-dimension structure of floating point values (probabilities).

$$|S|^2\times|A| \text{ values.}$$

A simple game as **421** with **168** states and **8** actions <br />would requires **225 792** values.

Luky for us, in application, most of the transitions are null (ie. imposible).
