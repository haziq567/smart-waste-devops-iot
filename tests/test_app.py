import os
import tempfile
import app as waste_app


def setup_test_db():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    waste_app.DB_PATH = path
    waste_app.init_db()
    return path


def test_latest_endpoint_no_data():
    db_path = setup_test_db()
    client = waste_app.app.test_client()
    resp = client.get("/api/latest")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "NO DATA"
    os.remove(db_path)


def test_full_bin_alert_logic():
    db_path = setup_test_db()
    record = waste_app.save_reading(85.0)
    assert record["status"] == "FULL BIN ALERT"
    client = waste_app.app.test_client()
    resp = client.get("/api/latest")
    assert resp.status_code == 200
    assert resp.get_json()["fill_level"] == 85.0
    os.remove(db_path)
