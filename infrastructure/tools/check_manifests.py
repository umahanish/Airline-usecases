"""Check rendered Kubernetes manifests against the platform's rules (lab 7, and CI). Reads stdin:

    kubectl kustomize k8s/overlays/kind | python tools/check_manifests.py

Rules: every container runs as non-root with a read-only root filesystem, no privilege escalation and
all capabilities dropped; has CPU and memory requests and limits; uses no :latest image; every pod
has a service account with no token mounted; the namespace has a default-deny NetworkPolicy; and in
a cloud overlay the image comes from a registry, not a local tag.
"""

from __future__ import annotations

import sys
from typing import Any, Iterator

import yaml


def pods(doc: dict[str, Any]) -> Iterator[dict[str, Any]]:
    kind = doc.get("kind")
    if kind in ("Deployment", "StatefulSet", "Job"):
        yield doc["spec"]["template"]["spec"]
    elif kind == "CronJob":
        yield doc["spec"]["jobTemplate"]["spec"]["template"]["spec"]


def check_pod(where: str, spec: dict[str, Any]) -> list[str]:
    problems = []
    if spec.get("automountServiceAccountToken") is not False:
        problems.append(f"{where}: mounts a service account token")
    psc = spec.get("securityContext", {})
    if not psc.get("runAsNonRoot") or psc.get("seccompProfile", {}).get("type") != "RuntimeDefault":
        problems.append(f"{where}: pod must run as non-root with the RuntimeDefault seccomp profile")
    return problems


def check_container(where: str, c: dict[str, Any], cloud: bool) -> list[str]:
    problems = []
    sc = c.get("securityContext", {})
    if sc.get("allowPrivilegeEscalation") is not False or not sc.get("readOnlyRootFilesystem"):
        problems.append(f"{where}: needs allowPrivilegeEscalation false and a read-only root filesystem")
    if sc.get("capabilities", {}).get("drop") != ["ALL"]:
        problems.append(f"{where}: must drop ALL capabilities")
    res = c.get("resources", {})
    problems += [f"{where}: missing cpu or memory {part}" for part in ("requests", "limits")
                 if not {"cpu", "memory"} <= set(res.get(part, {}))]
    image = c.get("image", "")
    if image.endswith(":latest") or ":" not in image.split("/")[-1]:
        problems.append(f"{where}: image {image!r} must have a pinned tag or digest")
    if cloud and image.startswith("airline-ai:"):
        problems.append(f"{where}: cloud overlay still uses the local image {image!r}")
    return problems


def check(docs: list[dict[str, Any]], cloud: bool) -> list[str]:
    names = {(d.get("kind"), d["metadata"]["name"]) for d in docs}
    problems = [] if ("NetworkPolicy", "default-deny") in names else ["no default-deny NetworkPolicy"]
    for doc in docs:
        for spec in pods(doc):
            where = f"{doc['kind']}/{doc['metadata']['name']}"
            problems += check_pod(where, spec)
            for c in spec.get("containers", []):
                problems += check_container(f"{where}/{c['name']}", c, cloud)
    return problems


def main() -> None:
    docs = [d for d in yaml.safe_load_all(sys.stdin) if d]
    cloud = any(d.get("kind") == "PersistentVolume" for d in docs)
    problems = check(docs, cloud)
    for p in problems:
        print(f"FAIL  {p}")
    print(f"{len(docs)} objects checked, {len(problems)} problems")
    raise SystemExit(1 if problems else 0)


if __name__ == "__main__":
    main()
