# Clusterly playground

The local kind cluster has one control-plane node and two workers. Its Helm
chart installs two NGINX pods, an internal Service, and a pod that sends an HTTP
request every two seconds so you have live logs to inspect. Metrics Server
supplies CPU and memory readings.

## Create the cluster

Start Docker Desktop and wait until `docker info` works. Install `kind`,
`kubectl`, and `helm` if needed (`brew install kind kubectl helm`).
Run the following from the `clusterly-playground` directory.

```sh
./playground.sh replace-petconnect
```

This switches kubectl to `kind-clusterly-playground`, installs both Helm
releases, and then deletes the old local `petconnect` cluster and its data.
Use `./playground.sh up` to create or update just the playground. If setup
fails midway, rerun the same command to retry.

## Take screenshots

In the native Clusterly app, choose the Mac's kubeconfig in the **Kubeconfig**
picker, select `kind-clusterly-playground`, and filter to the `playground`
namespace. Open **System Map** to see the pods and Service, the traffic pod's
**Logs** tab to see requests, or **Monitoring** to see resource use. Give
Metrics Server about a minute to collect its first samples.

```sh
kubectl --context kind-clusterly-playground top nodes
kubectl --context kind-clusterly-playground -n playground top pods
helm --kube-context kind-clusterly-playground list -A
```

Metrics Server skips kubelet certificate verification for the self-signed
kubelets in this local kind cluster.
[Metrics Server requirements](https://kubernetes-sigs.github.io/metrics-server/)

## Redeploy or reset

After editing `chart/values.yaml` or its templates, run
`./playground.sh up` again. To start with a fresh cluster and discard everything
in the playground, run the following.

```sh
./playground.sh down && ./playground.sh up
```

To scale the web deployment while Clusterly is open, run the following and
watch the new pods appear in the map.

```sh
kubectl --context kind-clusterly-playground -n playground scale deployment/sandbox-web --replicas=4
```
