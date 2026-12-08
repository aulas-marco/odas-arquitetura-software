# Preparação do Docker (opcional, para as ODAs 08, 10 e 13)

Esta página descreve a instalação do Docker, um programa que executa aplicações em contêineres. Um contêiner é um ambiente isolado que reúne uma aplicação e tudo de que ela depende para funcionar da mesma forma em qualquer computador. As ODAs 08 e 10 usam os serviços em contêineres descritos na tabela abaixo.

| ODA | Serviço | Função |
| --- | --- | --- |
| 08 | Kong | Recebe as requisições na borda do sistema |
| 08 | OTel Collector | Coleta os dados de rastreamento gerados pelos serviços |
| 08 | Jaeger | Exibe os rastros coletados numa página web |
| 10 | Apache Kafka | Grava os eventos nas partições dos tópicos e os entrega aos grupos de consumidores |
| 10 | Cliente | Executa o script de verificação com a biblioteca do Kafka já instalada |
| 13 | Nó do kind | Executa um cluster Kubernetes inteiro dentro de um contêiner |
| 13 | hospital-api | API de elegibilidade empacotada na imagem `hospital-api:1.0.0` e executada pelo cluster |

## Por que a instalação é opcional

Os terminais simulados das ODAs 08, 10 e 13 contêm a saída gravada de uma execução real. Um aluno sem Docker percorre o laboratório inteiro com essa saída emulada. Um aluno com Docker executa os comandos de verdade e compara o resultado com o que a ODA mostra. Os dois caminhos cobrem os mesmos objetivos de aprendizagem, embora só o segundo inclua a experiência de operar os serviços.

A instalação ocupa alguns gigabytes de disco e exige pelo menos 4 GB de memória livre para os contêineres. Computadores com recursos limitados ou com restrições de instalação impostas pela empresa ou pela instituição podem seguir pelo caminho emulado sem prejuízo.

## 1. Instalar o Docker

=== "Windows"

    O Docker Desktop no Windows usa o *Windows Subsystem for Linux* 2, abreviado como WSL 2, um recurso do sistema que executa um núcleo Linux dentro do Windows. A [documentação oficial](https://docs.docker.com/desktop/setup/install/windows-install/) exige Windows 10 versão 22H2 ou Windows 11. Ela também exige processador de 64 bits com virtualização habilitada na BIOS e pelo menos 4 GB de memória.

    No PowerShell aberto como administrador, o comando abaixo instala o WSL 2 com a distribuição padrão. Depois dele, o computador precisa ser reiniciado.

    ```powershell
    wsl --install
    ```

    O instalador do Docker Desktop está em [docs.docker.com/desktop/setup/install/windows-install](https://docs.docker.com/desktop/setup/install/windows-install/). Na instalação, a opção "Use WSL 2 instead of Hyper-V" deve permanecer marcada. Depois de instalado, o Docker Desktop precisa ser aberto uma vez e mantido em execução enquanto os comandos forem usados.

=== "macOS"

    A forma mais simples é o Docker Desktop. O instalador para processadores Apple ou Intel está em [docs.docker.com/desktop/setup/install/mac-install](https://docs.docker.com/desktop/setup/install/mac-install/). Depois de arrastar o aplicativo para a pasta Aplicativos, ele precisa ser aberto uma vez para concluir a configuração.

    A alternativa sem interface gráfica é o [Colima](https://github.com/abiosoft/colima), que executa o Docker numa máquina virtual leve. Ela exige o gerenciador de pacotes Homebrew e se instala pelos comandos abaixo.

    ```bash
    brew install colima docker docker-compose
    colima start
    ```

    O comando `colima start` precisa ser repetido após cada reinicialização do computador. O Colima e o Docker Desktop não devem ficar ativos ao mesmo tempo porque disputam o mesmo canal de comunicação com o cliente `docker`.

=== "Linux"

    No Linux, o Docker Engine é instalado pelo repositório oficial do Docker, que fornece versões mais recentes que as dos repositórios padrão das distribuições. O roteiro de cada distribuição está em [docs.docker.com/engine/install](https://docs.docker.com/engine/install/). Em Ubuntu, a página [docs.docker.com/engine/install/ubuntu](https://docs.docker.com/engine/install/ubuntu/) descreve a configuração do repositório e a instalação dos pacotes `docker-ce`, `docker-ce-cli` e `containerd.io`. Ela inclui também os plugins `docker-buildx-plugin` e `docker-compose-plugin`, sendo este último o que fornece o comando `docker compose`.

    Para executar o `docker` sem `sudo`, o usuário precisa entrar no grupo `docker`. A sessão precisa ser encerrada e aberta de novo para a mudança valer.

    ```bash
    sudo usermod -aG docker $USER
    ```

    Os passos pós-instalação estão em [docs.docker.com/engine/install/linux-postinstall](https://docs.docker.com/engine/install/linux-postinstall/).

## 2. Conferir a instalação

Os três comandos abaixo verificam o cliente, o plugin Compose e o serviço em segundo plano do Docker, chamado de *daemon*.

```bash
docker --version
docker compose version
docker run --rm hello-world
```

Os dois primeiros exibem as versões instaladas, como `Docker version 29.5.2`, sendo que qualquer versão recente atende ao laboratório. O terceiro baixa uma imagem mínima, executa o contêiner e imprime uma mensagem iniciada por `Hello from Docker!`, o que comprova que o cliente alcança o *daemon* e que o computador consegue baixar imagens.

## 3. Baixar as imagens antes da aula

Uma imagem é o pacote que contém os arquivos de um serviço. O Docker precisa baixá-la antes da primeira execução. As imagens de cada ODA somam algumas centenas de megabytes, volume que não cabe nos 12 minutos reservados ao laboratório em redes compartilhadas. Por isso o download deve ser feito antes da aula com os comandos abaixo, executados na raiz do repositório clonado conforme a [preparação do ambiente](index.md).

```bash
# ODA 08
docker compose -f codigo/oda-08/compose.yml pull
# ODA 10: baixa o Kafka e constrói a imagem do cliente
docker compose -f codigo/oda-10/compose.yml pull kafka
docker compose -f codigo/oda-10/compose.yml --profile cliente build
# ODA 13: constrói a imagem da API de elegibilidade
docker build -t hospital-api:1.0.0 codigo/oda-13
```

A ODA 13 usa ainda o kind e o kubectl, dois executáveis instalados fora do Docker. A [seção Instalação da oficina do Módulo 6](https://marco-mendes.github.io/arquitetura-software/modulo-6-nuvem/oficina-de-ferramentas/#instalacao) traz os comandos para Windows, macOS e Linux. A primeira criação de um cluster com o kind baixa a imagem do nó, com algumas centenas de megabytes, por isso convém rodar `kind create cluster --name teste` e `kind delete cluster --name teste` antes da aula.

O comando `pull` termina quando todas as imagens aparecem como `Pulled`, e o `build` termina com a linha `Built` da imagem do cliente. Os comandos podem ser repetidos a qualquer momento porque só baixam o que mudou.

## 4. Portas usadas pelos serviços

Uma porta é o número que identifica o ponto de entrada de um serviço no computador, sendo que dois programas não podem usar a mesma porta ao mesmo tempo. As ODAs 08 e 13 usam as portas da tabela abaixo. A ODA 10 não publica portas no computador, porque o cliente alcança o Kafka pela rede interna do Compose.

| Porta | Serviço | Para que serve na ODA |
| --- | --- | --- |
| 18000 | Kong | Recebe as requisições do laboratório na borda do sistema |
| 16686 | Jaeger | Exibe os rastros no navegador, em `http://localhost:16686` |
| 18080 | Cluster kind da ODA 13 | Leva as chamadas de `http://127.0.0.1:18080` ao Service `hospital-api` |

Quando uma delas estiver ocupada, o Docker informa o erro `port is already allocated` ou `address already in use` ao subir os serviços. O programa que ocupa a porta pode ser identificado com os comandos abaixo e encerrado pelo seu gerenciador de tarefas ou serviços.

```bash
# macOS e Linux
lsof -i :18000
```

```powershell
# Windows (PowerShell)
Get-NetTCPConnection -LocalPort 18000
```

## Problemas comuns

| Sintoma | Causa provável | Correção |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` ou `error during connect` | O *daemon* está parado: o Docker Desktop não foi aberto ou o Colima não foi iniciado | Abrir o Docker Desktop e esperar o ícone indicar execução, ou executar `colima start`. No Linux, executar `sudo systemctl start docker` |
| O Docker Desktop informa que o WSL 2 está desatualizado ou ausente | O núcleo do WSL instalado no Windows é anterior ao exigido | Executar `wsl --update` no PowerShell como administrador, reiniciar o computador e abrir o Docker Desktop de novo |
| `port is already allocated` ou `address already in use` | Outro programa usa a porta 18000 ou 16686 | Identificar o programa com o comando da seção anterior e encerrá-lo, ou parar contêineres antigos com `docker ps` seguido de `docker stop` |
| Contêineres encerrados sozinhos ou lentidão extrema | O Docker recebeu pouca memória | No Docker Desktop, aumentar a memória em Settings › Resources para pelo menos 4 GB. No Colima, executar `colima stop` e depois `colima start --memory 4` |
| `permission denied while trying to connect to the Docker daemon socket` no Linux | O usuário não pertence ao grupo `docker` | Executar `sudo usermod -aG docker $USER` e abrir uma nova sessão |
