# Robot-Backend

FastAPI backend for our TurtleBot3 project (Teil C). It stores occupancy grid maps from the robot
(`odometry_baseline` or `slam_toolbox`) in SQLite and gives them to the viewer.
Runs on any computer with Python 3.11+, no ROS needed.

## How to start

```powershell
cd src\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then put your own API_KEY into .env
fastapi dev main.py
```

Open http://127.0.0.1:8000/docs. For writing endpoints put the API key into the `x-api-key` field.

If PowerShell doesn't let you activate the venv, run this once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

To reach the backend from the robot / another computer: `fastapi run main.py` (listens on all network interfaces, port 8000).

## Test data

On the first start the database (`maps.db`) gets two demo maps (the same room as SLAM map and as
baseline with drift). `POST /flush` (with key) resets to these demo maps.
To start completely fresh, stop the server and delete `maps.db`.

## Tests

```powershell
cd src\backend
pytest
```

## Endpoints

| Method | Path | What | Key needed |
|---|---|---|---|
| GET | `/health` | status, `{"status": "ok"}` | no |
| GET | `/maps` | all maps, **without** raster data | no |
| GET | `/maps/{id}` | one map with raster data | no |
| POST | `/maps` | save a new map, returns 201 + the new map's id | yes |
| DELETE | `/maps/{id}` | delete a map, returns 204 | yes |
| POST | `/flush` | reset to demo maps | yes |

The key goes into the header `X-API-Key`. Wrong or missing key: 401. Unknown id: 404. Invalid data: 422.

## Data format

Fields use camelCase. Times are UTC (ISO 8601 with `Z`). `data` is the raster row by row, starting at the
bottom-left cell, exactly like `nav_msgs/OccupancyGrid`: `-1` unknown, `0` free, `100` occupied
(values in between = probability). `data` must have exactly `width * height` values.

`name` is optional: without it the backend names the map `<source> <recordedAt>`.
An `id` in the request is ignored, the backend sets it.

### Example request: `POST /maps`

Header: `X-API-Key: <your key>`

```json
{
  "name": "Beispielkarte",
  "source": "odometry_baseline",
  "frame": "map",
  "recordedAt": "2026-12-03T10:00:00Z",
  "resolution": 0.05,
  "width": 4,
  "height": 3,
  "originX": -0.1,
  "originY": -0.075,
  "originYaw": 0.0,
  "data": [
    100, 100, 100, 100,
    100,   0,   0, 100,
     -1,  -1,  -1,  -1
  ]
}
```

### Example response: `201 Created`

```json
{
  "id": 4,
  "name": "Beispielkarte",
  "source": "odometry_baseline",
  "frame": "map",
  "createdAt": "2026-12-03T12:41:07Z",
  "recordedAt": "2026-12-03T10:00:00Z",
  "resolution": 0.05,
  "width": 4,
  "height": 3,
  "originX": -0.1,
  "originY": -0.075,
  "originYaw": 0.0
}
```

`GET /maps/{id}` returns the same plus `"data": [...]`. `GET /maps` returns a list of entries like the response above.

## Database

One table (ERM + RM in `docs/`):

`maps(id, name, created_at, recorded_at, source, frame, resolution, width, height, origin_x, origin_y, origin_yaw, data)`

`source` is `odometry_baseline` or `slam_toolbox`, `data` is stored as JSON.

`recorded_at` = when the robot took the snapshot (sent by `map_uploader`), `created_at` = when the backend saved it.

## Folders

```
src/backend/
  main.py       starts the app
  database.py   database connection, creates tables, loads demo maps
  security.py   API key check for the writing endpoints
  seed.py       generates the demo maps
  models/       database tables
  schemas/      request/response classes (like DTOs in C#)
  routers/      the endpoints (like controllers in C#)
  tests/        pytest tests
data/           example request (example_map.json)
docs/           ERM + RM diagram
```