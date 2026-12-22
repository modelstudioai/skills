"""Beijing pure-model OPD LoRA requests for bl versions without a LoRA selector."""
import http.client
import json
import os
import subprocess
from urllib.parse import urlencode, urlsplit

from resolve_route import local, profile_fields, require, verify


LORA = "pg_opd_lora"


def add_training_type(parser):
    parser.add_argument("--training-type", type=lambda s: s.replace("-", "_"),
                        choices=["pg_opd", LORA], default="pg_opd",
                        help="默认 pg_opd 走 bl，pg_opd_lora 走北京生产 OpenAPI")


class OpenAPIError(ValueError):
    pass


class LoraAPI:
    def __init__(self, args, *, sdk_workspace=False):
        env = os.environ
        require(env.get("BAILIAN_PRE", "").strip().lower() in ("", "0", "false"),
                "OPD LoRA 仅支持已核实的北京生产环境")
        key = env.get("DASHSCOPE_API_KEY", "")
        require(key and key.isascii() and key.isprintable() and " " not in key,
                "请通过环境变量注入原空间的 DASHSCOPE_API_KEY")
        fields = profile_fields("domestic", "cn-beijing", args.workspace_id)
        try:
            cfg = local("bl", env, "config", "show", "--config", args.config, "--output", "json")
        except (OSError, subprocess.TimeoutExpired):
            raise OpenAPIError("无法核对本机 bl profile") from None
        require(cfg.get("config") == args.config and (cfg.get("active") or {}).get("api_key") == "env",
                "请核对 bl profile 和环境变量身份")
        if sdk_workspace:
            # SDK registration and upload don't take a workspace header. Bind every call
            # to the same workspace host. bl only probes Console with explicit --workspace-id.
            require(cfg.get("workspace_id") in (None, "", args.workspace_id)
                    and env.get("BAILIAN_WORKSPACE_ID") in (None, "", args.workspace_id),
                    "Console 身份与目标工作空间不符")
            verify(cfg, args.config, profile_fields("domestic", "cn-beijing"), env, "console",
                   ["finetune", "opd", "authorize"], [])
            self.endpoint = f"https://{args.workspace_id}.cn-beijing.maas.aliyuncs.com"
            self.workspace = args.workspace_id
            return
        verify(cfg, args.config, fields, env, "console", ["finetune", "opd", "authorize"], [])
        self.endpoint = verify(cfg, args.config, fields, env, "apiKey", ["finetune", "opd"], [])
        self.workspace = args.workspace_id

    def request(self, suffix="", *, query=None, body=None):
        path = "/api/v1/fine-tunes" + suffix
        if query:
            path += "?" + urlencode(query)
        headers = {"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"],
                   "X-DashScope-WorkSpace": self.workspace, "Content-Type": "application/json"}
        payload = None if body is None else json.dumps(body, allow_nan=False).encode()
        # One request only. Never follow redirects or retry an uncertain paid create.
        conn = http.client.HTTPSConnection(urlsplit(self.endpoint).hostname, timeout=60)
        try:
            conn.request("GET" if body is None else "POST", path, payload, headers)
            with conn.getresponse() as response:
                if not 200 <= response.status < 300:
                    raise OpenAPIError(f"OPENAPI_HTTP_{response.status}")
                data = json.load(response)
        except OpenAPIError:
            raise
        except (OSError, http.client.HTTPException, ValueError):
            raise OpenAPIError("OPENAPI_TRANSPORT_OR_RESPONSE_ERROR") from None
        finally:
            conn.close()
        if (not isinstance(data, dict) or data.get("code") not in (None, "", 0, "0", 200, "200", "SUCCESS")
                or not isinstance(data.get("output"), dict)):
            raise OpenAPIError("OPENAPI_INVALID_RECEIPT")
        return data["output"]

    def parameters(self, model, spec, group):
        descriptors = self.request("/fine-tunes-params", query={
            "input_model": model, "training_type": LORA, "mtu_spec_code": spec, "param_type": group,
        }).get("hyper_params")
        if not isinstance(descriptors, list) or not all(isinstance(r, dict) and r.get("name") for r in descriptors):
            raise OpenAPIError("OPENAPI_INVALID_SCHEMA")
        return descriptors


def lora_body(args, inputs, hp, resource):
    body = {"model": args.base_model, "training_type": LORA, "teacher_model": args.teacher_model,
            "job_name": args.job_name, "resource_config": {"charge_type": "mtu_postpaid", **resource}}
    for role, field in (("datasets", "training_datasets"), ("validations", "validation_datasets")):
        files = [{"data_source_type": "file_id", "file_id": item["file_id"]}
                 for item in inputs if item["role"] == role and "file_id" in item]
        if files:
            body[field] = files
    if hp:
        body["hyper_parameters"] = hp
    return body
