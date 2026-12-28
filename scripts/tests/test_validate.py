from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import validate  # noqa: E402


class ValidateRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "manifest").mkdir()
        shutil.copy2(REPO_ROOT / "manifest" / "schema.json", self.root / "manifest" / "schema.json")
        shutil.copy2(REPO_ROOT / "manifest" / "index.json", self.root / "manifest" / "index.json")
        shutil.copytree(REPO_ROOT / "word-resources", self.root / "word-resources")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    @property
    def manifest_path(self) -> Path:
        return self.root / "manifest" / "index.json"

    def load_manifest(self) -> dict:
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def save_manifest(self, manifest: dict) -> None:
        self.manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def assert_error(self, fragment: str) -> validate.ValidationResult:
        result = validate.validate_repository(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(
            any(fragment in error for error in result.errors),
            f"未找到错误片段 {fragment!r}，实际错误: {result.errors}",
        )
        return result

    def test_current_repository_is_valid(self) -> None:
        result = validate.validate_repository(REPO_ROOT)
        self.assertEqual([], result.errors)
        self.assertEqual((7, 2, 2, 0), (len(validate.CATEGORIES), result.resources, result.local_files, result.release_files))

    def test_empty_index_is_valid_for_ready_category_scaffold(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"] = []
        self.save_manifest(manifest)
        for metadata_path in (self.root / "word-resources").glob("*/metadata.json"):
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            metadata["resource_ids"] = []
            metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = validate.validate_repository(self.root)
        self.assertEqual([], result.errors)
        self.assertEqual(0, result.resources)

    def test_schema_rejects_unknown_license(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["license"] = "TBD"
        self.save_manifest(manifest)
        self.assert_error("license")

    def test_schema_rejects_missing_required_metadata(self) -> None:
        manifest = self.load_manifest()
        del manifest["resources"][0]["encoding"]
        self.save_manifest(manifest)
        self.assert_error("'encoding' is a required property")

    def test_duplicate_id_is_rejected(self) -> None:
        manifest = self.load_manifest()
        duplicate = copy.deepcopy(manifest["resources"][0])
        manifest["resources"].append(duplicate)
        self.save_manifest(manifest)
        self.assert_error("重复资源 ID")

    def test_duplicate_resource_key_and_version_is_rejected(self) -> None:
        manifest = self.load_manifest()
        duplicate = copy.deepcopy(manifest["resources"][0])
        duplicate["id"] = "numeric-0000-9999-copy"
        manifest["resources"].append(duplicate)
        self.save_manifest(manifest)
        self.assert_error("重复版本 'numeric-0000-9999@1.0.0'")

    def test_only_one_active_version_per_resource_key(self) -> None:
        manifest = self.load_manifest()
        newer = copy.deepcopy(manifest["resources"][0])
        newer["id"] = "numeric-0000-9999-v2"
        newer["version"] = "2.0.0"
        manifest["resources"].append(newer)
        self.save_manifest(manifest)
        self.assert_error("只能有一个 active 版本")

    def test_missing_local_file_is_rejected_even_when_disabled(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["status"] = "disabled"
        self.save_manifest(manifest)
        (self.root / manifest["resources"][0]["file"]).unlink()
        self.assert_error("文件不存在")

    def test_size_mismatch_reports_both_sizes(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["size"] = 49999
        self.save_manifest(manifest)
        self.assert_error("manifest=49999 actual=50000")

    def test_resource_must_be_inside_its_category(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["file"] = "word-resources/wifi-lab/numeric-0000-9999-v1.txt"
        self.save_manifest(manifest)
        self.assert_error("路径必须位于 word-resources/numeric-patterns/ 下")

    def test_extension_must_match_declared_format(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["format"] = "csv"
        self.save_manifest(manifest)
        self.assert_error("扩展名 .txt 与 format=csv 不一致")

    def test_metadata_must_register_every_indexed_resource(self) -> None:
        metadata_path = self.root / "word-resources" / "numeric-patterns" / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["resource_ids"] = []
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.assert_error("索引中的资源未登记到 resource_ids")

    def test_category_requires_nonempty_readme(self) -> None:
        (self.root / "word-resources" / "custom" / "README.md").write_text("\n", encoding="utf-8")
        self.assert_error("word-resources/custom/README.md: 缺少或内容为空")

    def test_invalid_utf8_content_is_rejected(self) -> None:
        target = self.root / "word-resources" / "numeric-patterns" / "numeric-0000-9999-v1.txt"
        target.write_bytes(b"\xff\xfe")
        manifest = self.load_manifest()
        manifest["resources"][0]["size"] = 2
        self.save_manifest(manifest)
        self.assert_error("声明为 UTF-8，但内容无效")

    def test_release_url_passes_offline_structure_check(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["file"] = (
            "https://github.com/mylogo1024/DictForge/releases/download/"
            "numeric-v1.0.0/numeric-0000-9999-v1.txt"
        )
        self.save_manifest(manifest)
        result = validate.validate_repository(self.root)
        self.assertEqual([], result.errors)
        # The imported Top 62 remains a local resource; only the numeric sample is remote in this test.
        self.assertEqual((1, 1), (result.local_files, result.release_files))

    def test_remote_release_size_is_checked_when_requested(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["file"] = (
            "https://github.com/mylogo1024/DictForge/releases/download/"
            "numeric-v1.0.0/numeric-0000-9999-v1.txt"
        )
        self.save_manifest(manifest)
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.getcode.return_value = 200
        response.status = 200
        response.headers = {"Content-Length": "50000"}
        with mock.patch.object(validate.urllib.request, "urlopen", return_value=response):
            result = validate.validate_repository(self.root, check_remote=True)
        self.assertEqual([], result.errors)

    def test_remote_release_bad_size_is_reported(self) -> None:
        manifest = self.load_manifest()
        manifest["resources"][0]["file"] = (
            "https://github.com/mylogo1024/DictForge/releases/download/"
            "numeric-v1.0.0/numeric-0000-9999-v1.txt"
        )
        self.save_manifest(manifest)
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.getcode.return_value = 200
        response.status = 200
        response.headers = {"Content-Length": "49999"}
        with mock.patch.object(validate.urllib.request, "urlopen", return_value=response):
            result = validate.validate_repository(self.root, check_remote=True)
        self.assertTrue(any("Release 资产大小不一致" in error for error in result.errors))

    def test_malformed_json_returns_readable_error(self) -> None:
        self.manifest_path.write_text("{", encoding="utf-8")
        result = validate.validate_repository(self.root)
        self.assertTrue(any("JSON 语法错误" in error for error in result.errors))


if __name__ == "__main__":
    unittest.main()
