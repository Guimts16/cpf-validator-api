from flask import Flask, request

from cpf import cpf_ok
from limite import Limitador

app = Flask(__name__)

# 60 requisições por minuto por IP nas rotas de validação.
limitador = Limitador(maximo=60, janela_segundos=60)


def erro(mensagem: str, status: int):
    """Resposta de erro padronizada da API."""
    return {"erro": mensagem}, status


@app.get("/saude")
def saude():
    """Health check: confirma que a API está no ar."""
    return {"status": "ok"}


@app.post("/validar-cpf")
def validar_cpf():
    if not limitador.permitido(request.remote_addr or "desconhecido"):
        return erro("Muitas requisições. Tente novamente em instantes.", 429)

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return erro("Envie um JSON válido no corpo da requisição.", 400)

    if "cpf" not in dados:
        return erro("Campo 'cpf' é obrigatório.", 400)

    if not isinstance(dados["cpf"], str):
        return erro("Campo 'cpf' deve ser texto.", 400)

    return {"valido": cpf_ok(dados["cpf"])}


LIMITE_LOTE = 100


@app.post("/validar-cpfs")
def validar_cpfs():
    """Valida uma lista de CPFs de uma vez (máximo de 100 por chamada)."""
    if not limitador.permitido(request.remote_addr or "desconhecido"):
        return erro("Muitas requisições. Tente novamente em instantes.", 429)

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return erro("Envie um JSON válido no corpo da requisição.", 400)

    cpfs = dados.get("cpfs")

    if not isinstance(cpfs, list) or not cpfs:
        return erro("Campo 'cpfs' deve ser uma lista não vazia.", 400)

    if len(cpfs) > LIMITE_LOTE:
        return erro(f"Máximo de {LIMITE_LOTE} CPFs por requisição.", 400)

    resultados = [
        {"cpf": cpf, "valido": cpf_ok(cpf) if isinstance(cpf, str) else False}
        for cpf in cpfs
    ]
    return {"resultados": resultados}


@app.errorhandler(404)
def nao_encontrado(_e):
    return erro("Rota não encontrada.", 404)


@app.errorhandler(405)
def metodo_nao_permitido(_e):
    return erro("Método não permitido para esta rota.", 405)
