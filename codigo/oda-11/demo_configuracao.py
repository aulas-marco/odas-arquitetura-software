"""Configuração e segredo fora do código: o fator 3 dos doze fatores com serviços gerenciados.

A operação publica a configuração da API de elegibilidade no Parameter Store (SSM)
e a credencial da operadora de saúde no Secrets Manager, uma vez para cada ambiente.
O mesmo código lê o prefixo do ambiente em que roda e nunca guarda o segredo no repositório.
O programa usa o Moto, que simula as duas APIs dentro do processo.
"""

import json

import boto3
from moto import mock_aws

import ambiente


def publicar_ambientes(ssm, segredos):
    """Feito pela operação, fora do código da aplicação."""
    for amb, prazo, url in (("homologacao", "2000", "https://operadora.exemplo/sandbox"),
                            ("producao", "800", "https://operadora.exemplo/api")):
        ssm.put_parameter(Name=f"/hospital/{amb}/elegibilidade/prazo_ms", Value=prazo, Type="String")
        ssm.put_parameter(Name=f"/hospital/{amb}/elegibilidade/url_operadora", Value=url, Type="String")
        segredos.create_secret(Name=f"hospital/{amb}/operadora",
                               SecretString=json.dumps({"cliente": f"hospital-{amb}", "chave": f"chave-falsa-{amb}"}))


def carregar_configuracao(ssm, segredos, amb):
    """Feito pela aplicação na partida: o código só conhece o nome do ambiente."""
    parametros = ssm.get_parameters_by_path(Path=f"/hospital/{amb}/elegibilidade/")["Parameters"]
    config = {p["Name"].rsplit("/", 1)[1]: p["Value"] for p in parametros}
    credencial = json.loads(segredos.get_secret_value(SecretId=f"hospital/{amb}/operadora")["SecretString"])
    return config, credencial


@mock_aws
def main():
    ambiente.preparar()
    ssm, segredos = boto3.client("ssm"), boto3.client("secretsmanager")
    publicar_ambientes(ssm, segredos)

    for numero, amb in enumerate(("homologacao", "producao"), start=1):
        config, credencial = carregar_configuracao(ssm, segredos, amb)
        print(f"{numero}. Mesmo código, ambiente {amb}")
        print(f"   prazo_ms       {config['prazo_ms']}")
        print(f"   url_operadora  {config['url_operadora']}")
        print(f"   cliente        {credencial['cliente']}")
        print(f"   chave          {'*' * 8} (lida do Secrets Manager, nunca impressa)\n")

    print("3. A operação troca a credencial de produção sem nova versão do código")
    segredos.put_secret_value(SecretId="hospital/producao/operadora",
                              SecretString=json.dumps({"cliente": "hospital-producao", "chave": "chave-falsa-nova"}))
    versoes = segredos.list_secret_version_ids(SecretId="hospital/producao/operadora")["Versions"]
    _, credencial = carregar_configuracao(ssm, segredos, "producao")
    print(f"   versões guardadas do segredo: {len(versoes)}")
    print(f"   a próxima partida lê a chave nova: {credencial['chave'] == 'chave-falsa-nova'}")


if __name__ == "__main__":
    main()
