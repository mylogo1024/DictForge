#!/usr/bin/env python3
"""Validate the DictForge resource manifest, category metadata, and files."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft202012Validator, FormatChecker
    from jsonschema.exceptions import SchemaError
except ImportError:  # pragma: no cover - depends on the caller's environment
    print(
        "[ERROR] 缺少 jsonschema 依赖。请运行: python3 -m pip install -r requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(2)


CATEGORIES = (
    "common-passwords",
    "numeric-patterns",
    "router-defaults",
    "wifi-lab",
    "wpa-config",
    "leaked-statistics",
    "custom",
)
RELEASE_PREFIX = "https://github.com/mylogo1024/DictForge/releases/download/"
SUFFIX_BY_FORMAT = {
    "txt": ".txt",
    "csv": ".csv",
    "jsonl": ".jsonl",
    "json": ".json",
    "conf": ".conf",
    "gz": ".gz",
    "zip": ".zip",
}


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    resources: int = 0
    local_files: int = 0
    release_files: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors


def _read_json(path: Path, label: str, errors: list[str]) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{label}: 文件不存在 ({path})")
    except UnicodeDecodeError as exc:
        errors.append(f"{label}: 不是有效的 UTF-8 文本 ({exc})")
    except json.JSONDecodeError as exc:
        errors.append(
            f"{label}: JSON 语法错误（第 {exc.lineno} 行，第 {exc.colno} 列）: {exc.msg}"
        )
    except OSError as exc:
        errors.append(f"{label}: 无法读取 ({exc})")
    return None


def _schema_errors(validator: Draft202012Validator, data: Any, prefix: str) -> list[str]:
    messages: list[str] = []
    for error in sorted(
        validator.iter_errors(data), key=lambda item: tuple(str(p) for p in item.absolute_path)
    ):
        location = ".".join(str(part) for part in error.absolute_path)
        label = f"{prefix}.{location}" if location else prefix
        messages.append(f"{label}: {error.message}")
    return messages


def _asset_suffix(location: str) -> str:
    path = urllib.parse.urlparse(location).path
    return Path(path).suffix.lower()


def _verify_remote_asset(location: str, expected_size: int, errors: list[str], label: str) -> bool:
    request = urllib.request.Request(
        location,
        method="HEAD",
        headers={"User-Agent": "DictForge-validator/1"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = getattr(response, "status", response.getcode())
            if status != 200:
                errors.append(f"{label}: Release 资产返回 HTTP {status}")
                return False
            content_length = response.headers.get("Content-Length")
            if content_length is not None and content_length.isdigit():
                actual_size = int(content_length)
                if actual_size != expected_size:
                    errors.append(
                        f"{label}: Release 资产大小不一致 "
                        f"manifest={expected_size} remote={actual_size}"
                    )
                    return False
            return True
    except (urllib.error.URLError, OSError, ValueError) as exc:
        errors.append(f"{label}: 无法访问 Release 资产: {exc}")
        return False


def validate_repository(
    root: Path,
    *,
    manifest_path: Path | None = None,
    check_remote: bool = False,
) -> ValidationResult:
    """Validate one repository checkout without mutating it."""

    root = root.resolve()
    result = ValidationResult()
    errors = result.errors
    schema_path = root / "manifest" / "schema.json"
    manifest_path = manifest_path or root / "manifest" / "index.json"

    schema = _read_json(schema_path, "manifest/schema.json", errors)
    manifest = _read_json(manifest_path, str(manifest_path.relative_to(root)) if manifest_path.is_relative_to(root) else str(manifest_path), errors)
    if schema is None or manifest is None:
        return result

    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        errors.append(f"manifest/schema.json: 不是有效的 JSON Schema: {exc.message}")
        return result

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors.extend(_schema_errors(validator, manifest, "manifest"))
    if not isinstance(manifest, dict):
        return result

    resources = manifest.get("resources")
    if not isinstance(resources, list):
        return result
    result.resources = len(resources)

    # Collect IDs and category membership even when a resource has schema errors,
    # so authors see all independently reproducible problems in one run.
    seen_ids: dict[str, int] = {}
    seen_versions: dict[tuple[str, str], int] = {}
    active_keys: dict[str, int] = {}
    category_ids: dict[str, set[str]] = {name: set() for name in CATEGORIES}
    resource_dicts: list[tuple[int, dict[str, Any]]] = []
    for index, item in enumerate(resources):
        if not isinstance(item, dict):
            continue
        resource_dicts.append((index, item))
        resource_id = item.get("id")
        if isinstance(resource_id, str):
            if resource_id in seen_ids:
                errors.append(
                    f"resources[{index}].id: 重复资源 ID '{resource_id}'，"
                    f"首次出现于 resources[{seen_ids[resource_id]}]"
                )
            else:
                seen_ids[resource_id] = index
        resource_key = item.get("resource_key")
        version = item.get("version")
        if isinstance(resource_key, str) and isinstance(version, str):
            version_key = (resource_key, version)
            if version_key in seen_versions:
                errors.append(
                    f"resources[{index}].version: 重复版本 '{resource_key}@{version}'，"
                    f"首次出现于 resources[{seen_versions[version_key]}]"
                )
            else:
                seen_versions[version_key] = index
        if item.get("status") == "active" and isinstance(resource_key, str):
            if resource_key in active_keys:
                errors.append(
                    f"resources[{index}].status: resource_key '{resource_key}' 只能有一个 active 版本，"
                    f"另一个为 resources[{active_keys[resource_key]}]"
                )
            else:
                active_keys[resource_key] = index
        category = item.get("category")
        if category in category_ids and isinstance(resource_id, str):
            category_ids[category].add(resource_id)

    metadata_validator = Draft202012Validator(
        {"$ref": "#/$defs/categoryMetadata", "$defs": schema.get("$defs", {})},
        format_checker=FormatChecker(),
    )
    for category in CATEGORIES:
        category_dir = root / "word-resources" / category
        readme = category_dir / "README.md"
        if not category_dir.is_dir():
            errors.append(f"word-resources/{category}: 分类目录不存在")
            continue
        try:
            if not readme.is_file() or not readme.read_text(encoding="utf-8").strip():
                errors.append(f"word-resources/{category}/README.md: 缺少或内容为空")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"word-resources/{category}/README.md: 无法读取 ({exc})")

        metadata_path = category_dir / "metadata.json"
        metadata = _read_json(metadata_path, f"word-resources/{category}/metadata.json", errors)
        if metadata is None:
            continue
        errors.extend(
            _schema_errors(metadata_validator, metadata, f"word-resources/{category}/metadata")
        )
        if not isinstance(metadata, dict):
            continue
        if metadata.get("category") != category:
            errors.append(
                f"word-resources/{category}/metadata.json: category "
                f"'{metadata.get('category')}' 与目录名不一致"
            )
        declared_ids = metadata.get("resource_ids")
        if isinstance(declared_ids, list) and all(isinstance(value, str) for value in declared_ids):
            declared = set(declared_ids)
            indexed = category_ids[category]
            missing = sorted(declared - indexed)
            undeclared = sorted(indexed - declared)
            if missing:
                errors.append(
                    f"word-resources/{category}/metadata.json: resource_ids 指向不存在的资源 {missing}"
                )
            if undeclared:
                errors.append(
                    f"word-resources/{category}/metadata.json: 索引中的资源未登记到 resource_ids {undeclared}"
                )

    for index, item in resource_dicts:
        label = f"resources[{index}]"
        resource_id = item.get("id", "<unknown>")
        category = item.get("category")
        location = item.get("file")
        file_format = item.get("format")
        stated_size = item.get("size")
        if not isinstance(location, str):
            continue

        suffix = _asset_suffix(location)
        expected_suffix = SUFFIX_BY_FORMAT.get(file_format) if isinstance(file_format, str) else None
        if expected_suffix is not None and suffix != expected_suffix:
            errors.append(
                f"{label}.file: 资源 '{resource_id}' 的扩展名 {suffix or '<无>'} "
                f"与 format={file_format} 不一致，应为 {expected_suffix}"
            )

        if location.startswith("https://"):
            result.release_files += 1
            if not location.startswith(RELEASE_PREFIX):
                errors.append(f"{label}.file: 仅允许本仓库的 GitHub Release 下载 URL")
                continue
            parsed = urllib.parse.urlparse(location)
            parts = parsed.path.split("/")
            # /mylogo1024/DictForge/releases/download/<tag>/<asset>
            if parsed.query or parsed.fragment or len(parts) != 7 or not parts[5] or not parts[6]:
                errors.append(f"{label}.file: GitHub Release URL 必须直接指向单个资产，且不含查询参数")
                continue
            if check_remote and isinstance(stated_size, int):
                if not _verify_remote_asset(location, stated_size, errors, f"{label}.file"):
                    continue
            continue

        result.local_files += 1
        relative = Path(location)
        if relative.is_absolute() or ".." in relative.parts:
            errors.append(f"{label}.file: 非法相对路径 '{location}'")
            continue
        target = (root / relative).resolve()
        if not target.is_relative_to(root):
            errors.append(f"{label}.file: 路径越出仓库根目录 '{location}'")
            continue
        parts = relative.parts
        if len(parts) < 3 or parts[0] != "word-resources" or parts[1] != category:
            errors.append(
                f"{label}.file: 资源 '{resource_id}' 的路径必须位于 word-resources/{category}/ 下"
            )
            continue
        if not target.is_file():
            errors.append(f"{label}.file: 文件不存在 '{location}'")
            continue
        try:
            actual_size = target.stat().st_size
        except OSError as exc:
            errors.append(f"{label}.file: 无法读取文件大小 '{location}': {exc}")
            continue
        if isinstance(stated_size, int) and actual_size != stated_size:
            errors.append(
                f"{label}.file: 资源 '{resource_id}' 大小不一致 "
                f"manifest={stated_size} actual={actual_size} ({location})"
            )
        if file_format not in ("gz", "zip") and item.get("encoding") == "utf-8":
            try:
                target.read_bytes().decode("utf-8")
            except UnicodeDecodeError as exc:
                errors.append(
                    f"{label}.file: 资源 '{resource_id}' 声明为 UTF-8，但内容无效: {exc}"
                )
            except OSError as exc:
                errors.append(f"{label}.file: 无法读取资源 '{location}': {exc}")

    return result


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="验证 DictForge manifest、七个分类的元数据和资源文件。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="仓库根目录（默认：脚本所在仓库）",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="待验证的 manifest 路径（默认：<root>/manifest/index.json）",
    )
    parser.add_argument(
        "--check-remote",
        action="store_true",
        help="对 GitHub Release 资产发送 HEAD 请求并核对大小；不用于默认离线 CI",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    root = args.root.resolve()
    manifest_path = args.manifest.resolve() if args.manifest else None
    try:
        result = validate_repository(root, manifest_path=manifest_path, check_remote=args.check_remote)
    except OSError as exc:
        print(f"[ERROR] 无法读取仓库: {exc}", file=sys.stderr)
        return 1

    if result.errors:
        for message in result.errors:
            print(f"[ERROR] {message}", file=sys.stderr)
        print(
            f"[FAILED] 共 {len(result.errors)} 个错误；"
            f"索引登记 {result.resources} 个资源，{len(CATEGORIES)} 个分类",
            file=sys.stderr,
        )
        return 1

    remote_note = ""
    if result.release_files:
        remote_note = (
            "，Release 资产已在线核实" if args.check_remote else "，Release 资产仅作离线结构检查"
        )
    print(
        f"[OK] DictForge 验证通过：{len(CATEGORIES)} 个分类，"
        f"索引登记 {result.resources} 个资源（本地 {result.local_files} 个，"
        f"Release {result.release_files} 个{remote_note}）"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
