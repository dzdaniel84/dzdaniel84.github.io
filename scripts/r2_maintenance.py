#!/usr/bin/env python3
"""Trusted, manual-only maintenance of portfolio R2 objects."""
import argparse
import json
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

from upload_r2_photos import ROOT, REPORT, prepare, register_verified

BUCKET = "personal-website-photos"
REMOTE = "r2:" + BUCKET
BASE_FLAGS = ["--s3-no-check-bucket", "--retries", "2"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".webp", ".png", ".avif", ".gif"}

def call(*args, capture=False):
    return subprocess.run(["rclone", *args, *BASE_FLAGS], check=True,
                          capture_output=capture).stdout

def load_registry(path):
    data = json.loads(path.read_text())
    if data.get("bucket") != BUCKET or not isinstance(data.get("objects"), dict):
        raise ValueError("Photo registry must name the expected R2 bucket.")
    return data

def validate_delete(key, confirmation, registry):
    if not key or confirmation != key:
        raise ValueError("Deletion requires the exact object key twice.")
    if len(key) > 1024 or key.startswith("/") or any(p in ("", ".", "..") for p in key.split("/")):
        raise ValueError("Use an exact relative object key, not a path or prefix.")
    if any(ord(c) < 32 for c in key) or any(c in key for c in r"\*?[]"):
        raise ValueError("Wildcards, control characters, and backslashes are not allowed.")
    if Path(key).suffix.lower() not in IMAGE_EXTENSIONS:
        raise ValueError("Only exact image objects may be deleted.")
    if key in registry["objects"] or key in registry.get("sources", {}):
        raise ValueError("Object is in the production photo registry. Remove references, review and deploy that change first.")
    return key

def probe():
    key = "_chatgpt-access-probe/" + uuid.uuid4().hex + ".txt"
    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / "probe.txt"
        payload = uuid.uuid4().hex.encode()
        local.write_bytes(payload)
        destination = REMOTE + "/" + key
        call("copyto", str(local), destination, "--immutable")
        if call("cat", destination, capture=True) != payload:
            raise RuntimeError("Probe readback failed; test object retained for inspection.")
        call("deletefile", destination)
        print("Put, readback and exact-object delete succeeded for a unique synthetic probe.")

def manage_upload(operation, artifact):
    registry = artifact / "photo-assets.json"
    load_registry(registry)
    # The candidate manifest is data only. All code executed with credentials
    # comes from the default branch.
    dest = ROOT / "content/photo-assets.json"
    dest.write_bytes(registry.read_bytes())
    source = artifact / "_site"
    records = prepare(source)
    if not records:
        print("No new local images in the candidate build.")
        return
    args = (str(source), REMOTE, "--files-from-raw", str(REPORT / "files.txt"))
    if operation == "plan":
        call("copy", *args, "--immutable", "--dry-run")
        return
    call("copy", *args, "--immutable")
    call("check", *args, "--one-way", "--download")
    register_verified(source, records, REMOTE)
    print("Verified byte-for-byte; review the generated registry before committing it.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["probe", "plan", "upload", "delete"])
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--delete-key", default="")
    parser.add_argument("--confirm-delete", default="")
    a = parser.parse_args()
    if a.operation == "probe":
        probe()
    elif a.operation == "delete":
        registry = load_registry(ROOT / "content/photo-assets.json")
        key = validate_delete(a.delete_key, a.confirm_delete, registry)
        call("deletefile", REMOTE + "/" + key)
        print("Deleted the explicitly confirmed, unregistered image object.")
    else:
        if a.artifact is None:
            parser.error("--artifact is required for plan and upload")
        manage_upload(a.operation, a.artifact.resolve())

if __name__ == "__main__":
    main()
