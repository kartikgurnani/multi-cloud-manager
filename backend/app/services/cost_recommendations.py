"""Conservative, explainable recommendations from provider utilization snapshots."""
from typing import Any

def recommend(resource: dict[str, Any]) -> list[dict[str, Any]]:
    kind = str(resource.get("resource_type", "")).lower()
    name = str(resource.get("name") or resource.get("resource_id") or "unnamed resource")
    metrics = resource.get("metrics") or {}
    cpu = metrics.get("cpu_avg_percent")
    memory = metrics.get("memory_avg_percent")
    storage = metrics.get("storage_used_percent")
    network = metrics.get("network_avg_percent")
    hours = metrics.get("observed_hours", 0)
    out: list[dict[str, Any]] = []
    if hours < 168:
        return [{"action":"collect_more_data","priority":"low","confidence":"low",
                 "reason":"At least 7 days of representative metrics are required before rightsizing.",
                 "safety":"No resource changes are proposed."}]
    if kind in {"vm","instance","compute","container"} and isinstance(cpu, (int,float)):
        if cpu < 10 and (memory is None or memory < 35):
            out.append({"action":"rightsizing_review","priority":"high","confidence":"medium",
                        "reason":f"Average CPU is {cpu:.1f}% and memory is {memory if memory is not None else 'unavailable'}%; evaluate a smaller instance family.",
                        "saving_lever":"Downsize after checking p95/p99, burst, licensing and availability requirements.",
                        "safety":"Recommendation only; do not resize or stop automatically."})
        elif cpu < 25:
            out.append({"action":"rightsizing_review","priority":"medium","confidence":"low",
                        "reason":f"Average CPU is {cpu:.1f}%; compare a smaller size using peak and memory metrics.",
                        "safety":"Validate peak demand and performance before changing capacity."})
        elif cpu > 75:
            out.append({"action":"capacity_review","priority":"medium","confidence":"medium",
                        "reason":f"Average CPU is {cpu:.1f}%; downsizing could increase latency or failures.",
                        "safety":"Consider workload optimization or scale-out; no automatic changes."})
    if kind in {"database","db","managed_database"} and isinstance(cpu, (int,float)) and cpu < 15:
        out.append({"action":"database_tier_review","priority":"medium","confidence":"low",
                    "reason":f"Database CPU averages {cpu:.1f}%; inspect connections, IOPS, storage, cache hit ratio and failover needs before selecting a lower tier.",
                    "safety":"Do not downsize production databases without workload and recovery testing."})
    if kind in {"storage","volume","disk","object_storage"} and isinstance(storage, (int,float)):
        if storage < 20:
            out.append({"action":"storage_tier_review","priority":"low","confidence":"low",
                        "reason":f"Only {storage:.1f}% of provisioned storage is used; evaluate thin provisioning or a lower-cost tier where supported.",
                        "safety":"Check IOPS/throughput, retention, retrieval fees and minimum storage duration."})
        elif storage > 85:
            out.append({"action":"capacity_alert","priority":"high","confidence":"high",
                        "reason":f"Storage is {storage:.1f}% utilized; avoid reducing capacity and review growth/retention.",
                        "safety":"Preserve headroom and backup/recovery requirements."})
    if kind in {"load_balancer","network","gateway"} and isinstance(network, (int,float)) and network < 5:
        out.append({"action":"network_tier_review","priority":"low","confidence":"low",
                    "reason":f"Average network utilization is {network:.1f}%; check fixed hourly charges, minimum throughput and HA requirements.",
                    "safety":"Do not remove redundancy or network controls based on utilization alone."})
    if not out:
        out.append({"action":"no_change","priority":"info","confidence":"low",
                    "reason":"No sufficiently strong cost-saving signal was found in the supplied metrics.",
                    "safety":"Continue monitoring; no resource changes are proposed."})
    return out
