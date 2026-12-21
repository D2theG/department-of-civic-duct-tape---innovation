#!/usr/bin/env bash
# Read-only checks for the portal deployment (run by the diagnose CI job).
set -uo pipefail
RG=$(terraform -chdir=infra/terraform output -raw resource_group_name)
AKS=$(terraform -chdir=infra/terraform output -raw aks_name)
NODE_RG=$(az aks show -g "$RG" -n "$AKS" --query nodeResourceGroup -o tsv)

for env in dev stage prod; do
  ns=bgi-citizen-portal-$env
  echo "===== $ns"
  kubectl -n "$ns" get deploy,pods,svc,endpoints -o wide
  kubectl -n "$ns" get events --sort-by=.lastTimestamp | tail -5
done

echo "===== dev service spec"
kubectl -n bgi-citizen-portal-dev get svc bgi-citizen-portal \
  -o jsonpath='{.spec.type} {.spec.loadBalancerSourceRanges} {.status.loadBalancer.ingress}{"\n"}'

echo "===== in-cluster request to the dev service (port-forward)"
kubectl -n bgi-citizen-portal-dev port-forward svc/bgi-citizen-portal 18080:80 >/dev/null 2>&1 &
pf=$!; sleep 5
curl -s -o /dev/null -w "HTTP %{http_code} in %{time_total}s\n" --max-time 15 http://127.0.0.1:18080/ || echo "port-forward request failed"
kill $pf 2>/dev/null

echo "===== NSG rules for port 80 in $NODE_RG"
for nsg in $(az network nsg list -g "$NODE_RG" --query '[].name' -o tsv); do
  echo "-- $nsg"
  az network nsg rule list -g "$NODE_RG" --nsg-name "$nsg" \
    --query "[].{name:name,prio:priority,access:access,src:join(',',[sourceAddressPrefix || '',join(',',sourceAddressPrefixes)]),dst:join(',',[destinationAddressPrefix || '',join(',',destinationAddressPrefixes)]),port:destinationPortRange}" -o table
done

echo "===== subnet NSG / route table"
az network vnet subnet list -g "$RG" --vnet-name "$(az network vnet list -g "$RG" --query '[0].name' -o tsv)" \
  --query '[].{name:name,nsg:networkSecurityGroup.id,rt:routeTable.id}' -o table

echo "===== load balancer frontends"
az network lb list -g "$NODE_RG" --query '[].{name:name,frontends:length(frontendIpConfigurations),rules:length(loadBalancingRules)}' -o table
