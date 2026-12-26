import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from limite import Limitador


def test_dentro_do_limite():
    lim = Limitador(maximo=3, janela_segundos=60)
    assert lim.permitido("1.1.1.1", agora=0) is True
    assert lim.permitido("1.1.1.1", agora=1) is True
    assert lim.permitido("1.1.1.1", agora=2) is True


def test_acima_do_limite_bloqueia():
    lim = Limitador(maximo=2, janela_segundos=60)
    lim.permitido("1.1.1.1", agora=0)
    lim.permitido("1.1.1.1", agora=1)
    assert lim.permitido("1.1.1.1", agora=2) is False


def test_ips_independentes():
    lim = Limitador(maximo=1, janela_segundos=60)
    assert lim.permitido("1.1.1.1", agora=0) is True
    assert lim.permitido("2.2.2.2", agora=0) is True
    assert lim.permitido("1.1.1.1", agora=1) is False


def test_janela_expira():
    lim = Limitador(maximo=1, janela_segundos=60)
    assert lim.permitido("1.1.1.1", agora=0) is True
    assert lim.permitido("1.1.1.1", agora=59) is False
    assert lim.permitido("1.1.1.1", agora=61) is True
