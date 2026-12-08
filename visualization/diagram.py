"""Build Graphviz DOT text for automata diagrams."""

from collections import defaultdict


def _escape_dot(text):
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


def make_dot(states, start_state, accepting_states, transitions,
             active_states=None, highlighted_edges=None):
    """Create a Graphviz DOT diagram with active states and used edges highlighted."""
    active_states = set(active_states or [])
    highlighted_edges = set(highlighted_edges or [])

    lines = [
        "digraph Automaton {",
        "  rankdir=LR;",
        '  graph [bgcolor="transparent", pad="0.25", nodesep="0.65", ranksep="0.85"];',
        '  node [fontname="Helvetica", fontsize=12, style="filled", '
        'fillcolor="#F1F5F9", color="#475569", fontcolor="#0F172A", penwidth=1.6];',
        '  edge [fontname="Helvetica", fontsize=11, color="#64748B", '
        'fontcolor="#334155", arrowsize=0.8];',
        '  __start [shape=point, width=0.14, label="", color="#475569"];',
    ]

    for state in states:
        attributes = []
        if state in accepting_states:
            attributes.append("shape=doublecircle")
        else:
            attributes.append("shape=circle")

        if state in active_states:
            attributes.extend([
                'fillcolor="#BBF7D0"',
                'color="#15803D"',
                "penwidth=3",
            ])
        attributes.append(f'label="{_escape_dot(state)}"')
        lines.append(f'  "{_escape_dot(state)}" [{", ".join(attributes)}];')

    lines.append(f'  __start -> "{_escape_dot(start_state)}";')

    grouped_edges = defaultdict(list)
    for (source, symbol), destinations in transitions.items():
        for destination in destinations:
            grouped_edges[(source, destination)].append(symbol)

    for (source, destination), symbols in sorted(grouped_edges.items()):
        symbols = sorted(symbols, key=lambda value: (value == "ε", value))
        label = ", ".join(symbols)
        is_highlighted = any(
            (source, symbol, destination) in highlighted_edges for symbol in symbols
        )

        if is_highlighted:
            if all(symbol == "ε" for symbol in symbols):
                edge_attributes = 'color="#7C3AED", fontcolor="#6D28D9", penwidth=3'
            else:
                edge_attributes = 'color="#EA580C", fontcolor="#C2410C", penwidth=3'
            lines.append(
                f'  "{_escape_dot(source)}" -> "{_escape_dot(destination)}" '
                f'[label="{_escape_dot(label)}", {edge_attributes}];'
            )
        else:
            lines.append(
                f'  "{_escape_dot(source)}" -> "{_escape_dot(destination)}" '
                f'[label="{_escape_dot(label)}"];'
            )

    lines.append("}")
    return "\n".join(lines)
