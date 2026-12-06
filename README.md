# RescueIQ
Educational dispatch simulation for two students, running locally on Windows.

## Start
Install Python 3 and GCC (MSYS2 UCRT64). Open the project directory and run start.cmd. The launcher builds the C engine, creates a virtual environment, installs Flask and starts the dashboard on http://localhost:5050. First setup requires internet. If the browser opens before Flask starts, refresh it.

## Demonstration
Load demo. Read the heap root and dispatch twice. The critical medical call precedes the older low-severity call. Select a road on a highlighted route, close it, then advance one minute. A unit finishes an entered road before recalculating at the junction. Use Play to advance the clock. Resolve on-scene incidents and watch units return. Run the policy comparison to replay the same five calls under four allocation and scheduling combinations. Compare critical wait with overall arrival time.

## How it works
index.html sends commands to Flask. app.py validates commands and updates a copy of the simulation under a lock. It sends numeric road, vehicle and incident rows to core/dispatch.c through standard input. The executable returns heap order, chosen incident, chosen unit and junction path. Python commits successful actions and returns the snapshot. Restarting Flask resets the scenario.

The C priority heap compares severity and then arrival order. Insertion and removal cost O(log I). A temporary heap is built on each command. FIFO uses arrival order in the same comparator. The graph stores two adjacency entries per road. Dijkstra scans for the next minimum vertex in O(V² + E) time and uses O(V + E) space including graph storage. A single search from the incident scores all compatible vehicles. An unreachable incident is deferred while other calls are considered. The road edit stack stores previous conditions until time advances.

## Team workflow
After extracting into your Git clone, review git status and commit source files. Each teammate should use a feature branch and run the launcher locally. Exclude dispatch.exe and .venv from commits.

## Scope
Single-session simulation with a fictional two-way network. Road congestion uses fixed multipliers. An on-scene unit returns to its base after resolution. Each comparison resolves calls immediately on arrival. Times are simulated minutes. Measurements do not establish real emergency-service performance.
