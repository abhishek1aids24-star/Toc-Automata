"""Streamlit interface for the Automata Simulator."""

import streamlit as st

from automata.engine import (
    parse_csv,
    parse_transitions,
    validate_automaton,
    simulate,
)
from examples.presets import PRESETS
from visualization.diagram import make_dot


st.set_page_config(
    page_title="Automata Simulator",
    page_icon="🔁",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_selected_preset():
    """Copy the selected preset into the editable session-state fields."""
    preset = PRESETS[st.session_state["preset_choice"]]
    st.session_state["kind"] = preset["kind"]
    st.session_state["states_text"] = preset["states"]
    st.session_state["alphabet_text"] = preset["alphabet"]
    st.session_state["start_state"] = preset["start"]
    st.session_state["accepting_text"] = preset["accepting"]
    st.session_state["transitions_text"] = preset["transitions"]
    st.session_state["simulation_result"] = None
    st.session_state["step_index"] = 0


def config_signature(kind, states, alphabet, start, accepting, transitions, input_text):
    """Stable signature used to prevent displaying a stale simulation."""
    transition_items = tuple(sorted(
        (source, symbol, tuple(sorted(destinations)))
        for (source, symbol), destinations in transitions.items()
    ))
    return (
        kind,
        tuple(states),
        tuple(alphabet),
        start,
        tuple(sorted(accepting)),
        transition_items,
        input_text,
    )


# Initialize fields only once. Streamlit preserves them between reruns.
if "preset_choice" not in st.session_state:
    st.session_state["preset_choice"] = "DFA – Binary strings ending with 01"

initial_preset = PRESETS[st.session_state["preset_choice"]]
initial_values = {
    "kind": initial_preset["kind"],
    "states_text": initial_preset["states"],
    "alphabet_text": initial_preset["alphabet"],
    "start_state": initial_preset["start"],
    "accepting_text": initial_preset["accepting"],
    "transitions_text": initial_preset["transitions"],
    "input_text": "101",
    "simulation_result": None,
    "step_index": 0,
}
for key, value in initial_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


st.title("🔁 Automata Simulator")
st.caption("Build, visualize and test DFA, NFA and ε-NFA machines")
st.write(
    "Create an automaton by defining its states and transitions. "
    "Then enter a string and inspect how the machine processes it step by step."
)

with st.sidebar:
    st.header("1. Automaton designer")
    st.selectbox(
        "Load an example",
        options=list(PRESETS.keys()),
        key="preset_choice",
        on_change=load_selected_preset,
    )
    st.caption(PRESETS[st.session_state["preset_choice"]]["description"])

    st.selectbox("Automaton type", ["DFA", "NFA", "ENFA"], key="kind")
    st.text_input("States (comma-separated)", key="states_text")
    st.text_input(
        "Alphabet (single characters, comma-separated)",
        key="alphabet_text",
        help="Example: 0,1 or a,b. Each input symbol must be one character.",
    )
    st.text_input("Start state", key="start_state")
    st.text_input("Accepting states (comma-separated)", key="accepting_text")
    st.text_area(
        "Transitions (one per line)",
        key="transitions_text",
        height=210,
        help=(
            "Format: source,symbol,destination. "
            "For an ε-NFA, use ε or eps for an epsilon transition."
        ),
    )
    st.info(
        "Example transition:\n\n"
        "`q0,0,q1`\n\n"
        "Epsilon transition (ε-NFA only):\n\n"
        "`q0,ε,q1`"
    )


states = parse_csv(st.session_state["states_text"])
alphabet = parse_csv(st.session_state["alphabet_text"])
accepting_states = set(parse_csv(st.session_state["accepting_text"]))
transitions, parse_errors = parse_transitions(
    st.session_state["transitions_text"], st.session_state["kind"]
)
validation_errors = parse_errors + validate_automaton(
    st.session_state["kind"],
    states,
    alphabet,
    st.session_state["start_state"].strip(),
    accepting_states,
    transitions,
)

design_tab, guide_tab, theory_tab = st.tabs([
    "🧪 Simulator",
    "📖 User guide",
    "🧠 Automata concepts",
])

with design_tab:
    setup_col, diagram_col = st.columns([0.95, 1.2], gap="large")

    with setup_col:
        st.subheader("2. Test an input string")
        st.text_input(
            "Input string",
            key="input_text",
            help="The empty string is allowed: leave this field blank.",
        )

        run_clicked = st.button(
            "▶ Run simulation",
            type="primary",
            use_container_width=True,
        )

        if validation_errors:
            st.error("The automaton has configuration errors. Fix them in the sidebar:")
            for error in validation_errors:
                st.write(f"- {error}")
        else:
            st.success(f"{st.session_state['kind']} configuration is valid.")

        current_signature = config_signature(
            st.session_state["kind"],
            states,
            alphabet,
            st.session_state["start_state"].strip(),
            accepting_states,
            transitions,
            st.session_state["input_text"],
        )

        if run_clicked:
            st.session_state["simulation_result"] = None
            st.session_state["step_index"] = 0
            if not validation_errors:
                result, simulation_error = simulate(
                    st.session_state["kind"],
                    states,
                    alphabet,
                    st.session_state["start_state"].strip(),
                    accepting_states,
                    transitions,
                    st.session_state["input_text"],
                )
                if simulation_error:
                    st.error(simulation_error)
                else:
                    st.session_state["simulation_result"] = {
                        "signature": current_signature,
                        "result": result,
                    }

        stored = st.session_state.get("simulation_result")
        is_current_result = (
            stored is not None
            and stored["signature"] == current_signature
            and not validation_errors
        )

        if stored is not None and not is_current_result:
            st.info("The automaton or input has changed. Run the simulation again.")

        if is_current_result:
            result = stored["result"]
            history = result["history"]
            max_step = len(history) - 1

            st.markdown("**3. Step controls**")
            step_index = min(
                max(st.session_state.get("step_index", 0), 0),
                max_step,
            )
            st.session_state["step_index"] = step_index

            controls = st.columns(3)
            if controls[0].button("⏮ Start", use_container_width=True):
                st.session_state["step_index"] = 0
                st.rerun()
            if controls[1].button(
                "← Previous",
                disabled=step_index == 0,
                use_container_width=True,
            ):
                st.session_state["step_index"] = step_index - 1
                st.rerun()
            if controls[2].button(
                "Next →",
                disabled=step_index == max_step,
                use_container_width=True,
            ):
                st.session_state["step_index"] = step_index + 1
                st.rerun()

            st.slider(
                "Simulation step",
                min_value=0,
                max_value=max_step,
                key="step_index",
                help="Step 0 is the initial configuration. Each later step consumes one input symbol.",
            )

            step = history[st.session_state["step_index"]]
            total_symbols = len(st.session_state["input_text"])

            st.progress(
                1.0 if total_symbols == 0 else len(step["consumed"]) / total_symbols,
                text=f"Input consumed: {len(step['consumed'])} of {total_symbols}",
            )
            st.write(f"**Consumed:** `{step['consumed'] or 'ε (nothing yet)'}`")
            st.write(f"**Remaining:** `{step['remaining'] or 'ε (nothing)'}`")

            active_text = ", ".join(sorted(step["active_states"])) or "∅ (no active states)"
            st.write(f"**Active state(s):** {active_text}")

            if step["symbol"] is not None:
                st.write(f"**Current input symbol:** `{step['symbol']}`")
            if step["epsilon_edges"]:
                st.caption(
                    "Epsilon moves used: "
                    + ", ".join(
                        f"{source} —ε→ {destination}"
                        for source, _, destination in step["epsilon_edges"]
                    )
                )

            if st.session_state["step_index"] == max_step:
                if result["accepted"]:
                    st.success("✅ ACCEPTED — at least one accepting state is active.")
                else:
                    st.error("❌ REJECTED — no accepting state is active.")
                st.write(
                    "**Final active state(s):** "
                    + (", ".join(sorted(result["final_states"])) or "None")
                )
            else:
                st.info("The input is not fully processed yet. Select Next to continue.")

    with diagram_col:
        st.subheader("4. State transition diagram")
        if validation_errors:
            st.warning("The diagram will appear after the automaton is valid.")
        else:
            active_states = set()
            highlighted_edges = set()
            stored = st.session_state.get("simulation_result")

            if stored is not None and stored["signature"] == current_signature:
                step = stored["result"]["history"][
                    min(
                        st.session_state.get("step_index", 0),
                        len(stored["result"]["history"]) - 1,
                    )
                ]
                active_states = step["active_states"]
                highlighted_edges = set(step["symbol_edges"]) | set(step["epsilon_edges"])

            dot_source = make_dot(
                states,
                st.session_state["start_state"].strip(),
                accepting_states,
                transitions,
                active_states,
                highlighted_edges,
            )
            st.graphviz_chart(dot_source, use_container_width=True)
            st.caption(
                "Green state = currently active • Double circle = accepting state "
                "• Orange arrow = input transition • Purple arrow = epsilon transition"
            )

    st.divider()
    st.subheader("5. Transition table")
    table_rows = []
    transition_symbols = list(alphabet)
    if st.session_state["kind"] == "ENFA":
        transition_symbols.append("ε")

    for state in states:
        row = {"State": state}
        for symbol in transition_symbols:
            destinations = sorted(transitions.get((state, symbol), set()))
            row[symbol] = ", ".join(destinations) if destinations else "—"
        table_rows.append(row)

    if table_rows:
        st.dataframe(table_rows, use_container_width=True, hide_index=True)

    with st.expander("View all simulation configurations"):
        stored = st.session_state.get("simulation_result")
        if stored is not None and stored["signature"] == current_signature:
            rows = []
            for item in stored["result"]["history"]:
                rows.append({
                    "Step": item["step"],
                    "Consumed": item["consumed"] or "ε",
                    "Remaining": item["remaining"] or "ε",
                    "Active states": ", ".join(sorted(item["active_states"])) or "∅",
                    "Symbol": item["symbol"] or "—",
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.caption("Run a valid simulation to see its full history.")


with guide_tab:
    st.header("How to use the simulator")
    st.markdown("""
1. Choose a built-in example or select **Custom – Start with a sample DFA**.
2. Select the automaton type: DFA, NFA or ENFA.
3. Enter the states, alphabet, start state and accepting states in the sidebar.
4. Enter each transition on a new line using `source,symbol,destination`.
5. For an ε-NFA, write `ε` or `eps` as the transition symbol for an epsilon move.
6. Enter an input string and select **Run simulation**.
7. Use **Start**, **Previous**, **Next** and the step slider to inspect the run.
8. Check the final **ACCEPTED** or **REJECTED** result.

**Input rule:** Each alphabet symbol is one character. For example, use alphabet `0,1`
for binary strings. Leave the input field blank to test the empty string.
""")
    st.subheader("Example transition list")
    st.code("q0,0,q1\nq0,1,q0\nq1,1,q2", language="text")
    st.write("The transition `q0,0,q1` means: when the machine is in q0 and reads 0, it can move to q1.")


with theory_tab:
    st.header("Automata concepts")
    st.subheader("DFA — Deterministic Finite Automaton")
    st.write(
        "For every state and every input symbol, a DFA must have exactly one "
        "next state. A DFA does not use epsilon transitions."
    )
    st.subheader("NFA — Non-deterministic Finite Automaton")
    st.write(
        "For a state and an input symbol, an NFA may have zero, one or several "
        "possible next states. It accepts if at least one possible path finishes "
        "in an accepting state after all input is consumed."
    )
    st.subheader("ε-NFA — Epsilon-NFA")
    st.write(
        "An ε-NFA can change state without consuming an input character. "
        "The simulator calculates epsilon closure initially and after every "
        "input-symbol transition."
    )
    st.subheader("Acceptance rule")
    st.write(
        "After the entire input has been consumed, the string is accepted if "
        "at least one active state is an accepting state."
    )
    st.subheader("Important terms")
    st.markdown("""
- **State:** a condition or position of the automaton.
- **Alphabet:** the set of allowed input symbols.
- **Transition:** a rule that changes the current state.
- **Start state:** the state where processing begins.
- **Accepting state:** a state that allows the input to be accepted.
- **Epsilon (ε):** a move that consumes no input symbol.
- **Epsilon closure:** all states reachable using zero or more epsilon moves.
""")

with st.expander("About this project"):
    st.write(
        "This educational application demonstrates automaton design, transition "
        "validation, string processing, state diagrams, transition tables and "
        "step-by-step simulation for DFA, NFA and ε-NFA."
    )
    st.write("Technologies: Python, Streamlit and Graphviz.")
