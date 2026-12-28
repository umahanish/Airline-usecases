"""Check the rendered Kubernetes manifests against the platform's rules (lab 7, and CI).

    kustomize build k8s/overlays/kind | python tools/check_manifests.py -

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


def check(docs: list[dict[str, Any]], cloud: bool) -> list[str]:
    problems: list[str] = []
    names = {(d.get("kind"), d["metadata"]["name"]) for d in docs}
    if ("NetworkPolicy", "default-deny") not in names:
        problems.append("no default-deny NetworkPolicy")
    for doc in docs:
        for spec in pods(doc):
            where = f"{doc['kind']}/{doc['metadata']['name']}"
            if spec.get("automountServiceAccountToken") is not False:
                problems.append(f"{where}: mounts a service account token")
            psc = spec.get("securityContext", {})
            if not psc.get("runAsNonRoot") or psc.get("seccompProfile", {}).get("type") != "RuntimeDefault":
                problems.append(f"{where}: pod must run as non-root with the RuntimeDefault seccomp profile")
            for c in spec.get("containers", []):
                cw = f"{where}/{c['name']}"
                sc = c.get("securityContext", {})
                if sc.get("allowPrivilegeEscalation") is not False or not sc.get("readOnlyRootFilesystem"):
                    problems.append(f"{cw}: needs allowPrivilegeEscalation false and a read-only root filesystem")
                if sc.get("capabilities", {}).get("drop") != ["ALL"]:
                    problems.append(f"{cw}: must drop ALL capabilities")
                res = c.get("resources", {})
                for part in ("requests", "limits"):
                    if not {"cpu", "memory"} <= set(res.get(part, {})):
                        problems.append(f"{cw}: missing cpu or memory {part}")
                image = c.get("image", "")
                if image.endswith(":latest") or ":" not in image.split("/")[-1]:
                    problems.append(f"{cw}: image {image!r} must have a pinned tag or digest")
                if cloud and image.startswith("airline-ai:"):
                    problems.append(f"{cw}: cloud overlay still uses the local image {image!r}")
    return problems


def main() -> None:
    src = sys.stdin if sys.argv[1:] in ([], ["-"]) else open(sys.argv[1], encoding="utf-8")
    docs = [d for d in yaml.safe_load_all(src) if d]
    cloud = any(d.get("kind") == "PersistentVolume" for d in docs)
    problems = check(docs, cloud)
    for p in problems:
        print(f"FAIL  {p}")
    print(f"{len(docs)} objects checked, {len(problems)} problems")
    raise SystemExit(1 if problems else 0)


if __name__ == "__main__":
    main()
