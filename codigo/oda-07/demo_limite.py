"""Mostra o limite de 3 chamadas por segundo, contado por consumidor.

O relógio é simulado: cinco chamadas caem no mesmo segundo sem esperar de
verdade. O portal-parceiro estoura a cota, o atendimento-presencial tem cota
própria, e no segundo seguinte a cota do portal volta.
"""

from cliente import GeradorSequencial, RelogioSimulado, chamar
from credenciais import CHAVES_API
from elegibilidade import ServidorElegibilidade
from gateway import Gateway

if __name__ == "__main__":
    relogio = RelogioSimulado(100.0)
    elegibilidade = ServidorElegibilidade().iniciar()
    gateway = Gateway(elegibilidade.url, relogio, GeradorSequencial(), limite_por_segundo=3).iniciar()
    chaves = {consumidor: chave for chave, consumidor in CHAVES_API.items()}

    def pedir(consumidor, rotulo):
        status, _, resposta = chamar(gateway.url, "/hospital/elegibilidades/B-001",
                                     {"apikey": chaves[consumidor]})
        espera = resposta["Retry-After"]
        extra = f"  Retry-After={espera} s" if espera else ""
        print(f"  {rotulo:<28} -> {status}{extra}")

    print("Limite de 3 chamadas por segundo por consumidor")
    print("segundo 100, portal-parceiro")
    for numero in range(1, 6):
        pedir("portal-parceiro", f"chamada {numero}")
    print("segundo 100, atendimento-presencial")
    pedir("atendimento-presencial", "chamada 1 (cota separada)")
    relogio.agora = 101.0
    print("segundo 101, portal-parceiro")
    pedir("portal-parceiro", "chamada 1 (cota renovada)")

    print(f"\nchamadas que chegaram a Elegibilidade: {elegibilidade.chamadas} de 7")
    gateway.parar()
    elegibilidade.parar()
