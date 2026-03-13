"""
生成 protobuf / gRPC Python 桩代码。

运行方式（在 LangGraph_demo 目录下）：
    python scripts/generate_proto.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent          # LangGraph_demo/
PROTO_FILE = ROOT / "backend_server" / "proto" / "service.proto"
PROTO_DIR  = PROTO_FILE.parent
OUT_DIR    = ROOT / "client" / "generated"

OUT_DIR.mkdir(parents=True, exist_ok=True)

# 写入 __init__.py 让目录成为包
init_file = OUT_DIR / "__init__.py"
if not init_file.exists():
    init_file.write_text("# auto-generated protobuf stubs\n")

cmd = [
    sys.executable, "-m", "grpc_tools.protoc",
    f"--proto_path={PROTO_DIR}",
    f"--python_out={OUT_DIR}",
    f"--grpc_python_out={OUT_DIR}",
    str(PROTO_FILE),
]

print(f"Running: {' '.join(cmd)}")
result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode != 0:
    print("ERROR:", result.stderr)
    print("Make sure grpcio-tools is installed:  pip install grpcio-tools")
    sys.exit(1)

# grpc_tools 生成的 import 路径需要修正（相对 → 包内）
grpc_file = OUT_DIR / "service_pb2_grpc.py"
if grpc_file.exists():
    content = grpc_file.read_text(encoding="utf-8")
    content = content.replace(
        "import service_pb2 as service__pb2",
        "from client.generated import service_pb2 as service__pb2",
    )
    grpc_file.write_text(content, encoding="utf-8")

print(f"Done. Stubs written to: {OUT_DIR}")
