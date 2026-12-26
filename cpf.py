"""Validação de CPF: formato e dígitos verificadores.

Não consulta a Receita Federal — apenas confere se o número é
matematicamente válido.
"""


def limpar(cpf: str) -> str:
    """Remove pontos, traço e espaços das bordas."""
    return cpf.strip().replace(".", "").replace("-", "")


def cpf_ok(cpf: str) -> bool:
    """Retorna True se o CPF tiver formato e dígitos verificadores válidos."""
    if not isinstance(cpf, str):
        return False

    cpf = limpar(cpf)

    if len(cpf) != 11 or not cpf.isdigit():
        return False

    digitos = [int(c) for c in cpf]

    # Sequências repetidas (111.111.111-11 etc.) passam na conta,
    # mas não são CPFs reais.
    if len(set(digitos)) == 1:
        return False

    for i in range(9, 11):
        soma = sum(digitos[j] * (i + 1 - j) for j in range(i))
        resto = (soma * 10) % 11
        if resto == 10:
            resto = 0
        if resto != digitos[i]:
            return False

    return True
