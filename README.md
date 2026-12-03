# NFA Simulator

A Python simulator for nondeterministic finite automata (NFA) with lambda (epsilon) transitions, built as a university project (CSC 339, King Saud University).

## Features
- States are numbered 1..N, multiple start states and final states are allowed.
- Lambda transitions use `#` as the symbol, and lambda-closure is computed at every step.
- Step-by-step simulation: the console prints each tick (the set of active states after every input symbol).
- Prints "Input Accepted" or "Input Rejected".
- Optional state-diagram images for each step (start, final and current states are highlighted), drawn with networkx and matplotlib.
- Input validation: symbols outside the alphabet and transitions that point outside 1..N are rejected.

## Usage

Open PyCharm and load the project folder that contains the simulator file (e.g., CSC339-Project.py)

Make sure Python is installed and the project interpreter is configured

If visualization is needed, open the PyCharm terminal and install the required libraries:

pip install networkx matplotlib


In the Project panel, right-click the file CSC339-Project.py and select:

Run '339'


The simulator will start in the Run window and ask for the following inputs:

Alphabet (include # for lambda)

Number of states

Start state(s)

Final state(s)

Number of transitions

Transitions (entered one by one)

Input string to test

Whether to save plot images

After entering the inputs, PyCharm will show:

Step-by-step simulation (tick output)

“Input Accepted” or “Input Rejected”

And if enabled, plot images will be saved in the generated folder
