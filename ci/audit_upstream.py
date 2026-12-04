"""Read-only upstream audit. Hash Git blobs, not Windows-normalized checkout files."""
import ast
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
    p = subprocess.run(["git", *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    if p.returncode:
        raise RuntimeError("git exit %s: %s" % (p.returncode, p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout

for item in entries:
    result = dict(item, status="failed", gpu_verified=False, license_verified=False)
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            path = pathlib.Path(td) / "source"
            url = "https://github.com/" + item["repo"] + ".git"
            args = ["clone", "--no-checkout", "--depth", "1"]
            if item["ref"] != "HEAD":
                args += ["--branch", item["ref"]]
            git(*args, url, str(path))
            commit = git("rev-parse", "HEAD", cwd=path).decode().strip()
            result["commit"] = commit
            result["source_url"] = "https://github.com/" + item["repo"] + "/tree/" + commit
            folder = reports / item["repo"].replace("/", "__")
            folder.mkdir(exist_ok=True)
            manifest, evidence, submodules, lfs_pointers = [], [], [], []
            python_inventory = []
            tree = git("ls-tree", "-r", "-z", commit, cwd=path)
            with subprocess.Popen(["git", "cat-file", "--batch"], cwd=path, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
                for entry in tree.split(b"\0"):
                    if not entry:
                        continue
                    metadata, name = entry.split(b"\t", 1)
                    mode, kind, oid = metadata.decode().split()
                    rel = name.decode("utf-8", "surrogateescape")
                    if kind != "blob":
                        submodules.append({"path": rel, "mode": mode, "object": oid})
                        continue
                    proc.stdin.write(oid.encode() + b"\n")
                    proc.stdin.flush()
                    header = proc.stdout.readline().decode().split()
                    if len(header) != 3 or header[0] != oid or header[1] != "blob":
                        raise RuntimeError("Unexpected Git blob header: " + str(header))
                    size = int(header[2])
                    data = proc.stdout.read(size)
                    if len(data) != size or proc.stdout.read(1) != b"\n":
                        raise RuntimeError("Incomplete blob: " + rel)
                    manifest.append({"path": rel, "mode": mode, "git_blob": oid, "sha256": hashlib.sha256(data).hexdigest(), "bytes": size})
                    if data.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
                        lfs_pointers.append({"path": rel, "pointer": data.decode("utf-8", "replace")})
                    if rel.endswith(".py") and mode != "120000":
                        row = {"path": rel}
                        try:
                            module = ast.parse(data, filename=rel)
                            row["imports"] = sorted({n.module or "" for n in ast.walk(module) if isinstance(n, ast.ImportFrom)} | {alias.name for n in ast.walk(module) if isinstance(n, ast.Import) for alias in n.names})
                            row["definitions"] = [{"name": n.name, "line": n.lineno, "kind": type(n).__name__} for n in ast.walk(module) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
                            row["calls"] = sorted({n.func.id if isinstance(n.func, ast.Name) else n.func.attr for n in ast.walk(module) if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))})
                            row["status"] = "parsed"
                        except (SyntaxError, ValueError, UnicodeError) as exc:
                            row.update(status="parse_error", error=str(exc))
                        python_inventory.append(row)
                    basename = rel.rsplit("/", 1)[-1].lower()
                    if "/" not in rel and (basename.startswith(("readme", "license", "copying", "requirements", "environment")) or basename in ("pyproject.toml", "setup.py", ".gitmodules")):
                        (folder / rel).write_bytes(data)
                        evidence.append(rel)
                proc.stdin.close()
                if proc.wait(timeout=30):
                    raise RuntimeError("git cat-file failed")
            (folder / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            (folder / "python-inventory.json").write_text(json.dumps(python_inventory, indent=2), encoding="utf-8")
            (folder / "lfs-pointers.json").write_text(json.dumps(lfs_pointers, indent=2), encoding="utf-8")
            result["lfs_pointer_count"] = len(lfs_pointers)
            result["python_files"] = len(python_inventory)
            result["python_parse_errors"] = sum(row["status"] != "parsed" for row in python_inventory)
            result.update(tracked_files_hashed=len(manifest), evidence_files=evidence, submodules=submodules, hash_basis="original_git_blob", status="collected")
    except Exception as exc:
        result["error"] = str(exc)
    results.append(result)
    print(json.dumps(result, ensure_ascii=True), flush=True)
    (reports / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
if any(r["status"] != "collected" for r in results):
    raise SystemExit("Upstream evidence collection incomplete")
if any(r.get("python_parse_errors", 0) for r in results):
    raise SystemExit("Python syntax inventory incomplete: parse errors recorded in reports")
print("Git blob hashes collected. Git LFS payloads, submodule contents, GPU and redistribution rights are not verified.")
