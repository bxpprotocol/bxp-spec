import sys
from pathlib import Path

import pytest

mqtt = pytest.importorskip("paho.mqtt.client")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_bridge_starts_with_the_installed_paho(monkeypatch):
    import mqtt_bridge

    calls = []
    monkeypatch.setattr(mqtt.Client, "connect", lambda self, *a, **k: calls.append(a))
    mqtt_bridge.BXPMQTTBridge("broker.example", "sensors/#", "http://localhost:5000",
                              offline_queue=False)
    assert calls == [("broker.example", 1883)]
