import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app


def cliente():
    app.config["TESTING"] = True
    return app.test_client()


def test_saude():
    r = cliente().get("/saude")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_cpf_valido():
    r = cliente().post("/validar-cpf", json={"cpf": "529.982.247-25"})
    assert r.status_code == 200
    assert r.get_json() == {"valido": True}


def test_cpf_invalido():
    r = cliente().post("/validar-cpf", json={"cpf": "111.111.111-11"})
    assert r.status_code == 200
    assert r.get_json() == {"valido": False}


def test_sem_campo_cpf():
    r = cliente().post("/validar-cpf", json={})
    assert r.status_code == 400
    assert "erro" in r.get_json()


def test_cpf_tipo_errado():
    r = cliente().post("/validar-cpf", json={"cpf": 52998224725})
    assert r.status_code == 400


def test_corpo_invalido():
    r = cliente().post("/validar-cpf", data="nao-json",
                       content_type="application/json")
    assert r.status_code == 400


def test_rota_inexistente():
    r = cliente().get("/nada")
    assert r.status_code == 404
    assert "erro" in r.get_json()


def test_metodo_errado():
    r = cliente().get("/validar-cpf")
    assert r.status_code == 405


def test_lote_valido_e_invalido():
    r = cliente().post("/validar-cpfs",
                       json={"cpfs": ["529.982.247-25", "111.111.111-11"]})
    assert r.status_code == 200
    assert r.get_json()["resultados"] == [
        {"cpf": "529.982.247-25", "valido": True},
        {"cpf": "111.111.111-11", "valido": False},
    ]


def test_lote_item_tipo_errado_nao_quebra():
    r = cliente().post("/validar-cpfs", json={"cpfs": [123, None]})
    assert r.status_code == 200
    assert all(not item["valido"] for item in r.get_json()["resultados"])


def test_lote_vazio_ou_ausente():
    assert cliente().post("/validar-cpfs", json={"cpfs": []}).status_code == 400
    assert cliente().post("/validar-cpfs", json={}).status_code == 400


def test_lote_acima_do_limite():
    r = cliente().post("/validar-cpfs", json={"cpfs": ["52998224725"] * 101})
    assert r.status_code == 400
