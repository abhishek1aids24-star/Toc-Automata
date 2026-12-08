"""Parsing, validation and simulation for DFA, NFA and epsilon-NFA."""

from collections import defaultdict

EPSILON = "ε"
EPSILON_ALIASES = {"ε", "eps", "epsilon", "λ", "lambda"}


def parse_csv(value):
    """Split a comma-separated field, preserving duplicates for validation."""
    if not value or not value.strip():
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_transitions(text, kind):
    """
    Read transitions in the format source,symbol,destination.

    Each transition is written on its own line. For epsilon-NFA, use ε, eps,
    epsilon, λ or lambda to denote an epsilon transition.
    """
    transitions = defaultdict(set)
    errors = []

    for line_number, raw_line in enumerate((text or "").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 3 or not all(parts):
            errors.append(
                f"Line {line_number}: expected source,symbol,destination "
                f"(example: q0,0,q1)."
            )
            continue

        source, symbol, destination = parts
        if symbol.lower() in EPSILON_ALIASES:
            symbol = EPSILON
            if kind != "ENFA":
                errors.append(
                    f"Line {line_number}: epsilon transitions are allowed only "
                    "for an ε-NFA."
                )

        transitions[(source, symbol)].add(destination)

    return dict(transitions), errors


def validate_automaton(kind, states, alphabet, start_state, accepting_states, transitions):
    """Return a list of configuration errors. An empty list means valid."""
    errors = []

    if kind not in {"DFA", "NFA", "ENFA"}:
        errors.append("Automaton type must be DFA, NFA or ENFA.")

    if not states:
        errors.append("Add at least one state.")
    if len(states) != len(set(states)):
        errors.append("State names must be unique.")
    if any(not state.strip() for state in states):
        errors.append("State names cannot be empty.")

    if not alphabet:
        errors.append("Add at least one input symbol.")
    if len(alphabet) != len(set(alphabet)):
        errors.append("Alphabet symbols must be unique.")
    for symbol in alphabet:
        if len(symbol) != 1:
            errors.append(
                f"Alphabet symbol '{symbol}' has more than one character. "
                "Use single-character symbols."
            )
        if symbol in EPSILON_ALIASES or symbol == EPSILON:
            errors.append("Epsilon is a transition label, not an input alphabet symbol.")

    state_set = set(states)
    alphabet_set = set(alphabet)

    if start_state not in state_set:
        errors.append(f"Start state '{start_state}' is not in the states list.")

    unknown_accepting = set(accepting_states) - state_set
    if unknown_accepting:
        errors.append(
            "Unknown accepting state(s): " + ", ".join(sorted(unknown_accepting))
        )

    for (source, symbol), destinations in transitions.items():
        if source not in state_set:
            errors.append(f"Transition source '{source}' is not a declared state.")

        if symbol == EPSILON:
            if kind != "ENFA":
                errors.append("Epsilon transitions are valid only in an ε-NFA.")
        elif symbol not in alphabet_set:
            errors.append(
                f"Transition symbol '{symbol}' is not present in the alphabet."
            )

        for destination in destinations:
            if destination not in state_set:
                errors.append(
                    f"Transition destination '{destination}' is not a declared state."
                )

    if kind == "DFA":
        for state in states:
            for symbol in alphabet:
                destinations = transitions.get((state, symbol), set())
                if len(destinations) == 0:
                    errors.append(
                        f"DFA transition missing: state {state} on symbol '{symbol}'."
                    )
                elif len(destinations) > 1:
                    errors.append(
                        f"DFA is deterministic: state {state} on '{symbol}' "
                        "has more than one destination."
                    )

    return errors


def epsilon_closure(states, transitions):
    """
    Return all states reachable by zero or more epsilon moves, and the epsilon
    edges used to discover new states.
    """
    closure = set(states)
    stack = list(states)
    used_edges = []

    while stack:
        source = stack.pop()
        for destination in sorted(transitions.get((source, EPSILON), set())):
            if destination not in closure:
                closure.add(destination)
                used_edges.append((source, EPSILON, destination))
                stack.append(destination)

    return closure, used_edges


def simulate(kind, states, alphabet, start_state, accepting_states, transitions, input_string):
    """
    Simulate an input string.

    The returned history contains the initial configuration and one
    configuration after each consumed input character.
    """
    if not isinstance(input_string, str):
        return None, "Input must be text."

    invalid_symbols = sorted(set(input_string) - set(alphabet))
    if invalid_symbols:
        return None, (
            "Input contains symbol(s) outside the alphabet: "
            + ", ".join(invalid_symbols)
        )

    active_states = {start_state}
    initial_epsilon_edges = []
    if kind == "ENFA":
        active_states, initial_epsilon_edges = epsilon_closure(
            active_states, transitions
        )

    history = [{
        "step": 0,
        "consumed": "",
        "remaining": input_string,
        "symbol": None,
        "active_states": set(active_states),
        "symbol_edges": [],
        "epsilon_edges": initial_epsilon_edges,
        "description": "Initial configuration",
    }]

    for index, symbol in enumerate(input_string):
        next_states = set()
        symbol_edges = []

        for source in sorted(active_states):
            for destination in sorted(transitions.get((source, symbol), set())):
                next_states.add(destination)
                symbol_edges.append((source, symbol, destination))

        epsilon_edges = []
        if kind == "ENFA":
            next_states, epsilon_edges = epsilon_closure(next_states, transitions)

        active_states = next_states
        history.append({
            "step": index + 1,
            "consumed": input_string[:index + 1],
            "remaining": input_string[index + 1:],
            "symbol": symbol,
            "active_states": set(active_states),
            "symbol_edges": symbol_edges,
            "epsilon_edges": epsilon_edges,
            "description": f"Consumed input symbol '{symbol}'",
        })

    accepted = bool(active_states.intersection(accepting_states))
    return {
        "history": history,
        "accepted": accepted,
        "final_states": set(active_states),
        "accepting_states_reached": set(active_states).intersection(accepting_states),
    }, None
