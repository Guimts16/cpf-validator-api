"""Rate limiting simples por IP, em memória.

Protege a API contra abuso (força bruta / varredura de CPFs):
cada IP pode fazer no máximo `maximo` requisições por janela
de `janela_segundos`. Acima disso, a API responde 429.

Limitação conhecida: o estado fica na memória do processo, então
não é compartilhado entre várias instâncias. Para produção com
múltiplos workers, o próximo passo seria Redis.
"""

import time
from collections import defaultdict, deque


class Limitador:
    def __init__(self, maximo: int = 60, janela_segundos: int = 60):
        self.maximo = maximo
        self.janela = janela_segundos
        self._historico = defaultdict(deque)

    def permitido(self, chave: str, agora: float | None = None) -> bool:
        """Registra a tentativa e diz se ela está dentro do limite."""
        agora = time.monotonic() if agora is None else agora
        fila = self._historico[chave]

        # Descarta registros fora da janela.
        while fila and fila[0] <= agora - self.janela:
            fila.popleft()

        if len(fila) >= self.maximo:
            return False

        fila.append(agora)
        return True
