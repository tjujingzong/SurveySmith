from __future__ import annotations

import json
import os
import sys
import traceback


def main() -> int:
    # This reproduces how Chroma's OpenAIEmbeddingFunction calls embeddings:
    # it uses the OpenAI Python SDK with a custom base_url.
    from openai import OpenAI

    # Diagnostic: if proxies are set and NO_PROXY doesn't include 127.0.0.1,
    # httpx (used by the OpenAI SDK) may route localhost traffic through a proxy.
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        v = os.environ.get(k)
        if v:
            print(f"{k}={v}", file=sys.stderr)

    base_url = "http://127.0.0.1:8009/v1"

    # Force-disable proxy/system env usage for httpx (OpenAI SDK transport).
    # On Windows, even if HTTP_PROXY isn't set in env, system proxy settings can still apply.
    try:
        import httpx

        http_client = httpx.Client(trust_env=False, timeout=60.0)
        client = OpenAI(api_key="NONE", base_url=base_url, http_client=http_client)
    except Exception:
        client = OpenAI(api_key="NONE", base_url=base_url)
    try:
        resp = client.embeddings.create(
            model="bge-large-en-v1.5",
            input=["hello world", "test from openai sdk"],
        )
        # Print as JSON-ish for easy inspection
        print(resp.model_dump_json(indent=2))
        return 0
    except Exception as e:  # noqa: BLE001
        print("=== EXCEPTION ===", file=sys.stderr)
        print(repr(e), file=sys.stderr)
        print("\n=== TRACEBACK ===", file=sys.stderr)
        traceback.print_exc()
        print(f"\n=== base_url: {base_url} ===", file=sys.stderr)
        # Some OpenAI SDK exceptions carry response details
        status_code = getattr(e, "status_code", None)
        body = getattr(e, "body", None)
        if status_code is not None:
            print(f"\n=== status_code: {status_code} ===", file=sys.stderr)
        if body is not None:
            print("\n=== body ===", file=sys.stderr)
            try:
                print(json.dumps(body, ensure_ascii=False, indent=2), file=sys.stderr)
            except Exception:
                print(str(body), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


