"""The daemon hostops: start of the unit maya-hostops.service."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from maya_peercred_rpc import rpc_server

from maya_hostops.config import ConfigError, HostopsConfig, load_config
from maya_hostops.constants import CONFIG_FILE
from maya_hostops.container_runner import ContainerRunner
from maya_hostops.docker_engine import DockerEngine, SdkDockerEngine
from maya_hostops.host_jobs import HostJobRunner
from maya_hostops.image_exporter import ImageExporter
from maya_hostops.methods import HostOperations, hostops_methods
from maya_hostops.run_request import SourceCheck


def operations(config: HostopsConfig, engine: DockerEngine) -> HostOperations:
    """The parts of the methods. Remove the containers and the image files of a former run."""
    exporter = ImageExporter(engine, config.exports)
    exporter.clean()
    runner = ContainerRunner(engine, exporter)
    removed = runner.remove_leftovers()
    if removed:
        print(f"hostops: removed {removed} containers of a former run", file=sys.stderr)
    return HostOperations(engine, runner, HostJobRunner(), SourceCheck.at_start())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="hostops", description="Do host and Docker operations for service containers.")
    parser.add_argument("--config", type=Path, default=CONFIG_FILE, help=f"the configuration file; default: {CONFIG_FILE}")
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
    except (OSError, ConfigError) as exc:
        print(f"hostops: the configuration {args.config} is not valid: {exc}", file=sys.stderr)
        return 2
    ops = operations(config, SdkDockerEngine(config.docker_url))
    server = rpc_server(config.server_config(), hostops_methods(ops))
    print("hostops: serving", file=sys.stderr)
    server.serve_forever()
    return 0
