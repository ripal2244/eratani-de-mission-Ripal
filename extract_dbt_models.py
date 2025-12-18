import json, pathlib, sys

manifest_path = pathlib.Path(sys.argv[1])
out_root = pathlib.Path(sys.argv[2])

m = json.loads(manifest_path.read_text(encoding="utf-8"))
nodes = m.get("nodes", {})

written = 0
for _, node in nodes.items():
    if node.get("resource_type") != "model":
        continue

    raw = node.get("raw_code") or node.get("raw_sql")
    if not raw:
        continue

    rel = node.get("original_file_path") or node.get("path")
    if not rel:
        continue

    rel_path = pathlib.Path(rel)
    if rel_path.parts and rel_path.parts[0] != "models":
        rel_path = pathlib.Path("models") / rel_path

    dest = out_root / rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(raw.strip() + "\n", encoding="utf-8")
    written += 1

print(f"OK: wrote {written} model(s) into {(out_root/'models')}")
