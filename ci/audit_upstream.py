"""Evidence collection only. Never execute downloaded upstream code."""
import hashlib
import json
import pathlib
import subprocess
import tempfile

root = pathlib.Path(__file__).resolve().parents[1]
reports = root / "reports"
reports.mkdir(exist_ok=True)
entries = json.loads((root / "ci/upstream.json").read_text(encoding="utf-8"))
results = []
def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, encoding="utf-8", errors="replace", stderr=subprocess.STDOUT).strip()
for item in entries:
    result = dict(item, status="failed", gpu_verified=False, license_verified=False)
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            path = pathlib.Path(td) / "source"
            url = "https://github.com/" + item["repo"] + ".git"
            args = ["clone", "--depth", "1"]
            if item["ref"] != "HEAD":
                args += ["--branch", item["ref"]]
            git(*args, url, str(path))
            result["commit"] = git("rev-parse", "HEAD", cwd=path)
            result["source_url"] = "https://github.com/" + item["repo"] + "/tree/" + result["commit"]
            manifest = []
            for rel in git("ls-files", cwd=path).splitlines():
                file = path / rel
                if file.is_file() and not file.is_symlink():
                    manifest.append({"path": rel, "sha256": hashlib.sha256(file.read_bytes()).hexdigest(), "bytes": file.stat().st_size})
            key = item["repo"].replace("/", "__")
            folder = reports / key
            folder.mkdir(exist_ok=True)
            (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            result["tracked_files_hashed"] = len(manifest)
            evidence = []
            for f in path.iterdir():
                if f.is_file() and (f.name.lower().startswith(("readme", "license", "copying", "requirements", "environment")) or f.name in ("pyproject.toml", "setup.py")):
                    (folder / f.name).write_bytes(f.read_bytes())
                    evidence.append(f.name)
            result["evidence_files"] = evidence
            result["status"] = "collected"
    except Exception as exc:
        result["error"] = str(exc)
    results.append(result)
    (reports / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
if any(r["status"] != "collected" for r in results):
    raise SystemExit("Upstream evidence collection incomplete")
print("Source evidence collected; no AI inference, training, or redistribution rights verified.")
