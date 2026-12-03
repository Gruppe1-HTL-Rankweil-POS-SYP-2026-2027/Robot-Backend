KEY = {"X-API-Key": "test-key"}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_map(client, new_map):
    response = client.post("/maps", json=new_map, headers=KEY)
    assert response.status_code == 201
    assert response.json()["id"] > 0


def test_create_ignores_sent_id(client, new_map):
    first = client.post("/maps", json={**new_map, "id": 999}, headers=KEY).json()
    second = client.post("/maps", json={**new_map, "id": 999}, headers=KEY).json()
    assert first["id"] != 999
    assert first["id"] != second["id"]


def test_create_without_name_gets_one(client, new_map):
    del new_map["name"]
    response = client.post("/maps", json=new_map, headers=KEY)
    assert response.json()["name"] == "slam_toolbox 2026-12-03 10:00:00"


def test_list_is_empty_without_maps(client):
    response = client.get("/maps")
    assert response.status_code == 200
    assert response.json() == []


def test_list_has_no_raster(client, new_map):
    client.post("/maps", json=new_map, headers=KEY)
    maps = client.get("/maps").json()
    assert len(maps) == 1
    assert "data" not in maps[0]
    assert maps[0]["source"] == "slam_toolbox"


def test_get_map_returns_same_data(client, new_map):
    map_id = client.post("/maps", json=new_map, headers=KEY).json()["id"]
    response = client.get(f"/maps/{map_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["data"] == new_map["data"]
    assert body["originX"] == new_map["originX"]
    assert body["recordedAt"] == "2026-12-03T10:00:00Z"
    for field in ["id", "name", "createdAt", "source", "frame", "resolution", "width", "height", "originY", "originYaw"]:
        assert field in body


def test_delete_map(client, new_map):
    map_id = client.post("/maps", json=new_map, headers=KEY).json()["id"]
    assert client.delete(f"/maps/{map_id}", headers=KEY).status_code == 204
    assert client.get(f"/maps/{map_id}").status_code == 404
    assert client.get("/maps").json() == []


def test_unknown_id_is_404(client):
    assert client.get("/maps/12345").status_code == 404
    assert client.delete("/maps/12345", headers=KEY).status_code == 404


def test_write_without_key_is_401(client, new_map):
    assert client.post("/maps", json=new_map).status_code == 401
    assert client.post("/maps", json=new_map, headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.get("/maps").json() == []  # nothing was saved


def test_delete_without_key_is_401(client, new_map):
    map_id = client.post("/maps", json=new_map, headers=KEY).json()["id"]
    assert client.delete(f"/maps/{map_id}").status_code == 401
    assert client.get(f"/maps/{map_id}").status_code == 200


def test_missing_field_is_422(client, new_map):
    del new_map["width"]
    assert client.post("/maps", json=new_map, headers=KEY).status_code == 422


def test_wrong_type_is_422(client, new_map):
    new_map["width"] = "three"
    assert client.post("/maps", json=new_map, headers=KEY).status_code == 422


def test_wrong_cell_count_is_422(client, new_map):
    new_map["data"] = [0, 0, 0]
    assert client.post("/maps", json=new_map, headers=KEY).status_code == 422


def test_cell_value_out_of_range_is_422(client, new_map):
    new_map["data"] = [-1, 0, 100, 0, 0, 101]
    assert client.post("/maps", json=new_map, headers=KEY).status_code == 422


def test_unknown_source_is_422(client, new_map):
    new_map["source"] = "magic"
    assert client.post("/maps", json=new_map, headers=KEY).status_code == 422
    assert client.get("/maps").json() == []

def test_flush_loads_demo_maps(client):
    response = client.post("/flush", headers=KEY)
    assert response.status_code == 200
    names = [m["name"] for m in client.get("/maps").json()]
    assert "Klassenraum SLAM" in names and "Klassenraum Baseline" in names

def test_viewer_is_allowed_to_read(client):
    response = client.get("/maps", headers={"Origin": "http://localhost:5173"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"