# RescueIQ
Educational emergency dispatch simulation for two students, running locally on Windows.

## Start
Install Python 3 and GCC (MSYS2 UCRT64). Open the project directory and run `start.cmd`. The launcher builds the C engine, creates a virtual environment, installs Flask and starts the dashboard on http://localhost:5050. First setup requires internet. If the browser opens before Flask starts, refresh it.

## Interface Overview
The frontend (`index.html`) provides four focused operational views backed by the Flask API and C algorithmic engine, with a persistent Night/Day Mode switcher in the top-right navigation bar (defaulting to Night Mode):

- **Operations**: Interactive map-centric command centre featuring a 24-junction / 38-road city grid with building footprints, parks, emergency service stations, custom SVG vehicle markers (Ambulance, Fire Engine, Police Cruiser), emergency markers, smooth vehicle movement synced to simulation ticks, planned routes, road condition overlays (open, congested ×3, closed), hover tooltips, zoom/pan/fullscreen controls, compact KPI strip, simulation playback (`Load demo`, `Dispatch next`, `+1 min`, `Play`/`Pause`, `Reset`), emergency call creation, dispatch policy controls (`Severity first` vs `FIFO`, `Fastest arrival` vs `Shortest distance`), and an interactive Incident Queue.
- **Fleet**: Dedicated 9-unit fleet view showing vehicle icons, availability/status, home base, current location, destination, planned route, and live ETA. Selecting any unit row highlights it on the Operations map.
- **Analytics**: Policy comparison benchmark (`/compare`) with an SVG grouped bar chart and results table comparing `FIFO` vs `Severity` and `Distance` vs `Time` across five simultaneous medical calls, accompanied by policy/metric explanations and a toggleable **DSA State Inspector** showing the live C binary max-heap (tree and 1-indexed array) and active Dijkstra shortest-path routes.
- **Activity**: Filterable simulation event timeline (`history`) and full incident lifecycle audit table (created, assigned, wait, arrived, response time, unit, and status).

## Demonstration
Load demo on the Operations view. Inspect the priority heap root (`#2` Critical Medical precedes `#1` Low Medical) and dispatch twice. Select a road on a highlighted route, set it to **Closed** and click **Apply**, then advance `+1 min`. A unit finishes an entered road before recalculating at the junction. Use **Play** to advance the clock, **Resolve** on-scene incidents to watch units return to base, and open **Analytics** to run the live policy comparison.

## How it works
`index.html` sends commands to Flask (`app.py`). `app.py` validates commands and updates a copy of the simulation under a lock. It sends numeric road, vehicle and incident rows to `core/dispatch.c` through standard input. The executable returns heap order, chosen incident, chosen unit and junction path. Python commits successful actions and returns the snapshot. Restarting Flask resets the scenario.

The C priority heap compares severity and then arrival order. Insertion and removal cost $O(\log I)$. A temporary heap is built on each command. FIFO zeroes severity in the same comparator so arrival order governs selection. The graph stores two adjacency entries per road. Dijkstra scans for the next minimum vertex in $O(V^2 + E)$ time and uses $O(V + E)$ space including graph storage. A single search from the incident scores all compatible vehicles. An unreachable incident is deferred while other calls are considered. The road edit stack stores previous conditions until time advances.

## Team workflow
After extracting into your Git clone, review `git status` and commit source files. Each teammate should use a feature branch and run the launcher locally. Exclude `dispatch.exe` and `.venv` from commits.

## Scope
Single-session simulation with a fictional two-way network. Road congestion uses fixed multipliers. An on-scene unit returns to its base after resolution. Each comparison resolves calls immediately on arrival. Times are simulated minutes. Measurements do not establish real emergency-service performance.
