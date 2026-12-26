# VerifyCPF

API em Python com Flask para validar o formato e os dígitos verificadores de um CPF — individual ou em lote.

> A validação é matemática: confere formato e dígitos verificadores. Ela **não** consulta a existência ou a situação cadastral do CPF na Receita Federal.

## Estrutura

| Arquivo | Responsabilidade |
|---|---|
| `app.py` | Rotas HTTP, respostas de erro padronizadas |
| `cpf.py` | Regra de validação (pura, sem Flask) |
| `limite.py` | Rate limiting por IP |
| `tests/` | Testes automatizados com pytest |

A regra de validação fica separada do framework de propósito: dá para testar e reutilizar sem subir servidor.

## Instalação e execução

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
python -m flask --app app run
```

A API sobe em `http://127.0.0.1:5000`. O servidor embutido do Flask é para testes locais; em produção, use um servidor WSGI (ex.: gunicorn ou waitress).

## Endpoints

### `GET /saude`

Health check.

```json
{"status": "ok"}
```

### `POST /validar-cpf`

Corpo (`Content-Type: application/json`):

```json
{"cpf": "529.982.247-25"}
```

O CPF pode ir com ou sem pontos e traço. Resposta — HTTP 200:

```json
{"valido": true}
```

### `POST /validar-cpfs`

Validação em lote, até 100 CPFs por chamada:

```json
{"cpfs": ["529.982.247-25", "111.111.111-11"]}
```

```json
{
  "resultados": [
    {"cpf": "529.982.247-25", "valido": true},
    {"cpf": "111.111.111-11", "valido": false}
  ]
}
```

Itens que não são texto voltam como `"valido": false`, sem derrubar a requisição inteira.

### Erros

Toda resposta de erro segue o mesmo formato:

```json
{"erro": "Campo 'cpf' é obrigatório."}
```

| Status | Quando |
|---|---|
| 400 | JSON inválido, campo ausente ou tipo errado, lote vazio ou acima de 100 |
| 404 | Rota inexistente |
| 405 | Método não permitido na rota |
| 429 | Rate limit excedido |

## Segurança

- **Rate limiting:** 60 requisições por minuto por IP nas rotas de validação, para dificultar varredura/força bruta de CPFs. O estado fica em memória — com vários workers, o próximo passo seria Redis.
- **Limite de lote:** máximo de 100 itens por chamada, para uma requisição não virar trabalho infinito.
- **Entrada sempre validada no servidor:** tipo, presença e formato são conferidos antes da regra de negócio.

## Testes

```bash
python -m pytest tests/ -q
```

Cobrem a regra de validação (formatos, dígitos, sequências repetidas, tipos errados), as rotas (sucesso, erros 400/404/405, lote) e o rate limiting (limite, IPs independentes, expiração da janela).

## Exemplo rápido (PowerShell)

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/validar-cpf" `
    -Method Post `
    -ContentType "application/json" `
    -Body '{"cpf":"529.982.247-25"}'
```
