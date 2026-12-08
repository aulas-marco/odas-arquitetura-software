# ODA 13 · Docker e Kubernetes com kind

Arquivos da oficina do Módulo 6: a API mínima de elegibilidade, o `Dockerfile` da imagem `hospital-api:1.0.0`, a configuração do cluster kind `hospital-local` e os cinco manifestos do namespace `hospital`.

O Laboratório da ODA 13 traz os comandos na ordem de execução. Quem não tem Docker acompanha a saída emulada, que vem dos arquivos de `capturas/`.

Para gravar as capturas de novo, com Docker em execução e `kind` e `kubectl` no PATH:

```bash
./capturar.sh
```

O script recusa rodar se o cluster `hospital-local` já existir e remove o cluster no fim.
