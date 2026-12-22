"""Tests of the language side: question routing, decomposition and instruction parsing."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vln_orchestrator.question_router import QType, classify  # noqa: E402
from vln_orchestrator.reasoning.decomposition import heuristic_decompose  # noqa: E402
from vln_orchestrator.reasoning.instruction_parser import GoalKind, parse_instruction  # noqa: E402


@pytest.mark.parametrize("question, expected", [
    ("How many mugs are on the desk?", QType.NUMERICAL),
    ("Count the lamps next to the bed.", QType.NUMERICAL),
    ("Find the mug closest to the keyboard.", QType.OBJECT_REFERENCE),
    ("The green chair nearest to the door.", QType.OBJECT_REFERENCE),
    ("Go to the desk and stop at the bookshelf.", QType.INSTRUCTION_FOLLOWING),
    ("Take the path between the bed and the wardrobe, then stop at the lamp.", QType.INSTRUCTION_FOLLOWING),
])
def test_routing(question, expected):
    assert classify(question) == expected


@pytest.mark.parametrize("question, relation, anchor", [
    ("How many mugs are on the desk?", "on", "desk"),
    ("How many shelves are above the bed?", "above", "bed"),
    ("How many boxes are below a window?", "below", "window"),
])
def test_relation(question, relation, anchor):
    d = heuristic_decompose(question)
    assert d.spatial_relation == relation
    assert anchor in d.anchor_object


def test_colour_is_an_attribute():
    d = heuristic_decompose("Find the green mug closest to the keyboard.")
    assert "green" in d.attributes and "mug" in d.target_object


def test_identity_adjective_stays_on_the_noun():
    d = heuristic_decompose("How many potted plants are on a desk?")
    assert "potted" not in d.attributes


def test_instruction_order():
    goals = parse_instruction("Go to the desk and stop at the bookshelf.").subgoals
    assert "desk" in goals[0].landmark
    assert goals[-1].kind == GoalKind.STOP and "bookshelf" in goals[-1].landmark


def test_instruction_via_and_avoid():
    text = ("Take the path between the bed and the wardrobe, avoid the path between the desk and the sofa, "
            "and stop at the lamp.")
    kinds = [g.kind for g in parse_instruction(text).subgoals]
    assert GoalKind.VIA in kinds and GoalKind.AVOID in kinds


def test_and_inside_a_landmark_is_not_split():
    goals = parse_instruction("Go to the desk and stop at the plant between the shelf and the door.").subgoals
    assert goals[-1].kind == GoalKind.STOP and "door" in goals[-1].landmark
