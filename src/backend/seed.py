# MIT KI GENERIERT UM DIE KARTEN ZU GENERIEREN FÜR DEMO

from datetime import datetime

from models.map import DBMap, MapSource, now

UNKNOWN, FREE, OCCUPIED = -1, 0, 100


def room(width: int, height: int) -> list[int]:
    data = []
    for y in range(height):
        for x in range(width):
            if x == 0 or y == 0 or x == width - 1 or y == height - 1:
                data.append(UNKNOWN)
            elif x == 1 or y == 1 or x == width - 2 or y == height - 2:
                data.append(OCCUPIED)
            else:
                data.append(FREE)
    return data


def room_with_drift(width: int, height: int) -> list[int]:
    data = room(width, height)
    for y in range(height // 2, height - 2):
        data[y * width + width - 5] = OCCUPIED
    return data


def demo_map(name: str, source: MapSource, recorded_at: datetime, data: list[int]) -> DBMap:
    return DBMap(
        name=name, source=source, frame="map", recorded_at=recorded_at, created_at=now(),
        resolution=0.05, width=40, height=30, origin_x=-1.0, origin_y=-0.75, origin_yaw=0.0, data=data,
    )


def demo_maps() -> list[DBMap]:
    return [
        demo_map("Klassenraum SLAM", MapSource.SLAM_TOOLBOX, datetime(2026, 12, 3, 10, 15), room(40, 30)),
        demo_map("Klassenraum Baseline", MapSource.ODOMETRY_BASELINE, datetime(2026, 12, 3, 10, 5), room_with_drift(40, 30)),
    ]