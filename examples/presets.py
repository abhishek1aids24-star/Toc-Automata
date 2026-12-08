"""Built-in automata examples used to demonstrate each automaton type."""

PRESETS = {
    "DFA – Binary strings ending with 01": {
        "kind": "DFA",
        "states": "q0,q1,q2",
        "alphabet": "0,1",
        "start": "q0",
        "accepting": "q2",
        "transitions": (
            "q0,0,q1\n"
            "q0,1,q0\n"
            "q1,0,q1\n"
            "q1,1,q2\n"
            "q2,0,q1\n"
            "q2,1,q0"
        ),
        "description": "All binary strings whose final two symbols are 01.",
    },
    "NFA – Binary strings containing 01": {
        "kind": "NFA",
        "states": "q0,q1,q2",
        "alphabet": "0,1",
        "start": "q0",
        "accepting": "q2",
        "transitions": (
            "q0,0,q0\n"
            "q0,1,q0\n"
            "q0,0,q1\n"
            "q1,1,q2\n"
            "q2,0,q2\n"
            "q2,1,q2"
        ),
        "description": "All binary strings that contain 01 as a substring.",
    },
    "ε-NFA – Language a*b": {
        "kind": "ENFA",
        "states": "q0,q1,q2",
        "alphabet": "a,b",
        "start": "q0",
        "accepting": "q2",
        "transitions": (
            "q0,ε,q1\n"
            "q1,a,q1\n"
            "q1,b,q2"
        ),
        "description": "An epsilon-NFA accepting zero or more a symbols followed by b.",
    },
    "Custom – Start with a sample DFA": {
        "kind": "DFA",
        "states": "q0,q1",
        "alphabet": "0,1",
        "start": "q0",
        "accepting": "q1",
        "transitions": (
            "q0,0,q0\n"
            "q0,1,q1\n"
            "q1,0,q0\n"
            "q1,1,q1"
        ),
        "description": "Edit the fields to build your own automaton.",
    },
}
