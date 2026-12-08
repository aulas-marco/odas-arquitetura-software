"""Alô mundo da nuvem no caso hospitalar: um laudo guardado num serviço de objetos.

Resultados guarda o laudo do exame E-101 num bucket do S3 e lê o arquivo de volta.
Não existe servidor de arquivos para instalar, atualizar ou monitorar: a equipe
chama uma API, e o provedor responde pelo disco, pela réplica e pela durabilidade.
A configuração de acesso continua com a equipe: é a responsabilidade compartilhada.
O programa usa o Moto, que simula a API do S3 dentro do processo.
"""

from urllib.parse import urlparse, parse_qs

import boto3
from botocore.config import Config
from moto import mock_aws

import ambiente

BUCKET = "hospital-laudos"
CHAVE = "laudos/E-101.txt"


@mock_aws
def main():
    ambiente.preparar()
    s3 = boto3.client("s3", config=Config(signature_version="s3v4"))

    print("1. Resultados cria o bucket e guarda o laudo")
    s3.create_bucket(Bucket=BUCKET)
    s3.put_object(Bucket=BUCKET, Key=CHAVE, Body="Exame E-101, paciente P-01: hemograma dentro da referência.",
                  ContentType="text/plain; charset=utf-8")
    print(f"   bucket {BUCKET}, objeto {CHAVE}")

    print("\n2. O laudo é lido pela mesma API")
    objeto = s3.get_object(Bucket=BUCKET, Key=CHAVE)
    print(f"   conteúdo: {objeto['Body'].read().decode('utf-8')}")
    print(f"   tamanho: {objeto['ContentLength']} bytes")

    print("\n3. A equipe declara que o bucket não aceita acesso público")
    s3.put_public_access_block(Bucket=BUCKET, PublicAccessBlockConfiguration={
        "BlockPublicAcls": True, "IgnorePublicAcls": True, "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    publico = s3.get_public_access_block(Bucket=BUCKET)["PublicAccessBlockConfiguration"]
    print(f"   quatro bloqueios de acesso público ativos: {all(publico.values())}")

    print("\n4. O paciente recebe um link temporário, e não o bucket")
    link = s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": CHAVE}, ExpiresIn=300)
    partes = urlparse(link)
    print(f"   endereço do link: {partes.netloc}{partes.path}")
    print(f"   validade do link: {parse_qs(partes.query)['X-Amz-Expires'][0]} segundos")


if __name__ == "__main__":
    main()
