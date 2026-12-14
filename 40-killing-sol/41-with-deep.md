---

marp: true
theme: imt
paginate: true
backgroundImage: url('../style/bg-imt.svg')
---

# Deep Reinforcement Learning

### From Q-Learning to Deep Q-Networks

<br />
<br />
<br />
<br />

**Guillaume.Lozenguez**
[@imt-nord-europe.fr](mailto:guillaume.lozenguez@imt-nord-europe.fr)

![bg](../style/bg-tittle-lite.svg)

<br />

---
<!-- --------------------------------------------------------------- -->

## Where Are We Going?

<br />

### From a table of values to a neural network that estimates them.

<br />

- Why tabular Q-Learning does not scale
- Function approximation and Q-networks
- The DQN ingredients: replay, target network, masking
- A complete case study: **Connect4**
- Training, evaluation, and the HackaGames tutorial

<br />

> Target: understand every block of a DQN code.

---
<!-- --------------------------------------------------------------- -->

## Q-Learning: The Tabular Baseline

<br />

**Q-values:** a dictionary over state-action pairs.

$$Q(s,a) \leftarrow (1-\alpha)Q(s,a) + \alpha\left(r + \gamma \max_{a'} Q(s',a')\right)$$

<br />

- **Model-free:** no transition function required
- **Policy:** $\pi(s) = \arg\max_a Q(s,a)$
- **Exploration:** $\epsilon$-greedy

<br />

> Efficient when the number of states remains small.

---
<!-- --------------------------------------------------------------- -->

## Why Tabular Q-Learning Breaks

<div class="line">
<div class="one2" style="width:430px">

![width:420](./connect4-board.svg)

</div>
<div class="one2" style="width:650px; font-size:20pt">

### Connect4: a combinatorial explosion

- Around **$3^{7\times6}$** states
- **7** actions per turn
- Table: one entry per state-action pair

$$|S| \times |A| \quad \text{values to store}$$

- Some states are rarely visited

</div>
</div>

---
<!-- --------------------------------------------------------------- -->

## Function Approximation

<br />

### Replace the _Q_ table by a parametric function.

$$Q_\theta(s,a) \approx Q^*(s,a)$$

<br />

- $\theta$: the parameters of a model (here, a neural network)
- Learning $\theta$ by gradient descent on a Bellman error
- One network can output **all action values** for a state

<br />
<br />

> Deep RL = reinforcement learning + deep neural networks.

---
<!-- --------------------------------------------------------------- -->

## Deep Learning: A One-Neuron Brain


### The Perceptron:

<div class="line">
<div class="one2">


$$\mathit{if:}  \quad \left( p_1 \cdot x + p_2 \cdot y > b \right)$$

Parameters:

- weights: $p_1, p_2$ 
- a threshold: $b$

</div>
<div class="one2">

![width:400](./perceptron-example.svg)

</div>
</div>

> The great data-science problem: classification

---
<!-- --------------------------------------------------------------- -->

## Deep Learning: A One-Neuron Brain


### The Perceptron:

<div class="line">
<div class="one2">

![width:400](./perceptron.svg)

</div>
<div class="one2">

![width:400](./perceptron-example.svg)

</div>
</div>

> 1 neuron: at least 2 weights and one hyperparameter: the activation function

---
<!-- --------------------------------------------------------------- -->

## Deep Learning: Deep Neural Networks

<br />
<br />

![width:500](../figs/neural-net.svg)

<div class="line">
<div class="one2">

- **Backpropagation:**

LeNet (1989-1998) _Yann LeCun et al._

Book: _Quand la machine apprend_
(When the Machine Learns)

</div>
<div class="one2">

![width:180](./ocr-32x32-4.svg)

</div>
</div>

---
<!-- --------------------------------------------------------------- -->

## Deep Learning: Representation Matters

#### A democratization of CNN usage

![](./cnn-example.png)

**C** for **Convolutional**: a structure inspired by biological vision processes in mammalian brains [K. Fukushima 1980] [cf. wikipedia](https://en.wikipedia.org/wiki/Convolutional_neural_network).

<br />

**Classification:** for anyone, with data.

<br />

> Connect4 uses a simple MLP, but the principle is the same: learn useful representations.

---
<!-- --------------------------------------------------------------- -->

## Deep Q-Network: The Idea

<br />

![](./dqn-arch.svg)

<br />

- The network receives an **encoded state**
- It outputs **one Q-value per action**
- The policy selects the best **legal** action
- Training drives $Q_\theta(s,a)$ toward the Bellman target

---
<!-- --------------------------------------------------------------- -->

## DQN Architecture for Connect4

<br />

<div class="line">
<div class="one2">

### Input

- Two $7 \times 6$ binary channels
- $2 \times 7 \times 6 = 84$ values
- Perspective of the player to move

### Network

- MLP: $84 \rightarrow 128 \rightarrow 128 \rightarrow 7$
- ReLU (Rectified Linear Unit) activations - keep positive values
- One output per column: **A** to **G**

</div>
<div class="one2">

```python
import torch.nn as nn

class QNetwork(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(2*7*6, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, 7)
        )
```

</div>
</div>

---
<!-- --------------------------------------------------------------- -->

## Connect4 as a Markov Decision Process

<br />

**State:** the grid, from the current player's perspective

**Actions:** choose a column among **A, B, C, D, E, F, G**

**Transition:** the opponent is part of the environment

**Reward:** terminal only

- $+1$ win, $0$ draw, $-1$ loss

<br />

- One game = one episode
- The game master alternates the first player between games
- The next state includes the opponent's reply

---
<!-- --------------------------------------------------------------- -->

## State Encoding

<br />

![width:780](./connect4-encoding.svg)

- Channel 0: **our** pieces
- Channel 1: **opponent** pieces
- Empty cells are $0$; occupied cells are $1$
- Always encoded from the player's point of view

---
<!-- --------------------------------------------------------------- -->

## Action Masking

<br />

### A full column is not a legal action.

- The game master silently replaces illegal actions with random ones
- The network must never choose a full column
- Mask illegal Q-values with $-\infty$ before the $\arg\max$
- Apply the same mask when computing the target

<br />

```python
qvalues[illegal_columns] = -float('inf')
action = ACTIONS[qvalues.argmax()]
```

<br />

> Masking is not optional: it is part of the decision rule.

---
<!-- --------------------------------------------------------------- -->

## Experience Replay

<br />

### Store transitions, then learn from random mini-batches.

```python
buffer.append((state, action, next_state, valid, reward, done))
batch = random.sample(buffer, batch_size)
```

<br />

- Break the temporal correlation between consecutive moves
- Reuse rare experiences: wins, losses, unusual positions
- Stabilize gradient updates
- Tutorial setting: buffer of **100,000** transitions

<br />

> Tutorial tuple: `(state, action, next_state, valid, reward, done)`.

---
<!-- --------------------------------------------------------------- -->

## Target Network

<br />

### Bootstrapping with the same network can diverge.

- Keep two networks:
  - **policy network** $Q_\theta$: updated at every learning step
  - **target network** $Q_{\theta^-}$: a lagged copy
- Compute the target with $Q_{\theta^-}$
- Copy $\theta \rightarrow \theta^-$ every $N$ update steps

<br />
<br />
<br />

> The target network is the reference for the policy network updates.

---
<!-- --------------------------------------------------------------- -->

## The DQN Loss

<br />

### Bellman target, with terminal states handled explicitly.

$$target(s, a) = r + \gamma(1-done)\max_{a'} Q_{\theta^-}(s',a')$$

<br />

### Loss function: Huber error
(less sensitive to extreme targets than squared error)
<br />

$$L(\theta) = \operatorname{Huber}\left(Q_\theta(s,a), y\right)$$


---
<!-- --------------------------------------------------------------- -->

## Training Loop

<br />

![width:800](./dqn-training-loop.svg)

- `wakeUp`: create the networks and the replay buffer
- `perceive`: encode the state and store the transition
- `decide`: $\epsilon$-greedy over legal actions
- `sleep`: set the final reward, learn, and sync the target

---
<!-- --------------------------------------------------------------- -->

## Exploration Schedule

<br />

### Explore first, exploit later.

- $\epsilon$-greedy:
  - probability $\epsilon$: random **legal** action
  - probability $1-\epsilon$: $\arg\max Q_\theta(s,a)$
- Start with $\epsilon = 1.0$ for broad exploration
- Reduce to $\epsilon = 0.1$ for learning
- Use $\epsilon = 0$ for evaluation

<br />

```python
if random.random() < epsilon:
    action = random.choice(legal_actions)
else:
    action = best_action(qvalues, legal_actions)
```

---
<!-- --------------------------------------------------------------- -->

## Evaluation (on games)

<br />

### Do not judge a DQN on one game (Episode).

- Evaluate over windows of **several games** <br />(for a stabilized average)
- $win\ rate = wins/games$ (specific to game environement)
- Beat the opponent (cool but not enought)

<br />
<br />

---
<!-- --------------------------------------------------------------- -->

## Your Turn

<br />

### Tutorial: DQN on Connect4

[Open the HackaGames tutorial](https://ktorz-net.github.io/hackagames/learning/connect4-dqn/)

<br />

<div class="line">
<div class="one2">

### To do

- Implement `QNetwork` and `DqnBot`
- Train against a random opponent
- Plot the win rate over 100 games
- Compare DQN and Double DQN

</div>
<div class="one2">

### Going further

- Self-play
- Dueling DQN
- Prioritized replay

</div>
</div>
