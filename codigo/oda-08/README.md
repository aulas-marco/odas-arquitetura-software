# ODA 08: borda de governança da Elegibilidade

Laboratório com Kong (DB-less), duas instâncias do serviço de Elegibilidade, OpenTelemetry Collector e Jaeger. Os dados ficam em memória e não há banco de dados.

## Subir

```bash
docker compose up -d --build
docker compose ps
```

Todos os serviços devem aparecer como `healthy`.

## Verificar

```bash
python verificar_borda.py
```

O script usa só a biblioteca padrão do Python e percorre sete verificações: autenticação, correlação, regra de negócio repassada, cota por consumidor, balanceamento, healthcheck passivo e rastro distribuído. Como a instância `b` é colocada em falha na verificação 6, derrube e suba o laboratório antes de executar o script de novo.

## Abrir o Jaeger

Acesse http://localhost:16686 e escolha os serviços `kong-gateway` e `elegibilidade`.

## Derrubar

```bash
docker compose down
```

## Portas do host

| Porta | Serviço |
| --- | --- |
| 18000 | Kong (proxy, rota `/hospital`) |
| 18102 | Elegibilidade `b`, rota administrativa `POST /falhar`, só para a demonstração |
| 16686 | Jaeger |

Se a porta 18000 estiver ocupada pela oficina do Módulo 4, derrube a oficina antes.

## Chaves didáticas

`chave-portal-parceiro` e `chave-atendimento-presencial`, enviadas no cabeçalho `apikey`. Não use fora da ODA.
