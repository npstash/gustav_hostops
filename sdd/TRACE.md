# Requirement Trace (TRACE) — gustav_hostops

**SDD template version:** 2/Service

## Terms

None.

## 1. Requirements

| DESIGN item | Container | Component | Module |
| --- | --- | --- | --- |
| DESIGN 6.1 | hostops | RPC server | — |
| DESIGN 6.1 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.1 | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 6.1 | hostops | Container control | `src/gustav_hostops/container_control.py` |
| DESIGN 6.1 | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.1: Callers and grants | hostops | RPC server | `src/gustav_hostops/config.py` |
| DESIGN 6.1: Callers and grants | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.1: Fixed constraints of containers.run | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 6.1: Fixed constraints of containers.run | hostops | Container runner | `src/gustav_hostops/container_runner.py` |
| DESIGN 6.1: Events | hostops | Event watcher | `src/gustav_hostops/event_watcher.py` |
| DESIGN 6.2 | hostops | RPC server | — |
| DESIGN 6.2 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 6.2 | hostops | Container runner | `src/gustav_hostops/container_runner.py` |
| DESIGN 6.2 | hostops | Image exporter | `src/gustav_hostops/image_exporter.py` |
| DESIGN 6.2 | hostops | Host job runner | `src/gustav_hostops/host_jobs.py` |
| DESIGN 6.2 | hostops | Event watcher | `src/gustav_hostops/event_watcher.py` |
| DESIGN 6.2 | hostops | Container control | `src/gustav_hostops/container_control.py` |
| DESIGN 6.2 | hostops | Path guard | — |
| DESIGN 6.2 | Client library | Client | — |
| DESIGN 8.1 | hostops | RPC server | — |
| DESIGN 8.1 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 8.1 | hostops | Methods | `src/gustav_hostops/run_request.py` |
| DESIGN 8.2 | hostops | — | `hostops.openrpc.json` |
| DESIGN 8.2 | hostops | Methods | `src/gustav_hostops/methods.py` |
| DESIGN 8.2 | Client library | Client | `src/gustav_hostops_client/_protocol.py` |
| DESIGN 8.2 | Client library | Client | `src/gustav_hostops_client/values.py` |
| DESIGN 8.3 | hostops | RPC server | `src/gustav_hostops/config.py` |
| DESIGN 8.3 | hostops | — | `packaging/` |
| DESIGN 8.3 | hostops | — | `systemd/` |
| DESIGN 8.4 | hostops | RPC server | — |
| DESIGN 8.4 | hostops | Methods | `src/gustav_hostops/methods.py` |

## 2. Open issues

None.
