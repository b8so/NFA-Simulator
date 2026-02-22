
from collections import defaultdict
from typing import Dict, Set, Tuple, List, Optional
import os
import matplotlib.pyplot as plt
import networkx as nx

Symbol = str
State = int

class NFA:
    """
    NFA with lambda ('#') transitions.
    - States are numbered 1..N
    - Alphabet is a set of symbols (strings of length 1+); '#' is lambda
    - Transitions: (from_state, symbol) -> set(to_states)
    - Multiple start states are allowed
    """
    def __init__(
        self,
        num_states: int,
        alphabet: Set[Symbol],
        start_states: Set[State],
        final_states: Set[State],
        transitions: Dict[Tuple[State, Symbol], Set[State]],
        lambda_symbol: Symbol = "#",
    ):
        self.num_states = num_states
        self.alphabet = set(alphabet)
        self.lambda_symbol = lambda_symbol
        if self.lambda_symbol in self.alphabet:
            self.alphabet.remove(self.lambda_symbol)

        self.start_states = set(start_states)
        self.final_states = set(final_states)
        self.transitions = defaultdict(set)
        for (s, a), dests in transitions.items():
            for d in dests:
                self.transitions[(s, a)].add(d)

        # Basic range validations (best-effort)
        def _in_range(x: int) -> bool:
            return 1 <= x <= self.num_states

        if not all(_in_range(s) for s in self.start_states | self.final_states):
            raise ValueError("Start/final states outside 1..N")
        for (u, _), dests in self.transitions.items():
            if not _in_range(u) or not all(_in_range(v) for v in dests):
                raise ValueError("Transition references state outside 1..N")

    # ---------- Core ops ----------
    def _lambda_closure(self, states: Set[State]) -> Set[State]:
        stack = list(states)
        closure = set(states)
        while stack:
            s = stack.pop()
            for d in self.transitions.get((s, self.lambda_symbol), set()):
                if d not in closure:
                    closure.add(d)
                    stack.append(d)
        return closure

    def _move(self, states: Set[State], symbol: Symbol) -> Set[State]:
        nxt = set()
        for s in states:
            nxt |= self.transitions.get((s, symbol), set())
        return nxt

    # ---------- Visualization ----------
    def _edges_grouped(self):
        agg = defaultdict(set)
        for (u, sym), dests in self.transitions.items():
            for v in dests:
                agg[(u, v)].add(sym)
        return agg

    def _visualize(self, current_states: Set[State], title: str, path: str):
        """Draw the NFA with overlays for start/final/current states (no custom colors)."""
        G = nx.DiGraph()
        G.add_nodes_from(range(1, self.num_states + 1))

        edge_syms = self._edges_grouped()
        for (u, v), syms in edge_syms.items():
            G.add_edge(u, v, label=",".join(sorted(syms)))

        pos = nx.spring_layout(G, seed=42)

        plt.figure(figsize=(8, 6))
        # Base layer
        nx.draw_networkx_nodes(G, pos, nodelist=list(G.nodes()), node_shape='o', node_size=600)
        # Start states
        if self.start_states:
            nx.draw_networkx_nodes(G, pos, nodelist=list(self.start_states), node_shape='^', node_size=900)
        # Final states
        if self.final_states:
            nx.draw_networkx_nodes(G, pos, nodelist=list(self.final_states), node_shape='s', node_size=900, linewidths=2)
        # Current states
        if current_states:
            nx.draw_networkx_nodes(G, pos, nodelist=list(current_states), node_shape='h', node_size=1100, linewidths=2)

        nx.draw_networkx_edges(G, pos, arrows=True, arrowstyle='-|>', arrowsize=12)
        nx.draw_networkx_labels(G, pos)
        edge_labels = {(u, v): d.get("label", "") for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=9)

        plt.title(title)
        plt.axis("off")
        plt.tight_layout()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        plt.savefig(path, dpi=160)
        plt.close()

    # ---------- Simulation ----------
    def simulate(
        self,
        s: str,
        verbose: bool = True,
        plot_dir: Optional[str] = None,
        prefix: str = "step",
        include_step0: bool = True,
        ticks: bool = True,
    ) -> Tuple[bool, List[Tuple[str, Set[State]]]]:
        """
        Simulate the NFA on input string s.

        Console/tick output (if ticks=True):
          - Tick 0: λ-closure of start → { ... }
          - Tick i: after 's[i-1]' → { ... }

        If plot_dir is provided, save images at each step:
          - {plot_dir}/{prefix}_00.png  (λ-closure of start), optional via include_step0
          - {plot_dir}/{prefix}_01.png  after processing s[0]
          - and so on…
        """
        if any(ch not in self.alphabet for ch in s):
            unknown = [ch for ch in s if ch not in self.alphabet]
            raise ValueError(f"Symbols {unknown} not in alphabet {sorted(self.alphabet)}; '#' is reserved for lambda")

        current = self._lambda_closure(self.start_states)
        trace: List[Tuple[str, Set[State]]] = []

        # Step 0 image (before consuming input) + tick
        step = 0
        if ticks:
            print(f"Tick {step}: λ-closure of start → {sorted(current)}")
        if plot_dir is not None and include_step0:
            path = os.path.join(plot_dir, f"{prefix}_{step:02d}.png")
            self._visualize(current, f"NFA (λ-closure of start) — {prefix}_{step:02d}", path)
            step += 1

        for ch in s:
            moved = self._move(current, ch)
            current = self._lambda_closure(moved)
            trace.append((ch, set(sorted(current))))
            if ticks:
                print(f"Tick {step}: after '{ch}' → {sorted(current)}")
            if plot_dir is not None:
                path = os.path.join(plot_dir, f"{prefix}_{step:02d}.png")
                self._visualize(current, f"NFA after '{ch}' — {prefix}_{step:02d}", path)
            step += 1

        accepted = any(st in self.final_states for st in current)
        if verbose:
            print("Input Accepted" if accepted else "Input Rejected")
        return accepted, trace


def parse_int_list(line: str):
    line = line.strip()
    if not line:
        return []
    return [int(x) for x in line.replace(",", " ").split()]

def main():
    print("=== NFA Simulator (λ = '#') — with Plots & Ticks ===")
    alpha_raw = input("Alphabet (space/comma-separated; include '#' for lambda): ").strip()
    alphabet = set(x for x in alpha_raw.replace(",", " ").split() if x)

    num_states = int(input("Number of states (N): ").strip())
    start_states = set(parse_int_list(input("Start state(s): ")))
    final_states = set(parse_int_list(input("Final state(s): ")))

    T = int(input("Number of transitions: ").strip())
    transitions: Dict[Tuple[int, str], Set[int]] = defaultdict(set)
    print("Enter transitions as: from_state symbol to_state")
    for _ in range(T):
        f, sym, t = input().strip().split()
        transitions[(int(f), sym)].add(int(t))

    s = input("Input string to test (do not include '#'): ").strip()

    # Optional plotting
    use_plots = input("Save step plots? [y/N]: ").strip().lower().startswith("y")
    plot_dir = None
    if use_plots:
        default_dir = "nfa_steps"
        plot_dir = input(f"Directory to save plots [{default_dir}]: ").strip() or default_dir
        os.makedirs(plot_dir, exist_ok=True)

    nfa = NFA(
        num_states=num_states,
        alphabet=alphabet,
        start_states=start_states,
        final_states=final_states,
        transitions=transitions,
        lambda_symbol="#",
    )
    # ticks=True by default; verbose=True prints final verdict
    nfa.simulate(s, verbose=True, plot_dir=plot_dir, prefix="step", include_step0=True, ticks=True)

if __name__ == "__main__":
    main()
