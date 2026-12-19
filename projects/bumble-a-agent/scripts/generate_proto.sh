#!/usr/bin/env sh
set -eu
python -m grpc_tools.protoc -I proto --python_out=src --grpc_python_out=src proto/bumble/v1/agent.proto
# Generated imports are relative to the src root package.
