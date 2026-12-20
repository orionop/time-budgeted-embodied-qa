# vln_orchestrator

CMU VLN Challenge 2026 AI module. Replaces `dummy_vlm`: it receives the challenge
question, classifies it, and dispatches to the pipeline for that question type.

## Architecture

```
/challenge_question ─► orchestrator_node ─► question_router.classify()
                                            │
                 ┌──────────────────────────┼───────────────────────────┐
                 ▼                           ▼                           ▼
        NumericalHandler          ObjectReferenceHandler       InstructionFollowingHandler
        (/numerical_response)     (/selected_object_marker)    (/way_point_with_heading)
```

- `question_router.py` — robust classification of the three question types.
  Validated to 100% on all 75 training questions (`test/test_question_router.py`).
  Handles phrasings the base `dummyVLM.cpp` mis-routes ("Count ...", "The ...").
- `orchestrator_node.py` — ROS2 node implementing the exact topic contract from
  `ai_module/src/dummy_vlm/src/dummyVLM.cpp` (subscribes `/challenge_question`,
  `/state_estimation`; publishes `/numerical_response`, `/selected_object_marker`,
  `/way_point_with_heading`).
- `handlers/`: one per question type. Numerical counts matching instances in the semantic map, object reference
  resolves the referred object with VLM attribute verification, and instruction following builds a route through
  the named landmarks around the regions to avoid.

## Build & run (on the ROS2 Jazzy box)

```bash
cd ai_module           # colcon workspace root
colcon build --packages-select vln_orchestrator
source install/setup.bash
ros2 launch vln_orchestrator vln_orchestrator.launch.py
```

To swap it in for the dummy in the system startup script, replace the
`ros2 launch dummy_vlm dummy_vlm.launch` line with the launch command above.

## Components

- Question router for the three question types
- Question decomposition, instruction parsing, spatial predicates and counting (`reasoning/`)
- Adapter from SysNav object nodes to a semantic map (`perception/`)
- Explore-then-answer state machine with frontier waypoints (`exploration/`)

The orchestrator subscribes to `/object_nodes_list` for the semantic map. The reasoning code and the adapter do
not depend on ROS and are unit-tested in `test/`.
