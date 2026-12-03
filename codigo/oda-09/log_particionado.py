"""Log particionado em memória, com o mesmo modelo de um tópico do Kafka.

Um tópico tem N partições. Cada partição é uma lista que só cresce, e a
posição de um registro na lista é o offset dele. O produtor escolhe a
partição pela chave: chaves iguais caem sempre na mesma partição. Este modelo
usa o crc32 da chave, o mesmo cálculo padrão do cliente librdkafka usado na
ODA 10. O cliente Java do Kafka usa o hash murmur2 e pode escolher outra
partição para a mesma chave.

Ler não apaga nada. Cada grupo de consumidores guarda, por partição, o offset
do próximo registro a ler, e esse valor só avança quando o consumidor confirma
(commit). Grupos diferentes leem o tópico inteiro, cada um no próprio ritmo.
"""

import zlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Registro:
    particao: int
    offset: int
    chave: str
    valor: dict


class Topico:
    def __init__(self, nome, particoes):
        self.nome = nome
        self.particoes = [[] for _ in range(particoes)]
        self.confirmados = {}  # (grupo, particao) -> offset do próximo registro a ler

    def particao_da_chave(self, chave):
        return zlib.crc32(chave.encode("utf-8")) % len(self.particoes)

    def publicar(self, chave, valor):
        particao = self.particao_da_chave(chave)
        registro = Registro(particao, len(self.particoes[particao]), chave, valor)
        self.particoes[particao].append(registro)
        return registro

    def ler(self, grupo, particao):
        """Devolve os registros da partição a partir do último offset confirmado pelo grupo."""
        inicio = self.confirmados.get((grupo, particao), 0)
        return self.particoes[particao][inicio:]

    def confirmar(self, grupo, registro):
        """Commit: o grupo declara que processou o registro e não quer recebê-lo de novo."""
        self.confirmados[(grupo, registro.particao)] = registro.offset + 1

    def atraso(self, grupo):
        """Lag do grupo: registros gravados que o grupo ainda não confirmou, somados nas partições."""
        return sum(len(p) - self.confirmados.get((grupo, i), 0) for i, p in enumerate(self.particoes))


def dividir_particoes(particoes, membros):
    """Atribuição em faixas: cada partição vai para exatamente um membro do grupo."""
    divisao = {m: [] for m in membros}
    for i in range(particoes):
        divisao[membros[i * len(membros) // particoes]].append(i)
    return divisao
