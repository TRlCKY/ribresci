*This project has been created as part of the 42 curriculum by ribresci.*

# Fly-in

Drones are interesting.

## Description

Fly-in is a drone routing simulator. Given a map describing a network of zones (hubs) connected by links, the program moves a fleet of drones from a single **start** zone to a single **end** zone, one discrete turn at a time, while respecting:

- the zone types (`normal`, `priority`, `restricted`, `blocked`),
- the zone capacity (`max_drones`),
- the link capacity (`max_link_capacity`).

The goal is to deliver all drones in as few turns as possible. The result is shown in a Pygame window and, turn after turn, in the terminal.

The project is written in Python 3.10+, is fully type-hinted (checked with `mypy`), follows `flake8`, is object-oriented, and does not use any graph library (no `networkx`, `graphlib`, ...). Only the standard library (`heapq`, `sys`) and `pygame` for the display are used.

### Project layout

| File | Role |
| --- | --- |
| `Fly-in.py` | Entry point: parses the map, runs the simulation, runs the Pygame loop |
| `parser.py` | Validates the map file and raises `ParsingException` with the line and the cause |
| `classes.py` | `Hub`, `Connection`, `Drone`, `ParsingException` and the functions that build them from the parsed lines |
| `solver.py` | Dijkstra distance map and the turn-by-turn simulation |
| `utils.py` | Helpers (end-of-simulation check, drone positions per turn) |
| `pygame_stuff.py` | `Visualizer` class: drawing and animation |
| `images/` | Background, drone, finished-drone and hub images |

## Instructions

### Requirements

- Python 3.10 or later
- `pygame` (needed to run the visualization)
- `flake8` and `mypy` (for linting)

### Installation

```bash
make install        # installs the packages listed in requirements.txt
pip install pygame  # if pygame is not already installed
```

> `requirements.txt` currently lists `flake8` and `mypy`. Add `pygame` to it if you want `make install` to install it too.

### Execution

```bash
make run maps/my_map.txt
# or
python3 Fly-in.py maps/my_map.txt
```

The program takes exactly one argument: the path to the map file.

### Makefile rules

| Rule | Description |
| --- | --- |
| `make install` | Install the dependencies |
| `make run <map>` | Run the simulation on the given map |
| `make debug` | Run the program under `pdb` |
| `make clean` | Remove `__pycache__`, `.mypy_cache`, `.pytest_cache` |
| `make lint` | `flake8 .` + `mypy` with the mandatory flags |
| `make lint-strict` | `flake8 .` + `mypy --strict` |

### Controls (graphical window)

| Key | Action |
| --- | --- |
| `Space` / `Right` | Next turn (and prints that turn in the terminal the first time it is reached) |
| `Left` | Previous turn |
| `Esc` / close window | Quit |

### Required images

The visualizer looks for these files in `images/` (if one is missing, a fallback is used and the program does not crash):

| File | Use | Fallback |
| --- | --- | --- |
| `Background.png` | Window background | — |
| `Drone.png` | Drone in flight | magenta circle |
| `Drone_finish.png` | Drone that reached the end hub | same image as the normal drone |
| `Hub.png` | Icon drawn on every hub | no icon |

## Map format

```
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: tunnelB 7 4 [zone=normal color=red]
hub: obstacleX 5 5 [zone=blocked color=gray]
connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

- `nb_drones: N` must be the first meaningful line (comments starting with `#` and empty lines are ignored).
- Exactly one `start_hub:` and one `end_hub:`.
- Metadata (all optional, any order, inside `[...]`): `zone=normal|priority|restricted|blocked`, `color=<name>`, `max_drones=<n>`.
- `max_drones` is ignored on the start and end hubs (no capacity limit).
- Connections are bidirectional: `connection: a-b [max_link_capacity=n]`. Zone names cannot contain dashes or spaces.

### Parser checks

The parser stops the program with a `ParsingException` and a message with the line number when it finds:

- a missing, duplicated or misplaced `nb_drones`, `start_hub`, `end_hub`;
- an invalid line;
- non-integer coordinates, or two hubs with the same coordinates;
- two hubs with the same name;
- a connection that uses an undefined hub, links a hub to itself, or is duplicated (including `a-b` / `b-a`);
- invalid metadata, an invalid zone type, `max_drones` or `max_link_capacity` that is not a positive integer;
- a start or end hub without any connection.

## Algorithm

### Overview

The solver is split in two phases:

1. **Distance map** (computed once): Dijkstra from the **end** hub gives, for every hub, the minimum number of turns needed to reach the end.
2. **Turn-by-turn simulation**: at every turn each drone looks at its neighbours and moves to the best one that has room.

### 1. Dijkstra (`solver.dijkstra`)

- Implemented by hand with a binary heap (`heapq`).
- The search starts from the end hub, so one run gives the distance to the goal from *every* hub.
- The cost of a move is the cost of the **destination** zone: 1 for `normal` and `priority`, 2 for `restricted`. `blocked` zones are never expanded, so no path can go through them.
- Complexity: `O((V + E) log V)`, done once and cached in a dictionary (`name -> distance`); it is never recomputed during the simulation.

### 2. Simulation (`solver.start`)

At each turn:

1. All the connection counters are reset (they only count the drones that use the link *in this turn*).
2. Drones that are in flight towards a `restricted` zone arrive now. They are not allowed to wait on the link, as required by the subject.
3. Every other drone (in id order) evaluates its neighbours. A neighbour is discarded if:
   - it is `blocked`;
   - the drone has already visited it (avoids loops and ping-pong);
   - the link has reached `max_link_capacity` for this turn;
   - the hub is full (`max_drones`).

   Among the remaining ones the drone picks the neighbour with the lowest distance to the end; on ties a `priority` zone is preferred.
4. If no neighbour is good, the drone **waits** in its hub.
5. A drone that moves frees its old hub and immediately takes room in the new one. When the destination is `restricted`, the spot is reserved right away, so the drone is sure to find room when it arrives one turn later.

The simulation ends when all the drones are in the end hub. A safety limit (420 turns) raises an exception if the drones cannot finish (for example, a map where the end is unreachable).

### How the requirements are covered

| Requirement | How |
| --- | --- |
| Costs of restricted / priority zones | Cost 2 in Dijkstra and a 2-turn flight; `priority` wins on ties |
| Zone and link capacity | Checked for every move, every turn |
| Distribution over several paths | When the best path is full, the drone takes another neighbour that is closer to the end, or waits |
| Strategic waiting | A drone with no valid move waits instead of blocking others |
| Blocked zones | Never entered, never used for distances |
| Deadlocks / loops | Drones never go back to a hub they already visited |

### Complexity and memory

- Dijkstra: `O((V + E) log V)`, once.
- Each turn: `O(D · deg)` where `D` is the number of drones and `deg` the number of connections of a hub.
- Memory: the distance map is `O(V)`; the history of the turns and the drone positions (needed by the visualizer to go back and forth) are `O(T · D)`.

### Limits

The routing is a greedy strategy guided by exact distances. It is fast and works with any number of drones, but it does not compute a global optimum for the number of turns: on maps with several alternative routes of similar length it may not use all of them in the best possible way. The scoring targets of the subject should be checked map by map during testing.

## Visual representation

The graphical interface (Pygame, 1600×1000 window) is built to make the simulation easy to follow:

- **Automatic layout**: the map is scaled and centred to fit in the window, whatever its coordinates.
- **Colors**: every hub is drawn with the `color=` given in the map (any color name understood by Pygame; gray if the name is unknown or missing). Start, end, restricted, priority zones can be recognised at a glance.
- **Labels**: the hub name is drawn above each hub, and the font is shrunk until the name fits.
- **Links**: drawn as lines between hubs.
- **Smooth animation**: drones slide from their previous position to the new one, so it is clear who moved and where.
- **Restricted zones**: a drone in flight towards a restricted hub is drawn at the middle of the connection for one turn.
- **Arrival feedback**: when a drone is in the end hub its image changes (`Drone_finish.png`).
- **Turn counter**: `Turn X/Y` is shown in the top-left corner.
- **Step-by-step navigation**: with `Space`/`Right` and `Left` you can go forward and **backward** through the turns, at your own pace, to inspect a tricky situation.
- **Terminal log**: every new turn that is reached is also printed in the terminal.

## Example

Input (`example.txt`, the map of the subject):

```
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: tunnelB 7 4 [zone=normal color=red]
hub: obstacleX 5 5 [zone=blocked color=gray]
connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

Command:

```bash
python3 Fly-in.py example.txt
```

Terminal output (printed while stepping through the turns with `Space`). All 5 drones arrive in **6 turns**:

```
Turn 1:
Drone 1 reached hub 'corridorA'
Drone 2 is reaching a restricted hub
Drone 3 is waiting in hub 'hub'
Drone 4 is waiting in hub 'hub'
Drone 5 is waiting in hub 'hub'

Turn 2:
Drone 2 reached hub 'roof1'
Drone 1 reached hub 'tunnelB'
Drone 3 reached hub 'corridorA'
Drone 4 is waiting in hub 'hub'
Drone 5 is waiting in hub 'hub'

Turn 3:
Drone 1 reached hub 'goal'
Drone 2 reached hub 'roof2'
Drone 3 reached hub 'tunnelB'
Drone 4 reached hub 'corridorA'
Drone 5 is reaching a restricted hub

Turn 4:
Drone 5 reached hub 'roof1'
Drone 2 reached hub 'goal'
Drone 3 reached hub 'goal'
Drone 4 reached hub 'tunnelB'

Turn 5:
Drone 4 reached hub 'goal'
Drone 5 reached hub 'roof2'

Turn 6:
Drone 5 reached hub 'goal'
```

Example of an invalid map and the resulting error:

```
nb_drones: 0
...
```

```
ParsingException: Invalid line or number of drones in line 1.
```

## Resources

### References

- Dijkstra's algorithm: <https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm>
- Python `heapq` (priority queue): <https://docs.python.org/3/library/heapq.html>
- Pygame documentation: <https://www.pygame.org/docs/>
- PEP 8, PEP 257, PEP 484 (style, docstrings, type hints): <https://peps.python.org/>
- mypy documentation: <https://mypy.readthedocs.io/>
- flake8 documentation: <https://flake8.pycqa.org/>

### Use of AI

AI tools were used to better understand concepts such as pygame rappresentation.
