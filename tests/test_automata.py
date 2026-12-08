import unittest

from automata.engine import (
    EPSILON,
    parse_csv,
    parse_transitions,
    validate_automaton,
    epsilon_closure,
    simulate,
)


class AutomataEngineTests(unittest.TestCase):
    def test_dfa_ending_in_01(self):
        states = ["q0", "q1", "q2"]
        alphabet = ["0", "1"]
        transitions, errors = parse_transitions(
            "q0,0,q1\nq0,1,q0\nq1,0,q1\nq1,1,q2\nq2,0,q1\nq2,1,q0",
            "DFA",
        )
        self.assertEqual(errors, [])
        self.assertEqual(
            validate_automaton("DFA", states, alphabet, "q0", {"q2"}, transitions),
            [],
        )

        cases = {
            "01": True,
            "101": True,
            "1101": True,
            "0001": True,
            "10": False,
            "111": False,
            "": False,
        }
        for value, expected in cases.items():
            result, error = simulate(
                "DFA", states, alphabet, "q0", {"q2"}, transitions, value
            )
            self.assertIsNone(error)
            self.assertEqual(result["accepted"], expected, value)

    def test_nfa_contains_01(self):
        states = ["q0", "q1", "q2"]
        alphabet = ["0", "1"]
        transitions, errors = parse_transitions(
            "q0,0,q0\nq0,1,q0\nq0,0,q1\nq1,1,q2\nq2,0,q2\nq2,1,q2",
            "NFA",
        )
        self.assertEqual(errors, [])
        cases = {
            "01": True,
            "101": True,
            "0001": True,
            "000": False,
            "111": False,
            "": False,
        }
        for value, expected in cases.items():
            result, error = simulate(
                "NFA", states, alphabet, "q0", {"q2"}, transitions, value
            )
            self.assertIsNone(error)
            self.assertEqual(result["accepted"], expected, value)

    def test_enfa_accepts_zero_or_more_a_followed_by_b(self):
        states = ["q0", "q1", "q2"]
        alphabet = ["a", "b"]
        transitions, errors = parse_transitions(
            "q0,ε,q1\nq1,a,q1\nq1,b,q2",
            "ENFA",
        )
        self.assertEqual(errors, [])
        cases = {
            "b": True,
            "ab": True,
            "aaab": True,
            "": False,
            "a": False,
            "ba": False,
        }
        for value, expected in cases.items():
            result, error = simulate(
                "ENFA", states, alphabet, "q0", {"q2"}, transitions, value
            )
            self.assertIsNone(error)
            self.assertEqual(result["accepted"], expected, value)

    def test_enfa_initial_epsilon_closure_is_computed(self):
        transitions, _ = parse_transitions("q0,ε,q1\nq1,ε,q2", "ENFA")
        closure, used_edges = epsilon_closure({"q0"}, transitions)
        self.assertEqual(closure, {"q0", "q1", "q2"})
        self.assertEqual(len(used_edges), 2)

    def test_enfa_epsilon_closure_handles_cycles(self):
        transitions, _ = parse_transitions(
            "q0,ε,q1\nq1,ε,q0\nq1,ε,q2", "ENFA"
        )
        closure, _ = epsilon_closure({"q0"}, transitions)
        self.assertEqual(closure, {"q0", "q1", "q2"})

    def test_epsilon_transition_rejected_for_dfa(self):
        transitions, errors = parse_transitions("q0,ε,q1", "DFA")
        self.assertTrue(any("only" in error for error in errors))
        validation = validate_automaton(
            "DFA", ["q0", "q1"], ["0"], "q0", {"q1"}, transitions
        )
        self.assertTrue(any("Epsilon" in error for error in validation))

    def test_epsilon_transition_rejected_for_nfa(self):
        transitions, errors = parse_transitions("q0,ε,q1", "NFA")
        self.assertTrue(errors)
        validation = validate_automaton(
            "NFA", ["q0", "q1"], ["0"], "q0", {"q1"}, transitions
        )
        self.assertTrue(any("Epsilon" in error for error in validation))

    def test_dfa_missing_transition_is_invalid(self):
        transitions, _ = parse_transitions("q0,0,q1", "DFA")
        errors = validate_automaton(
            "DFA", ["q0", "q1"], ["0", "1"], "q0", {"q1"}, transitions
        )
        self.assertTrue(any("missing" in error for error in errors))

    def test_dfa_multiple_destinations_is_invalid(self):
        transitions, _ = parse_transitions(
            "q0,0,q0\nq0,0,q1\nq0,1,q1\nq1,0,q1\nq1,1,q1", "DFA"
        )
        errors = validate_automaton(
            "DFA", ["q0", "q1"], ["0", "1"], "q0", {"q1"}, transitions
        )
        self.assertTrue(any("more than one" in error for error in errors))

    def test_nfa_can_have_multiple_destinations(self):
        transitions, errors = parse_transitions(
            "q0,0,q0\nq0,0,q1", "NFA"
        )
        self.assertEqual(errors, [])
        errors = validate_automaton(
            "NFA", ["q0", "q1"], ["0"], "q0", {"q1"}, transitions
        )
        self.assertEqual(errors, [])

    def test_input_symbol_outside_alphabet_returns_error(self):
        transitions, _ = parse_transitions("q0,0,q1\nq1,0,q1", "DFA")
        result, error = simulate(
            "DFA", ["q0", "q1"], ["0"], "q0", {"q1"}, transitions, "01"
        )
        self.assertIsNone(result)
        self.assertIn("outside the alphabet", error)

    def test_multi_character_alphabet_symbol_is_invalid(self):
        transitions, _ = parse_transitions("q0,ab,q1", "NFA")
        errors = validate_automaton(
            "NFA", ["q0", "q1"], ["ab"], "q0", {"q1"}, transitions
        )
        self.assertTrue(any("more than one character" in error for error in errors))

    def test_duplicate_states_are_invalid(self):
        transitions, _ = parse_transitions("q0,0,q0", "NFA")
        errors = validate_automaton(
            "NFA", ["q0", "q0"], ["0"], "q0", set(), transitions
        )
        self.assertTrue(any("unique" in error for error in errors))

    def test_unknown_transition_state_is_invalid(self):
        transitions, _ = parse_transitions("q0,0,q9", "NFA")
        errors = validate_automaton(
            "NFA", ["q0"], ["0"], "q0", set(), transitions
        )
        self.assertTrue(any("q9" in error for error in errors))

    def test_bad_transition_line_is_reported(self):
        transitions, errors = parse_transitions("q0 0 q1", "NFA")
        self.assertEqual(transitions, {})
        self.assertTrue(errors)

    def test_empty_input_can_be_accepted_by_nfa(self):
        transitions, _ = parse_transitions("q0,0,q1", "NFA")
        result, error = simulate(
            "NFA", ["q0", "q1"], ["0"], "q0", {"q0"}, transitions, ""
        )
        self.assertIsNone(error)
        self.assertTrue(result["accepted"])

    def test_nfa_rejects_when_no_path_remains(self):
        transitions, _ = parse_transitions("q0,0,q1", "NFA")
        result, error = simulate(
            "NFA", ["q0", "q1"], ["0", "1"], "q0", {"q1"}, transitions, "1"
        )
        self.assertIsNone(error)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["final_states"], set())

    def test_csv_parser_trims_whitespace(self):
        self.assertEqual(parse_csv(" q0, q1 , q2 "), ["q0", "q1", "q2"])

    def test_epsilon_aliases_are_normalized(self):
        transitions, errors = parse_transitions("q0,eps,q1", "ENFA")
        self.assertEqual(errors, [])
        self.assertIn(("q0", EPSILON), transitions)


if __name__ == "__main__":
    unittest.main()
