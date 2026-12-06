#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
export KIND_EXPERIMENTAL_PROVIDER=docker
cluster=clusterly-playground
context="kind-$cluster"

up() {
  command -v helm >/dev/null || { echo 'Install Helm before running this command.' >&2; return 1; }
  local clusters
  clusters=$(kind get clusters)
  if grep -Fxq "$cluster" <<< "$clusters"; then
    kind export kubeconfig --name "$cluster"
  else
    kind create cluster --name "$cluster" --config kind.yaml --wait 3m
  fi

  kubectl config use-context "$context"
  kubectl --context "$context" wait --for=condition=Ready nodes --all --timeout=3m

  helm upgrade --install sandbox ./chart --kube-context "$context" \
    --namespace playground --create-namespace --wait --timeout 5m
  helm upgrade --install metrics-server metrics-server \
    --repo https://kubernetes-sigs.github.io/metrics-server/ --version 3.13.0 \
    --kube-context "$context" --namespace kube-system \
    --set-string 'args[0]=--kubelet-insecure-tls' --wait --timeout 5m

  kubectl --context "$context" get nodes
  kubectl --context "$context" --namespace playground get pods,services
}

case "${1:-}" in
  up)
    up
    ;;
  replace-petconnect)
    up
    kind delete cluster --name petconnect
    ;;
  down)
    kind delete cluster --name "$cluster"
    ;;
  *)
    echo "Usage: $0 {up|replace-petconnect|down}" >&2
    exit 2
    ;;
esac
