# Automata Simulator (Mac M2 / Apple Silicon)

A local interactive web application for designing and simulating:

- DFA — Deterministic Finite Automaton
- NFA — Non-deterministic Finite Automaton
- ε-NFA — Epsilon-NFA

Built with Python, Streamlit and Graphviz.

## Features

1. Create and edit states, alphabet, start state and accepting states.
2. Define transitions using `source,symbol,destination`.
3. Validate DFA completeness and determinism.
4. Support multiple possible destinations in an NFA.
5. Support epsilon transitions and epsilon-closure calculation in an ε-NFA.
6. Enter custom strings and check whether they are accepted or rejected.
7. View the automaton state diagram.
8. Highlight active states and transitions used at each step.
9. Move through the simulation using Start, Previous, Next and the step slider.
10. View the transition table and full simulation history.
11. Load example DFA, NFA and ε-NFA machines.
12. Test the empty input string.

## Requirements

- macOS on Apple Silicon (including MacBook Air M2) or Intel Mac
- Python 3.11 or newer
- Homebrew
- Graphviz

## Installation and run

### 1. Install Graphviz

Open Terminal and run:

```bash
brew install graphviz
```

### 2. Open this project folder

Extract the ZIP file. In VS Code, open the extracted `Automata_Simulator_M2_Complete` folder.

### 3. Create and activate a virtual environment

In the VS Code terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Python packages

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Start the application

```bash
streamlit run app.py
```

The terminal will display a local address, usually:

```text
http://localhost:8501
```

Open that address in your browser.

### One-click launcher

You can also run:

```bash
chmod +x run_mac.command
./run_mac.command
```

The launcher checks for Graphviz, creates the virtual environment if needed, installs required packages and starts Streamlit.

## How to define an automaton

Use the sidebar:

- **States:** comma-separated state names, such as `q0,q1,q2`
- **Alphabet:** comma-separated single-character input symbols, such as `0,1`
- **Start state:** one state name, such as `q0`
- **Accepting states:** comma-separated state names, such as `q2`
- **Transitions:** one transition per line using `source,symbol,destination`

Example:

```text
q0,0,q1
q0,1,q0
q1,1,q2
```

For epsilon transitions in an ε-NFA, use any of these labels:

```text
ε
eps
epsilon
λ
lambda
```

Example:

```text
q0,ε,q1
```

Epsilon is not part of the input alphabet and does not consume an input character.

## Built-in examples

### DFA — Binary strings ending with 01

Accepted examples: `01`, `101`, `1101`

Rejected examples: `10`, `111`

### NFA — Binary strings containing 01

Accepted examples: `01`, `101`, `0001`

Rejected examples: `000`, `111`

### ε-NFA — Language a*b

This machine accepts zero or more `a` characters followed by one `b`.

Accepted examples: `b`, `ab`, `aaab`

Rejected examples: empty input, `a`, `ba`

## Run automated tests

Activate the virtual environment, then run:

```bash
python -m pytest -v
```

The tests cover DFA, NFA and ε-NFA behavior, epsilon closure, valid and invalid input, malformed transitions and automaton validation.

## Project folder structure

```text
Automata_Simulator_M2_Complete/
├── app.py
├── automata/
│   ├── __init__.py
│   └── engine.py
├── examples/
│   └── presets.py
├── visualization/
│   ├── __init__.py
│   └── diagram.py
├── tests/
│   ├── __init__.py
│   └── test_automata.py
├── requirements.txt
├── run_mac.command
└── README.md
```

## Important implementation notes

- The simulator processes input strings character by character. Each alphabet symbol must be one character.
- A DFA must have exactly one transition for every state/alphabet-symbol pair.
- An NFA may have zero, one or multiple destinations for a state and input symbol.
- An ε-NFA computes epsilon closure at the start and after consuming each input symbol.
- A string is accepted if at least one active state is accepting after all input characters have been consumed.
- The diagram highlights active states in green, input transitions in orange, and epsilon transitions in purple.

## Submission checklist

- Run the app on your own Mac.
- Run all automated tests.
- Try accepted and rejected strings for each automaton type.
- Capture screenshots showing the diagram and final result.
- Record a short demonstration explaining how the simulator works.
- Upload the ZIP, screenshots and demonstration link to Google Drive as required by your instructor.
