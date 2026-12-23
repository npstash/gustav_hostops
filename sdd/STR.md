# System Test Report (STR) — gustav_hostops

## 1. Test run

| Item | Value |
| --- | --- |
| Commit | b34357af8871 + changes |
| Version of gustav-hostops | 0.0.3 |
| Version of gustav-hostops-client | 0.0.2 |
| Date of the test run | 2026-12-24 |

## 2. Results

Tests passed: 133

### 2.1 Failed tests

None.

### 2.2 Skipped tests

None.

## 3. Line coverage

| Scope | Line coverage |
| --- | --- |
| Project | 85 % |
| hostops | 79 % |
| hostops: RPC server | Not measured. The code is in `peercred-rpc`. |
| hostops: Methods | 93 % |
| hostops: Container runner | 88 % |
| hostops: Image exporter | 76 % |
| hostops: Host job runner | 88 % |
| hostops: Event watcher | 87 % |
| hostops: Container control | 83 % |
| hostops: Path guard | Not measured. The code is in `peercred-rpc`. |
| hostops: configuration and start of the daemon | 61 % |
| hostops: Docker Engine API access of the components | 39 % |
| Client library | 92 % |
| Client library: Client | 92 % |
| Client library: Fake | 93 % |
