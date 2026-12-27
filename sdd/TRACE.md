# Requirement Trace (TRACE) — gustav_hostops

**SDD template version:** 2/Service

## Terms

None.

## 1. Requirements

| DESIGN item | Container | Component | Module |
| --- | --- | --- | --- |
| DESIGN 6.1 | hostops | RPC server | library `peercred-rpc` |
| DESIGN 6.1 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.1 | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 6.1 | hostops | Container control | `src/gustav_hostops/container_control.py` |
| DESIGN 6.1 | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.1: Callers and grants | hostops | RPC server | library `peercred-rpc` |
| DESIGN 6.1: Callers and grants | hostops | RPC server | `src/gustav_hostops/config.py` |
| DESIGN 6.1: Callers and grants | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.1: Fixed constraints of containers.run | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 6.1: Fixed constraints of containers.run | hostops | Container runner | `src/gustav_hostops/container_runner.py` |
| DESIGN 6.1: Fixed constraints of containers.run | hostops | Path guard | library `peercred-rpc` |
| DESIGN 6.1: Events | hostops | Event watcher | `src/gustav_hostops/event_watcher.py` |
| DESIGN 6.1: Package jobs | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.1: Compose projects | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.1: Compose projects | hostops | Path guard | library `peercred-rpc` |
| DESIGN 6.1: Deploy scripts | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.1: Deploy scripts | hostops | Path guard | library `peercred-rpc` |
| DESIGN 6.2: RPC server | hostops | RPC server | library `peercred-rpc` |
| DESIGN 6.2: RPC server | hostops | RPC server | `src/gustav_hostops/config.py` |
| DESIGN 6.2: Methods | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.2: Methods | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 6.2: Container runner | hostops | Container runner | `src/gustav_hostops/container_runner.py` |
| DESIGN 6.2: Image exporter | hostops | Image exporter | `src/gustav_hostops/image_exporter.py` |
| DESIGN 6.2: Host job runner | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.2: Event watcher | hostops | Event watcher | `src/gustav_hostops/event_watcher.py` |
| DESIGN 6.2: Container control | hostops | Container control | `src/gustav_hostops/container_control.py` |
| DESIGN 6.2: Path guard | hostops | Path guard | library `peercred-rpc` |
| DESIGN 6.2: Client | Client library | Client | — |
| DESIGN 8.1 | hostops | RPC server | library `peercred-rpc` |
| DESIGN 8.1 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 8.1 | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 8.2 | hostops | — | `hostops.openrpc.json` |
| DESIGN 8.2 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 8.2 | Client library | Client | `src/gustav_hostops_client/_protocol.py` |
| DESIGN 8.2 | Client library | Client | `src/gustav_hostops_client/values.py` |
| DESIGN 8.3 | hostops | RPC server | `src/gustav_hostops/config.py` |
| DESIGN 8.3 | host | — | `packaging/` |
| DESIGN 8.3 | host | — | `systemd/` |
| DESIGN 8.4 | hostops | RPC server | library `peercred-rpc` |
| DESIGN 8.4 | hostops | Methods | `src/gustav_hostops/methods.py` |

## 2. Open issues

None.
