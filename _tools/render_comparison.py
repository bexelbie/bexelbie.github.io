import argparse
import datetime
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote


THEME_TEMP = re.compile(r"(?<=/)jekyll-remote-theme-\d{8}-\d+-[A-Za-z0-9]+(?=/)")
SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")


def resolve_theme(theme):
    repository, _, ref = theme.partition("@")
    result = subprocess.check_output(
        ["gh", "api", "--hostname", "github.com",
         f"repos/{repository}/commits/{quote(ref or 'HEAD', safe='')}", "--jq", ".sha"],
        text=True,
    ).strip()
    if not SHA.fullmatch(result):
        raise ValueError("GitHub did not return a theme commit SHA")
    return result


def prepare(base, head, output, resolver=resolve_theme):
    versions = [(source / ".ruby-version").read_text().strip() for source in (base, head)]
    if versions[0] != versions[1]:
        raise ValueError("Ruby versions differ; a controlled dependency comparison needs the same Ruby")
    themes = []
    for source in (base, head):
        themes.append(json.loads(subprocess.check_output(
            ["ruby", "-ryaml", "-rjson", "-rdate", "-e",
             'puts JSON.generate(YAML.safe_load_file(ARGV[0], permitted_classes: [Date, Time], '
             'aliases: true).fetch("remote_theme"))', str(source / "_config.yml")],
            text=True,
        )))
    if themes[0] != themes[1] or not isinstance(themes[0], str):
        raise ValueError("Remote themes differ; do not override an intentional theme change")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:@[A-Za-z0-9_./-]+)?", themes[0]):
        raise ValueError("Expected a GitHub owner/repository remote theme")
    theme = themes[0].partition("@")[0] + "@" + resolver(themes[0])
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    clock = now.isoformat()
    # Sitemap lastmod values include checkout mtimes, which Git does not preserve.
    for source in (base, head):
        tracked = subprocess.check_output(["git", "-C", str(source), "ls-files", "-z"])
        for name in tracked.split(b"\0"):
            if name:
                os.utime(source / os.fsdecode(name), (now.timestamp(), now.timestamp()), follow_symlinks=False)
    output.mkdir(parents=True, exist_ok=True)
    (output / "settings.yml").write_text(json.dumps({"remote_theme": theme, "time": clock}))
    (output / "inputs.json").write_text(json.dumps(
        {"ruby": versions[0], "theme": theme, "time": clock}, indent=2
    ) + "\n")


def inventory(directory):
    if not directory.is_dir():
        raise ValueError(f"Missing generated site: {directory}")
    files = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Cannot compare symbolic link: {path}")
        if path.is_file():
            files[path.relative_to(directory).as_posix()] = path.read_bytes()
    if "index.html" not in files:
        raise ValueError(f"Generated site has no index.html: {directory}")
    return files


def normalized(name, content, source):
    if not name.endswith(".map"):
        return content
    try:
        data = json.loads(content)
    except (ValueError, UnicodeDecodeError):
        return content
    if not isinstance(data, dict) or data.get("version") != 3:
        return content
    if not isinstance(data.get("sources"), list) or not all(isinstance(s, str) for s in data["sources"]):
        return content

    def normalize_path(value):
        roots = (source.absolute(), source.resolve())
        for prefix in (prefix for root in roots for prefix in (root.as_uri(), str(root))):
            if value.startswith(prefix + "/"):
                value = "<checkout>" + value[len(prefix):]
                break
        return THEME_TEMP.sub("<remote-theme>", value)

    data["sources"] = [normalize_path(value) for value in data["sources"]]
    return json.dumps(data, sort_keys=True, ensure_ascii=True).encode()


def compare_sites(base, head, base_source, head_source, output=None):
    before, after = inventory(base), inventory(head)
    report = {
        "base_count": len(before), "head_count": len(after),
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed": [], "normalized_only": [],
    }
    patches = []
    for name in sorted(before.keys() | after.keys()):
        left, right = before.get(name, b""), after.get(name, b"")
        a = normalized(name, left, base_source)
        b = normalized(name, right, head_source)
        common = name in before and name in after
        if common and left == right:
            continue
        if common and a == b:
            report["normalized_only"].append(name)
            continue
        if common:
            report["changed"].append(name)
        try:
            patch = list(difflib.unified_diff(
                a.decode("utf-8").splitlines(keepends=True),
                b.decode("utf-8").splitlines(keepends=True),
                fromfile=f"base/{name}", tofile=f"head/{name}",
            ))
            for line in patch:
                patches.append(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n")
            if not patch:
                action = "Added" if name in after else "Removed"
                patches.append(f"{action} empty file: {json.dumps(name)}\n")
        except UnicodeDecodeError:
            patches.append(f"Binary file differs: {json.dumps(name)}\n")
    report["status"] = "changed" if any(report[k] for k in ("added", "removed", "changed")) else "unchanged"
    if output:
        output.mkdir(parents=True, exist_ok=True)
        (output / "diff.txt").write_text("".join(patches) or "No generated-output differences.\n")
        manifest = {
            label: {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}
            for label, files in (("base", before), ("head", after))
        }
        (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return report


def render_report(report):
    verdict = {
        "unchanged": "Output unchanged",
        "changed": "Output changes detected - human review required",
        "unavailable": "Comparison unavailable - do not infer equivalence",
    }[report["status"]]
    lines = [
        "## Generated site comparison", "", f"**{verdict}.**", "",
        f"Base: `{report['base_sha']}`", f"Head: `{report['head_sha']}`", "",
    ]
    if report["status"] != "unavailable":
        lines += [
            f"Files: {report['base_count']} base / {report['head_count']} proposed. "
            f"Added: {len(report['added'])}; removed: {len(report['removed'])}; "
            f"changed: {len(report['changed'])}.", "",
        ]
        for key in ("added", "removed", "changed", "normalized_only"):
            names = report[key]
            if names:
                lines += [f"**{key.replace('_', ' ').capitalize()} ({len(names)}):**", "", "```text"]
                for name in names[:40]:
                    display = json.dumps(name, ensure_ascii=True).replace("`", "\\u0060").replace("<", "\\u003c")
                    lines.append(display if len(display) <= 200 else display[:200] + "... (see artifact)")
                if len(names) > 40:
                    lines.append(f"... {len(names) - 40} more; see the full artifact.")
                lines += ["```", ""]
        inputs = report.get("inputs", {})
        if inputs:
            lines += [f"Shared inputs: Ruby `{inputs['ruby']}`, build time/checkout mtimes `{inputs['time']}`, "
                      f"theme `{inputs['theme']}`.", ""]
    lines += [
        "Every published file is inventoried and compared, including feeds, redirects and binary assets. "
        "Only source-map JSON formatting and checkout/remote-theme temporary paths in its `sources` "
        "array are normalized. HTML, CSS, JavaScript and feed contents are not normalized.", "",
        "**Human review remains required:** dependency/release and transitive changes, any output "
        "differences, and further testing. This is evidence for current content, not approval, "
        "automatic merging, or a guarantee about future content/browser behavior.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "compare"))
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--base-source", type=Path)
    parser.add_argument("--head-source", type=Path)
    parser.add_argument("--base-sha")
    parser.add_argument("--head-sha")
    parser.add_argument("--build-status", default="success/success")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.base, args.head, args.output)
        return
    if any(value is None for value in (args.inputs, args.base_source, args.head_source)):
        parser.error("Comparison requires --inputs, --base-source and --head-source")
    if not all(SHA.fullmatch(value or "") for value in (args.base_sha, args.head_sha)):
        parser.error("Comparison requires exact base and head commit SHAs")
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        if args.build_status != "success/success":
            raise ValueError(f"Both builds must succeed; got {args.build_status}")
        report = compare_sites(args.base, args.head, args.base_source, args.head_source, args.output)
        report["inputs"] = json.loads((args.inputs / "inputs.json").read_text())
    except (OSError, ValueError) as error:
        print(f"Comparison unavailable: {error}")
        report = {"status": "unavailable"}
    report.update(base_sha=args.base_sha, head_sha=args.head_sha)
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    text = render_report(report)
    (args.output / "report.md").write_text(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            summary.write(text)
    print(text)
    if report["status"] == "unavailable":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
