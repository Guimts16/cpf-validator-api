from flask import Flask, request

from cpf import cpf_ok

app = Flask(__name__)


def erro(mensagem: str, status: int):
    """Resposta de erro padronizada da API."""
    return {"erro": mensagem}, status


@app.get("/saude")
def saude():
    """Health check: confirma que a API está no ar."""
    return {"status": "ok"}


@app.post("/validar-cpf")
def validar_cpf():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return erro("Envie um JSON válido no corpo da requisição.", 400)

    if "cpf" not in dados:
        return erro("Campo 'cpf' é obrigatório.", 400)

    if not isinstance(dados["cpf"], str):
        return erro("Campo 'cpf' deve ser texto.", 400)

    return {"valido": cpf_ok(dados["cpf"])}


@app.errorhandler(404)
def nao_encontrado(_e):
    return erro("Rota não encontrada.", 404)


@app.errorhandler(405)
def metodo_nao_permitido(_e):
    return erro("Método não permitido para esta rota.", 405)
