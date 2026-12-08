# Capturas da ODA 13

Saídas literais de uma execução real do Laboratório, gravadas pelo script `../capturar.sh`. O arquivo `ambiente.txt` registra a data e o sistema da execução.

| Arquivo | Comandos |
| --- | --- |
| `01-versoes.txt` | versões de Docker, kind e kubectl |
| `02-docker-build.txt` | `docker build` da imagem `hospital-api:1.0.0` |
| `03-docker-run.txt` | a imagem executada só com Docker, sem cluster |
| `04-kind-cluster.txt` | criação do cluster `hospital-local` e carga da imagem |
| `05-dry-run.txt` | validação dos manifestos com `--dry-run=client` |
| `06-apply.txt` | aplicação dos manifestos e rollout inicial |
| `07-service.txt` | chamadas pelo endereço local e EndpointSlice |
| `08-reconciliacao.txt` | um Pod apagado à mão e recriado pelo Deployment |
| `09-falha.txt` | atualização para uma imagem inexistente |
| `10-rollback.txt` | `rollout undo` e verificação de vitalidade |
| `11-limpeza.txt` | remoção do cluster |
