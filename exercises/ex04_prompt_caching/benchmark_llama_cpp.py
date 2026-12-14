"""Đo mức tái sử dụng KV cache và TTFT bằng llama-server b13043."""

import argparse
import csv
import json
import math
import socket
import statistics
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener


ORDER_IDS = ("A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8")
STABLE_TEXT = "\n".join([
    "System: You handle customer support. Consult the policy and tools below.",
    "Tools: lookup_order retrieves the latest authorized shipment status.",
    "Policy:",
    *(
        f"Rule {index}: Check the order status before quoting a delivery date. "
        "For a delayed shipment, explain the next update and record the case."
        for index in range(1, 33)
    ),
]) + "\n"
QUESTION = "Customer: Where is my shipment?\nAgent:"
OPENER = build_opener(ProxyHandler({}))


def local_request(base_url, path, data=None):
    payload = json.dumps(data).encode("utf-8") if data is not None else None
    request = Request(base_url + path, data=payload, headers={"Content-Type": "application/json"})
    return OPENER.open(request, timeout=30)


def request_json(base_url, path, data=None):
    with local_request(base_url, path, data) as response:
        return json.load(response)


def wait_until_ready(base_url, process):
    deadline = time.monotonic() + 20
    while process.poll() is None and time.monotonic() < deadline:
        try:
            if request_json(base_url, "/health")["status"] == "ok":
                return
        except URLError:
            time.sleep(0.1)
    raise RuntimeError("llama-server không sẵn sàng.")


def measure(base_url, prompt):
    params = {
        "prompt": prompt,
        "n_predict": 1,
        "temperature": 0,
        "ignore_eos": True,
        "id_slot": 0,
        "cache_prompt": True,
        "stream": True,
        "return_progress": True,
        "return_tokens": True,
    }
    first_token_ms = reused = None
    stopped = False
    start = time.perf_counter()
    with local_request(base_url, "/completion", params) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            payload = line[5:].strip()
            if payload == b"[DONE]":
                break
            message = json.loads(payload)
            if "prompt_progress" in message:
                reused = message["prompt_progress"]["cache"]
                # Progress events can carry a placeholder token.
                continue
            if message.get("stop"):
                if message["truncated"] or message["tokens_evaluated"] != len(prompt):
                    raise RuntimeError("Prompt bị cắt hoặc số token không khớp.")
                stopped = True
                continue
            if first_token_ms is None and any(token >= 0 for token in message.get("tokens", [])):
                first_token_ms = (time.perf_counter() - start) * 1000
    if first_token_ms is None or reused is None or not stopped:
        raise RuntimeError("Thiếu token đầu tiên, số token tái sử dụng hoặc xác nhận kết thúc.")
    return reused, first_token_ms


def benchmark(base_url, rounds):
    def tokenize(text):
        return request_json(base_url, "/tokenize", {"content": text})["tokens"]

    stable = tokenize(STABLE_TEXT)
    question = tokenize(QUESTION)
    orders = {order: tokenize(f"Order ID: {order}\n") for order in dict.fromkeys(ORDER_IDS)}
    rows = []
    for run in range(1, rounds + 1):
        layouts = ("stable_first", "order_first") if run % 2 else ("order_first", "stable_first")
        for layout in layouts:
            request_json(base_url, "/slots/0?action=erase", {})
            for index, order in enumerate(ORDER_IDS, 1):
                if layout == "stable_first":
                    prompt = stable + orders[order] + question
                else:
                    prompt = orders[order] + stable + question
                reused, ttft = measure(base_url, prompt)
                rows.append({
                    "layout": layout,
                    "round": run,
                    "request": index,
                    "order_id": order,
                    "stable_tokens": len(stable),
                    "prompt_tokens": len(prompt),
                    "reused_tokens": reused,
                    "stable_block_hit": int(reused >= len(stable)),
                    "ttft_ms": round(ttft, 3),
                })
        print(f"Round {run}/{rounds} completed", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--output", type=Path, default=Path(__file__).parents[1] / "llama_cpp_benchmark.csv")
    args = parser.parse_args()
    if args.rounds < 1 or args.threads < 1:
        parser.error("--rounds và --threads phải là số dương.")

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    base_url = f"http://127.0.0.1:{port}"
    model = args.model.resolve()
    command = [
        str(args.server.resolve()), "--model", str(model),
        "--host", "127.0.0.1", "--port", str(port),
        "--parallel", "1", "--threads", str(args.threads), "--threads-batch", str(args.threads),
        "--ctx-size", "2048", "--n-gpu-layers", "0", "--cache-ram", "0", "--cache-reuse", "0",
        # llama-server requires a slot path to enable erase, which writes no files.
        "--slot-save-path", str(model.parent),
        "--no-ui", "--cors-origins", base_url,
    ]
    with tempfile.TemporaryFile() as server_log:
        process = subprocess.Popen(
            command, stdout=server_log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        try:
            wait_until_ready(base_url, process)
            rows = benchmark(base_url, args.rounds)
            with args.output.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        except (RuntimeError, URLError):
            server_log.seek(0, 2)
            server_log.seek(max(server_log.tell() - 3500, 0))
            print(server_log.read().decode("utf-8", errors="replace"), flush=True)
            raise
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)

    for layout in ("stable_first", "order_first"):
        samples = [row for row in rows if row["layout"] == layout]
        times = sorted(row["ttft_ms"] for row in samples)
        hits = sum(row["stable_block_hit"] for row in samples)
        token_share = sum(row["reused_tokens"] for row in samples) / sum(row["prompt_tokens"] for row in samples)
        p95 = times[math.ceil(.95 * len(times)) - 1]
        print(f"{layout} {hits}/{len(times)} hits, {token_share:.2%} tokens reused, "
              f"TTFT p50={statistics.median(times):.2f} ms, p95={p95:.2f} ms")


if __name__ == "__main__":
    main()
