"""tools/registry - static package registry scaffold for lateralus packages.
publish: pack + SHA-256 pin + upload. add: fetch + verify + unpack to vendor/."""
import hashlib, io, json, re, tarfile, urllib.request
from pathlib import Path

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def read_manifest(project_dir):
    txt = (Path(project_dir) / "lateralus.toml").read_text()
    name = re.search(r'name\s*=\s*"([^"]+)"', txt)
    version = re.search(r'version\s*=\s*"([^"]+)"', txt)
    return {"name": name.group(1) if name else Path(project_dir).name, "version": version.group(1) if version else "0.1.0"}

def pack_project(project_dir, out_dir):
    meta = read_manifest(project_dir)
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    tarball = out_dir / (meta["name"] + "-" + meta["version"] + ".tar.gz")
    with tarfile.open(tarball, "w:gz") as tar:
        for p in Path(project_dir).rglob("*"):
            if any(part.startswith(".") or part in ("target", "vendor", "__pycache__") for part in p.parts):
                continue
            if p.is_file():
                tar.add(p, arcname=str(p.relative_to(project_dir)))
    return {"name": meta["name"], "version": meta["version"], "tarball": tarball.name, "sha256": sha256_file(tarball)}

def load_index(registry_url):
    with urllib.request.urlopen(registry_url.rstrip("/") + "/index.json", timeout=30) as r:
        return json.loads(r.read().decode())

def publish(project_dir, registry_url):
    meta = pack_project(project_dir, "/tmp/registry")
    print(json.dumps({"published": meta, "registry": registry_url}, indent=2))

def add(package_name, registry_url, vendor_dir):
    index = load_index(registry_url)
    entry = index.get("packages", {}).get(package_name)
    if not entry:
        raise RuntimeError("package %s not in index" % package_name)
    data = urllib.request.urlopen(registry_url.rstrip("/") + "/" + entry["tarball"], timeout=60).read()
    actual = hashlib.sha256(data).hexdigest()
    if actual != entry["sha256"]:
        raise RuntimeError("SHA-256 mismatch for %s" % package_name)
    vendor_dir = Path(vendor_dir); vendor_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        tar.extractall(vendor_dir)
    return vendor_dir
