"""
Deep Reinforcement Learning (DQN) player for HackaGames Connect4.

Adapted from the HackaGames tutorial:
https://ktorz-net.github.io/hackagames/learning/connect4-dqn/

The agent approximates Q(s, a) with a neural network, stores transitions in
an experience-replay buffer, and learns at the end of every game.
"""

import random
from collections import deque

import torch
import torch.nn as nn

import hacka as hk
from hackagames.connect4.grid import Grid

# One action per column.
ACTIONS = [chr(ord('A') + i) for i in range(7)]

CONFIG = {
    # Learning dynamics:
    'gamma': 0.99,          # discount factor of future rewards
    'lr': 1e-4,             # Adam learning rate
    'grad_steps': 32,       # gradient descents at the end of each game
    'batch_size': 64,       # transitions sampled per gradient descent
    'learning_starts': 500, # recorded transitions before learning starts
    # Experience replay:
    'buffer_size': 100_000, # maximum number of stored transitions
    # Exploration:
    'epsilon': 1.0,         # initial exploration rate
    # Networks:
    'hidden': 128,          # size of the hidden layers
    'target_update': 25,    # gradient steps between target-network updates
    'double': True,         # Double DQN (False: vanilla DQN)
}


class QNetwork(nn.Module):
    """Map an encoded game state to the Q-Values of the 7 possible actions."""

    def __init__(self, hidden=128):
        super().__init__()
        self._layers = nn.Sequential(
            nn.Linear(2 * 7 * 6, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, 7)
        )

    def forward(self, state):
        return self._layers(state)


def encode(grid, playerId):
    """Encode the grid as two binary channels (from playerId's perspective):
    channel 0: the player's pieces; channel 1: the opponent's pieces."""
    x = torch.zeros(2, grid.columnSize(), grid.heightMax())
    for c in range(grid.columnSize()):
        for h, piece in enumerate(grid.column(c)):  # h=0 is the bottom row.
            if piece == playerId:
                x[0, c, h] = 1.0
            elif piece != 0:
                x[1, c, h] = 1.0
    return x.flatten()


class DqnBot(hk.Player):
    """A Deep Q-Network agent playing Connect4."""

    def __init__(self, config=None, networkFile=None):
        super().__init__()
        self._config = dict(CONFIG)
        if config:
            self._config.update(config)
        c = self._config

        # Use the GPU when available; replay states stay on the CPU.
        self._device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        # Policy and target networks:
        self._policyNet = QNetwork(c['hidden']).to(self._device)
        self._targetNet = QNetwork(c['hidden']).to(self._device)
        self._targetNet.load_state_dict(self._policyNet.state_dict())
        self._optimizer = torch.optim.Adam(self._policyNet.parameters(), lr=c['lr'])

        # Optional pre-trained weights:
        if networkFile:
            state = torch.load(networkFile, map_location=self._device)
            self._policyNet.load_state_dict(state)
            self._targetNet.load_state_dict(self._policyNet.state_dict())

        # Experience replay:
        self._buffer = deque(maxlen=c['buffer_size'])

        # Bot and learning statuses:
        self._grid = Grid()
        self._playerId = 0
        self._lastState = None
        self._lastAction = None
        self._awaitingReward = False
        self._epsilon = c['epsilon']
        self._steps = 0
        self._updates = 0
        self._results = []

    # Game status / evaluation:
    def results(self):
        return self._results

    # Exploration/exploitation trade-off:
    def setEpsilon(self, value):
        self._epsilon = value
        return self

    # Save/load a trained policy:
    def save(self, networkFile):
        torch.save(self._policyNet.state_dict(), networkFile)

    # Player interface:
    def wakeUp(self, playerId, numberOfPlayers, gameConf):
        self._playerId = playerId
        self._grid = Grid()
        self._lastState = None
        self._lastAction = None
        self._awaitingReward = False

    def perceive(self, gameState):
        # Read the new perceived state:
        self._grid.initializeFrom(gameState)
        state = encode(self._grid, self._playerId)
        options = self._grid.possibilities()
        done = (self._grid.winner() != 0) or (not options)

        # Close the previous transition (0.0: no intermediate reward).
        if self._lastState is not None and self._lastAction is not None:
            valid = [ACTIONS.index(a) for a in options]
            self._buffer.append(
                (self._lastState, self._lastAction, state, valid, 0.0, done)
            )

        self._awaitingReward = done
        self._lastState = None if done else state

    def decide(self):
        self._steps += 1
        options = self._grid.possibilities()

        # Exploration / exploitation (epsilon-greedy):
        if random.random() < self._epsilon:
            action = random.choice(options)
        else:
            if self._lastState is None:
                self._lastState = encode(self._grid, self._playerId)
            with torch.no_grad():
                qvalues = self._policyNet(
                    self._lastState.unsqueeze(0).to(self._device)
                ).squeeze(0)
            # Hide full columns: the game master replaces illegal actions
            # with random ones, which would corrupt the learning signal.
            legal = torch.tensor(
                [a in options for a in ACTIONS], device=qvalues.device
            )
            qvalues = qvalues.masked_fill(~legal, -float('inf'))
            action = ACTIONS[int(qvalues.argmax().item())]

        self._lastAction = ACTIONS.index(action)
        return hk.DataTree(action)

    def sleep(self, result):
        # perceive() was called one last time with the final grid, so the
        # last transition is in the buffer with a 0 reward: patch it.
        if self._awaitingReward and self._buffer:
            s, a, s2, valid, r, d = self._buffer[-1]
            self._buffer[-1] = (s, a, s2, valid, float(result), d)

        self._results.append(result)
        self._awaitingReward = False
        self.learn()

    # The learning step:
    def learn(self):
        c = self._config
        # epsilon == 0.0 means evaluation: no learning.
        if self._epsilon <= 0.0 or len(self._buffer) < c['learning_starts']:
            return
        for _ in range(c['grad_steps']):
            self._gradientStep()

    def _gradientStep(self):
        c = self._config
        batch = random.sample(
            self._buffer, min(c['batch_size'], len(self._buffer))
        )
        states, actions, nextStates, valids, rewards, dones = zip(*batch)

        # Mask full columns in the next states (all ones when the game ended,
        # the future value is then multiplied by zero anyway).
        masks = []
        for valid, done in zip(valids, dones):
            mask = torch.zeros(len(ACTIONS), dtype=torch.bool)
            mask[:] = bool(done)
            for j in valid:
                mask[j] = True
            masks.append(mask)

        states = torch.stack(states).to(self._device)
        nextStates = torch.stack(nextStates).to(self._device)
        actions = torch.tensor(actions, dtype=torch.long, device=self._device)
        rewards = torch.tensor(rewards, dtype=torch.float32, device=self._device)
        dones = torch.tensor(dones, dtype=torch.float32, device=self._device)
        masks = torch.stack(masks).to(self._device)

        # The target (0 future value if the game ended):
        with torch.no_grad():
            if c['double']:
                # The policy network CHOOSES the best legal next action...
                qPolicy = self._policyNet(nextStates)
                qPolicy.masked_fill_(~masks, -float('inf'))
                best = qPolicy.argmax(dim=1, keepdim=True)
                # ... and the target network EVALUATES it:
                nextQ = self._targetNet(nextStates).gather(1, best).squeeze(1)
            else:
                nextQ = self._targetNet(nextStates)
                nextQ.masked_fill_(~masks, -float('inf'))
                nextQ = nextQ.max(dim=1).values
            target = rewards + c['gamma'] * nextQ * (1.0 - dones)

        # The policy estimation Q(s, a) to drive toward the target:
        qsa = self._policyNet(states).gather(1, actions.unsqueeze(1)).squeeze(1)
        loss = nn.functional.huber_loss(qsa, target)

        # Gradient descent:
        self._optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self._policyNet.parameters(), 1.0)
        self._optimizer.step()
        self._updates += 1

        # Synchronize the target network:
        if self._updates % c['target_update'] == 0:
            self._targetNet.load_state_dict(self._policyNet.state_dict())
