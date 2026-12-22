# Setup on a Linux and NVIDIA machine

Everything runs in Docker, so the host distribution does not matter. The host needs an NVIDIA driver, Docker with the
Compose v2 plugin and the NVIDIA Container Toolkit.

GPU memory is the main limit. The detector and SAM 2 run next to the simulator; 12 GB or more is comfortable. With
6 GB, use smaller model variants.

## 1. Prerequisites

```bash
nvidia-smi                 # prints the GPU and the driver version
docker compose version     # Compose v2
docker run --rm --gpus all ubuntu nvidia-smi   # GPU access from a container
```

If the last command fails, install the NVIDIA Container Toolkit:

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt update && sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker
```

## 2. Build and start the containers

```bash
git clone --recurse-submodules https://github.com/orionop/time-budgeted-embodied-qa.git
cd time-budgeted-embodied-qa/docker
xhost +
docker compose -f compose_gpu.yml up --build -d
```

This starts two containers. `iros2026_system` is the challenge organisers' image with the simulator and the base
autonomy, and Compose pulls it. `iros2026_ai_module` is built from this repository and downloads the SAM 2 checkpoint
during the build. The code is copied into the image, so rebuild after a change:

```bash
docker compose -f compose_gpu.yml up --build -d ai_module
```

## 3. Run

```bash
# terminal 1: simulator and base autonomy
docker exec -it iros2026_system bash
/home/docker/autonomy_stack_mecanum_wheel_platform/system_simulation.sh
```
```bash
# terminal 2: perception, exploration and answering
docker exec -it iros2026_ai_module bash
export GEMINI_API_KEY=<your_key>
ros2 launch vln_orchestrator full_system.launch.py
```
```bash
# terminal 3: ask a question
docker exec -it iros2026_ai_module bash
ros2 topic pub --once /challenge_question std_msgs/msg/String "{data: 'How many chairs are there'}"
```

Exploration starts 75 seconds after the launch, once SAM 2 is loaded. `.env.example` lists the other supported model
providers and settings.

Launch arguments of `full_system.launch.py`:

| Argument | Default | Meaning |
|---|---|---|
| `boundary_file` | `boundary_sim.ply` | Area to explore. It has to match the scene |
| `object_file` | `config/challenge_classes.yaml` of the orchestrator, copied during the build | Object names given to the detector |
| `scenario` | `matterport_sim` | Settings file of the exploration planner |
| `explore_delay_s` | `75.0` | Wait before exploration starts |

The time budget and the stopping conditions are in `src/vln_orchestrator/config/orchestrator.yaml`.

## Troubleshooting

- **`Detection older than oldest odom` or `No neighboring cloud`:** the simulator was restarted while perception was
  running. Restart everything together.
- **`libortools.so: cannot open shared object`:** open the container with a login shell, `bash -lc`.
- **No simulator window:** run `xhost +` on the host again.
- **Out of GPU memory:** use smaller SAM 2 and detector variants.
- **Docker needs `sudo`:** `sudo usermod -aG docker $USER`, then log in again.
