"""
Train, evaluate and play with a Deep Q-Network (DQN) on HackaGames Connect4.

Adapted from:
https://ktorz-net.github.io/hackagames/learning/connect4-dqn/

Typical usage:
    python3 tuto-mania/c4dqn-launch.py
    python3 tuto-mania/c4dqn-launch.py --explore-games 500 --train-games 2000
    python3 tuto-mania/c4dqn-launch.py --play

The training has two phases, as in the tutorial:
  1. full exploration (epsilon = 1.0);
  2. epsilon-greedy learning (epsilon = 0.1 by default).
A final evaluation phase (epsilon = 0.0, no learning) measures the policy.
"""

import argparse
import json
import os
import random

import matplotlib.pyplot as plt
import torch

from hackagames.connect4 import Connect4Master
from hackagames.connect4.firstBot import Bot as RandomBot
from hackagames.connect4.shell import PlayerShell

from connect4bot import DqnBot

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(BASE_DIR, "connect4-dqn.pt")
RESULTS_FILE = os.path.join(BASE_DIR, "c4dqn-results.json")


def parseArgs():
    parser = argparse.ArgumentParser(
        description="Train a DQN agent on HackaGames Connect4."
    )
    parser.add_argument(
        "--explore-games", type=int, default=500,
        help="games at epsilon=1.0 (default: 500)"
    )
    parser.add_argument(
        "--train-games", type=int, default=2000,
        help="games at epsilon=0.1 (default: 2000)"
    )
    parser.add_argument(
        "--eval-games", type=int, default=50,
        help="games at epsilon=0.0 after training (default: 200)"
    )
    parser.add_argument(
        "--epsilon", type=float, default=0.1,
        help="exploration rate during the training phase (default: 0.1)"
    )
    parser.add_argument(
        "--lr", type=float, default=1e-4,
        help="Adam learning rate (default: 1e-4)"
    )
    parser.add_argument(
        "--grad-steps", type=int, default=32,
        help="gradient descents at the end of each game (default: 32)"
    )
    parser.add_argument(
        "--batch-size", type=int, default=64,
        help="transitions sampled per gradient descent (default: 64)"
    )
    parser.add_argument(
        "--double", action="store_true", default=True,
        help="use Double DQN (default)"
    )
    parser.add_argument(
        "--no-double", dest="double", action="store_false",
        help="use vanilla DQN instead of Double DQN"
    )
    parser.add_argument(
        "--network", default=MODEL_FILE,
        help="path of the PyTorch weights (default: tuto-mania/connect4-dqn.pt)"
    )
    parser.add_argument(
        "--results", default=RESULTS_FILE,
        help="path of the JSON results (default: tuto-mania/c4dqn-results.json)"
    )
    parser.add_argument(
        "--resume", action="store_true",
        help="resume training from --network if the file exists"
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="random seed for reproducibility"
    )
    parser.add_argument(
        "--play", action="store_true",
        help="play interactively against the saved network"
    )
    parser.add_argument(
        "--no-plot", action="store_true",
        help="do not open the matplotlib window"
    )
    return parser.parse_args()


def winRate(results):
    if not results:
        return 0.0
    return sum(1 for r in results if r > 0) / len(results)


def printSummary(name, results):
    if not results:
        print(f"{name:>24}: no game")
        return
    average = sum(results) / len(results)
    print(
        f"{name:>24}: {len(results):6d} games, "
        f"average score {average:+.3f}, win rate {winRate(results):.1%}"
    )


def loadResults(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Warning: could not read {path}, starting a new results file.")
        return {}


def saveResults(path, allResults):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(allResults, f, indent=4)


def plotResults(allResults, window=100):
    if not allResults:
        return
    plt.figure()
    for name, results in allResults.items():
        if not results:
            continue
        w = min(window, len(results))
        xs, ys = [], []
        for i in range(0, len(results), w):
            chunk = results[i:i + w]
            xs.append(i + len(chunk))
            ys.append(winRate(chunk))
        plt.plot(xs, ys, label=name)
    plt.axhline(0.5, color="black", linestyle="--", linewidth=1, alpha=0.6)
    plt.xlabel("games")
    plt.ylabel(f"win rate (window of {window})")
    plt.title("DQN (X) versus random opponent (O)")
    plt.ylim(-0.05, 1.05)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.show()


def train(args):
    if args.seed is not None:
        random.seed(args.seed)
        torch.manual_seed(args.seed)
    # The Q-network is tiny: one CPU thread is faster than the default
    # multi-threaded execution.
    if not torch.cuda.is_available():
        torch.set_num_threads(1)

    gameMaster = Connect4Master()
    networkFile = args.network
    if args.resume and os.path.exists(networkFile):
        print(f"Resuming from {networkFile}")
    else:
        networkFile = None

    bot = DqnBot(
        {
            'lr': args.lr,
            'double': args.double,
            'grad_steps': args.grad_steps,
            'batch_size': args.batch_size,
        },
        networkFile=networkFile
    )
    opponent = RandomBot()

    allResults = loadResults(args.results)

    # Phase 1: full exploration.
    bot.setEpsilon(1.0)
    explore = gameMaster.launchLocal(
        [bot, opponent], args.explore_games
    )[0] if args.explore_games > 0 else []
    allResults["DQN - exploration (epsilon=1.0)"] = explore
    printSummary("exploration (epsilon=1.0)", explore)

    # Phase 2: epsilon-greedy learning.
    bot.setEpsilon(args.epsilon)
    training = gameMaster.launchLocal(
        [bot, opponent], args.train_games
    )[0] if args.train_games > 0 else []
    key = f"DQN - training (epsilon={args.epsilon:g})"
    allResults[key] = training
    printSummary(f"training (epsilon={args.epsilon:g})", training)

    # Save the learned weights.
    bot.save(args.network)
    print(f"Network saved in {args.network}")

    # Phase 3: evaluation without exploration or learning.
    bot.setEpsilon(0.0)
    evaluation = gameMaster.launchLocal(
        [bot, opponent], args.eval_games
    )[0] if args.eval_games > 0 else []
    allResults["DQN - evaluation (epsilon=0.0)"] = evaluation
    printSummary("evaluation (epsilon=0.0)", evaluation)

    saveResults(args.results, allResults)
    print(f"Results saved in {args.results}")

    if not args.no_plot:
        plotResults(allResults)


def play(args):
    if not os.path.exists(args.network):
        raise SystemExit(
            f"No trained network found in {args.network}. "
            "Run the training first."
        )
    gameMaster = Connect4Master()
    bot = DqnBot({'lr': 0.0, 'epsilon': 0.0}, networkFile=args.network)
    gameMaster.launchLocal([PlayerShell(), bot], 1)


if __name__ == "__main__":
    arguments = parseArgs()
    if arguments.play:
        play(arguments)
    else:
        train(arguments)
