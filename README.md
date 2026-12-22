<p align="center">
  <img src="assets/cover.webp" width="100%" alt="Robots exploring a floor plan to answer how many chairs there are, with a time budget and a choice between exploring and answering">
  <br>
  <sub>Asked a question under a time budget, the robots explore or commit to an answer</sub>
</p>

<h1 align="center">Time-Budgeted Embodied Question Answering</h1>

<p align="center">Vision-language navigation stack for the CMU VLN Challenge 2026</p>

<h3 align="center">Anurag Shetye<sup>*1</sup>,&nbsp; Swarnav Halder<sup>*2</sup>,&nbsp; Arpita Sinha<sup>1</sup></h3>

<p align="center">
  <sup>1</sup>Centre for Systems and Control, Indian Institute of Technology Bombay<br>
  <sup>2</sup>Department of Mechanical Engineering, Indian Institute of Technology Bhubaneswar<br>
  <sup>*</sup>Equal contribution
</p>

<p align="center">
  <a href="https://anuragshetye.com/research/vln">Project page</a>
  &nbsp;·&nbsp;
  <a href="#method">Method</a>
  &nbsp;·&nbsp;
  <a href="#installation">Installation</a>
  &nbsp;·&nbsp;
  <a href="#running">Running</a>
  &nbsp;·&nbsp;
  <a href="#license">License</a>
</p>

A robot in an unknown indoor environment is asked a question in natural language, such as how many of an object
there are or which one is meant. It has to explore, build a map of what it sees and answer within ten minutes.
This repository holds the AI module that does this for the
[CMU Vision-Language-Navigation Challenge 2026](https://www.ai-meets-autonomy.com/cmu-vln-challenge).

## Method

<p align="center">
  <img src="assets/pipeline.webp" width="100%" alt="Pipeline from question and sensors to the three question handlers">
</p>

An open-vocabulary detector and 3D semantic mapping build a map of objects while an exploration planner moves the
robot. A router sends the question to one of three handlers, which answer from the map.

| Question type | Example | How it is answered |
|---|---|---|
| Numerical | How many sofas are below a window? | Merges duplicate detections, then counts the objects that satisfy the relation |
| Object reference | Find the pillow closest to the book on the stool. | Ranks candidates by geometry and checks their images with a vision-language model |
| Instruction following | Take the path between the two columns, and stop at the tray on the table. | Finds the landmarks in order and plans a route around the regions to avoid |

**Time budget.** The robot answers when exploration finishes or the map stops growing. After seven minutes it answers
from the map it has.

**Regions to avoid.** When a straight path passes too close to a forbidden region, the planner adds a waypoint that
bends the route around it.

<p align="center">
  <img src="assets/route.webp" width="70%" alt="Planned route bending around a region to avoid">
  <br>
  <sub>Output of the route planner on an example layout</sub>
</p>

The router classifies all 75 training questions of the challenge correctly.

## Repository layout

```
ai_module/
├── src/vln_orchestrator/   question routing, reasoning, handlers and tests
├── src/vlm_node/           exploration coordinator
├── src/tare_planner/       exploration planner
├── vendor/sysnav/          semantic mapping
├── docker/                 AI module image
└── PC_SETUP.md             full setup on a Linux and NVIDIA machine
autonomy_stack_mecanum_wheel_platform/   base autonomy and simulator
docker/                     compose files for the full system
```

## Installation

Requirements: Docker with Compose v2, an NVIDIA GPU and the NVIDIA Container Toolkit.

```bash
git clone --recurse-submodules https://github.com/orionop/time-budgeted-embodied-qa.git
cd time-budgeted-embodied-qa/docker
docker compose -f compose_gpu.yml up --build -d
```

[`ai_module/PC_SETUP.md`](ai_module/PC_SETUP.md) covers drivers, model weights and troubleshooting.

## Running

The simulator and its scene come in the challenge organisers' Docker image. Start it in the system container:

```bash
docker exec -it iros2026_system bash
/home/docker/autonomy_stack_mecanum_wheel_platform/system_simulation.sh
```

Start the AI module in its own container, with a key for the vision-language model:

```bash
docker exec -it iros2026_ai_module bash
export GEMINI_API_KEY=<your_key>
ros2 launch vln_orchestrator full_system.launch.py
```

Ask a question from another terminal in the same container:

```bash
ros2 topic pub --once /challenge_question std_msgs/msg/String "{data: 'How many chairs are there'}"
```

The reasoning code does not need ROS, so its tests run anywhere:

```bash
cd ai_module/src/vln_orchestrator
python3 -m pytest test
```

### Using your own robot

The AI module only talks to the robot through ROS 2 topics, so it can run without the simulator.

| Direction | Topic | Content |
|---|---|---|
| In | `/camera/image` | 360° camera image |
| In | `/registered_scan` | Lidar points in the map frame |
| In | `/state_estimation`, `/state_estimation_at_scan` | Robot pose, and the pose at the time of the scan |
| In | `/terrain_map`, `/terrain_map_ext` | Local terrain map from the base autonomy |
| In | `/challenge_question` | The question |
| Out | `/way_point`, `/way_point_with_heading` | Where the robot should drive |
| Out | `/numerical_response`, `/selected_object_marker` | The answer: a number or a box around the object |

1. Set the camera model and its position relative to the lidar in
   `ai_module/vendor/sysnav/semantic_mapping/semantic_mapping/cloud_image_fusion.py`.
2. List the objects of your environment in `ai_module/src/vln_orchestrator/config/challenge_classes.yaml`.
3. Set the area to explore with `boundary_file:=<file.ply>` when launching `full_system.launch.py`.

## Acknowledgements

- Task, simulator, base autonomy and questions: the
  [CMU VLN Challenge 2026](https://github.com/Yuxin916/CMU-VLN-Challenge-2026) organisers, whose repository this
  one is built on.
- Semantic mapping and VLM reasoning: [SysNav](https://github.com/zwandering/SysNav) (BSD 3-Clause, see
  `ai_module/vendor/sysnav/`).

## License

Apache 2.0, see `LICENSE`. Vendored code keeps its own license.
