import os, tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"

from fastapi.testclient import TestClient

from app.main import app
from app.seed import run


def test_order_lifecycle():
    run(); run()  # idempotent
    api = TestClient(app)

    def login(n):
        r = api.post("/api/v1/auth/login", json={"phone": f"+99890000000{n}", "password": "Demo1234!"})
        return {"Authorization": f"Bearer {r.json()['token']}"}

    customer, partner, courier = login(1), login(2), login(3)
    body = dict(restaurant_id=1, address="Zomin, 1-uy", lat=39.97, lon=68.40, lines=[{"item_id": 1, "qty": 2}])
    preview = api.post("/api/v1/quote", json=body, headers=customer).json()
    res = api.post("/api/v1/orders", json=body, headers=customer)
    assert res.status_code == 201, res.text
    o = res.json()
    p = o["pricing"]
    assert p == preview
    assert p["food"] == 70000 and p["food_service_fee"] == 700
    assert p["total"] == p["food"] + p["food_service_fee"] + p["delivery"] + p["courier_service_fee"]
    assert api.get("/api/v1/orders", headers=courier).json() == []

    def move(who, to, version):
        return api.post(f"/api/v1/orders/{o['id']}/transition", json={"to": to, "version": version}, headers=who)

    assert move(customer, "DELIVERED", 1).status_code == 409
    steps = [(partner, "ACCEPTED"), (partner, "PREPARING"), (partner, "READY_FOR_PICKUP"),
             (courier, "COURIER_ASSIGNED"), (courier, "PICKED_UP"), (courier, "ON_THE_WAY"), (courier, "DELIVERED")]
    for v, (who, to) in enumerate(steps, 1):
        if to == "COURIER_ASSIGNED":
            assert "address" not in api.get("/api/v1/orders", headers=courier).json()[0]
        res = move(who, to, v)
        assert res.status_code == 200, res.text
    assert res.json()["payment_status"] == "NOT_CONFIGURED"
    assert move(courier, "DELIVERED", 1).json()["error"]["code"] == "STALE_VERSION"
