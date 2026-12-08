#!/usr/bin/env bash
# Grava em capturas/ as saídas reais do Laboratório da ODA 13, uma por arquivo.
# Uso, a partir de codigo/oda-13, com Docker em execução e kind e kubectl no PATH:
#     ./capturar.sh
# O script cria o cluster descartável hospital-local e o remove no fim.
# Ele recusa rodar se o cluster já existir, para não tocar em nada que não criou.
set -u
cd "$(dirname "$0")"
mkdir -p capturas

if kind get clusters 2>/dev/null | grep -qx hospital-local; then
  echo "O cluster hospital-local já existe. Remova-o com 'kind delete cluster --name hospital-local' e rode de novo."
  exit 1
fi

gravar() {  # gravar <arquivo> <comando...>: grava o comando e a saída, como no terminal
  local arquivo="capturas/$1"; shift
  { echo "\$ $*"; bash -c "$*" 2>&1; echo; } >> "$arquivo"
}

rm -f capturas/*.txt

gravar 01-versoes.txt "docker version --format 'Client {{.Client.Version}} / Server {{.Server.Version}}'"
gravar 01-versoes.txt "kind version"
gravar 01-versoes.txt "kubectl version --client"

gravar 02-docker-build.txt "docker build -t hospital-api:1.0.0 . --progress=plain 2>&1 | tail -n 15"
gravar 02-docker-build.txt "docker image ls hospital-api"

gravar 03-docker-run.txt "docker run --name api -d -p 8000:8000 hospital-api:1.0.0 >/dev/null && sleep 3 && docker ps --filter name=api --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'"
gravar 03-docker-run.txt "curl --silent http://localhost:8000/health/ready"
gravar 03-docker-run.txt "curl --silent http://localhost:8000/elegibilidades/REQ-001"
gravar 03-docker-run.txt "docker rm -f api"

gravar 04-kind-cluster.txt "kind create cluster --name hospital-local --config infra/kind/cluster.yaml"
gravar 04-kind-cluster.txt "kind load docker-image hospital-api:1.0.0 --name hospital-local"
gravar 04-kind-cluster.txt "kubectl config current-context"
gravar 04-kind-cluster.txt "kubectl get nodes"

gravar 05-dry-run.txt "kubectl apply --dry-run=client -f infra/k8s/namespace.yaml"
gravar 05-dry-run.txt "kubectl apply --dry-run=client -f infra/k8s/configmap.yaml -f infra/k8s/deployment.yaml -f infra/k8s/service.yaml -f infra/k8s/hpa.yaml"

gravar 06-apply.txt "kubectl apply -f infra/k8s/namespace.yaml"
gravar 06-apply.txt "kubectl apply -f infra/k8s/configmap.yaml -f infra/k8s/deployment.yaml -f infra/k8s/service.yaml -f infra/k8s/hpa.yaml"
gravar 06-apply.txt "kubectl rollout status deployment/hospital-api -n hospital"
gravar 06-apply.txt "kubectl get deployment,pods,service,hpa -n hospital"

gravar 07-service.txt "curl --fail --silent http://127.0.0.1:18080/health/ready"
gravar 07-service.txt "curl --fail --silent http://127.0.0.1:18080/elegibilidades/REQ-001"
gravar 07-service.txt "kubectl get endpointslice -n hospital -l kubernetes.io/service-name=hospital-api"

gravar 08-reconciliacao.txt "kubectl get pods -n hospital"
gravar 08-reconciliacao.txt "kubectl delete pod -n hospital \"\$(kubectl get pods -n hospital -l app=hospital-api -o jsonpath='{.items[0].metadata.name}')\""
gravar 08-reconciliacao.txt "kubectl get pods -n hospital"
gravar 08-reconciliacao.txt "sleep 10 && kubectl get pods -n hospital"

gravar 09-falha.txt "kubectl set image deployment/hospital-api hospital-api=hospital-api:imagem-propositalmente-ausente -n hospital"
gravar 09-falha.txt "kubectl rollout status deployment/hospital-api -n hospital --timeout=20s || true"
gravar 09-falha.txt "kubectl get pods -n hospital"
gravar 09-falha.txt "curl --fail --silent http://127.0.0.1:18080/health/ready"
gravar 09-falha.txt "kubectl describe deployment/hospital-api -n hospital | sed -n '/^Replicas:/p;/^StrategyType:/,/^RollingUpdateStrategy:/p;/^Conditions:/,\$p'"

gravar 10-rollback.txt "kubectl rollout history deployment/hospital-api -n hospital"
gravar 10-rollback.txt "kubectl rollout undo deployment/hospital-api -n hospital"
gravar 10-rollback.txt "kubectl rollout status deployment/hospital-api -n hospital"
gravar 10-rollback.txt "kubectl get pods -n hospital"
gravar 10-rollback.txt "curl --fail --silent http://127.0.0.1:18080/health/live"

gravar 11-limpeza.txt "kind delete cluster --name hospital-local"

{
  echo "Capturas gravadas em $(date +%d/%m/%Y) por capturar.sh."
  echo "Sistema: $(uname -sm)"
} > capturas/ambiente.txt
echo "Capturas gravadas em $(pwd)/capturas:"
ls capturas
