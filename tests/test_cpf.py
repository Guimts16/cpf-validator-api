import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cpf import cpf_ok, limpar


def test_cpf_valido_formatado():
    assert cpf_ok("529.982.247-25") is True


def test_cpf_valido_sem_formatacao():
    assert cpf_ok("52998224725") is True


def test_cpf_valido_com_espacos():
    assert cpf_ok("  529.982.247-25  ") is True


def test_digito_verificador_errado():
    assert cpf_ok("529.982.247-24") is False


def test_sequencia_repetida():
    assert cpf_ok("111.111.111-11") is False
    assert cpf_ok("00000000000") is False


def test_tamanho_errado():
    assert cpf_ok("529.982.247-2") is False
    assert cpf_ok("529982247255") is False
    assert cpf_ok("") is False


def test_caracteres_invalidos():
    assert cpf_ok("529.982.247-2a") is False
    assert cpf_ok("abcdefghijk") is False


def test_tipo_errado():
    assert cpf_ok(52998224725) is False
    assert cpf_ok(None) is False


def test_limpar():
    assert limpar(" 529.982.247-25 ") == "52998224725"
