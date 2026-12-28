import json

from aitalign.control import SimGimbal


def test_sim_gimbal_protocol_and_soft_limits():
    g = SimGimbal()
    assert g.handle({"cmd": "home"})["homed"] is True
    g.handle({"cmd": "move", "pan_deg": 100, "tilt_deg": -100})
    for _ in range(200):
        g.step()
    status = g.handle({"cmd": "status"})
    assert status["pan_deg"] == 45.0
    assert status["tilt_deg"] == -30.0
    g.handle({"cmd": "estop"})
    assert g.handle({"cmd": "move", "pan_deg": 0})["ok"] is False
    assert json.loads(g.handle_json('{"cmd":"status"}'))["estop"] is True
