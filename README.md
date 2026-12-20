# Time-Budgeted Embodied Question Answering

Vision-language navigation stack for the
[CMU Vision-Language-Navigation Challenge 2026](https://www.ai-meets-autonomy.com/cmu-vln-challenge).

[Project page](https://anuragshetye.com/research/vln)

A robot in an unknown indoor environment is asked a question in natural language, such as how many of an object
there are or which one is meant. It has to explore, build a map of what it sees and answer within a time budget.
This repository holds the challenge AI module that does this. It is one part of a larger project on multi-robot
question answering under a time budget; the allocation and stopping work is not part of this repository.

## Method

```
question ─► question router ─┬─► numerical              counts matching instances in the semantic map
                             ├─► object reference       resolves the referred object, with VLM attribute checks
                             └─► instruction following  locates landmarks and streams waypoints

sensors ─► open-vocabulary detector ─► 3D semantic mapping ─► semantic map
                                        exploration planner ─► waypoints
```

| Question type | Status |
|---|---|
| Numerical | Implemented |
| Object reference | Implemented |
| Instruction following | Partial: reaches landmarks, no "avoid" or "via" route planning |

## Repository layout

```
ai_module/
├── src/vln_orchestrator/   question routing, reasoning, handlers, exploration and tests
├── src/vlm_node/           VLM exploration coordinator
├── src/tare_planner/       exploration planner
├── src/dummy_vlm/          organisers' reference module
├── vendor/sysnav/          semantic mapping from SysNav
├── docker/                 AI module image
└── PC_SETUP.md             full bring-up on a Linux and NVIDIA machine
autonomy_stack_mecanum_wheel_platform/   base autonomy and simulator (submodule)
docker/                     compose files for the full system
eval_harness/               proxy scorers for the training scenes
questions/                  challenge training questions
```

## Installation

Requirements: Docker with Compose v2, an NVIDIA GPU and the NVIDIA Container Toolkit.

```bash
git clone --recurse-submodules https://github.com/orionop/time-budgeted-embodied-qa.git
cd time-budgeted-embodied-qa
cp .env.example .env        # add your VLM provider key; .env is never committed
cd docker
docker compose -f compose_gpu.yml up --build -d
```

[`ai_module/PC_SETUP.md`](ai_module/PC_SETUP.md) covers drivers, model weights and troubleshooting.

## Running

Inside the AI module container:

```bash
ros2 launch vln_orchestrator full_system.launch.py scenario:=indoor
```

## Tests

The reasoning code does not depend on ROS and can be tested anywhere:

```bash
cd ai_module/src/vln_orchestrator
python3 -m pytest test
```

## Acknowledgements

- Task, simulator, base autonomy and questions: the
  [CMU VLN Challenge 2026](https://github.com/Yuxin916/CMU-VLN-Challenge-2026) organisers, whose repository this
  one is built on. See their README for the task specification and scoring.
- Semantic mapping and VLM reasoning: [SysNav](https://github.com/zwandering/SysNav) (BSD 3-Clause, see
  `ai_module/vendor/sysnav/`).

## Licence

[Apache 2.0](LICENSE). Vendored code keeps its own licence.
