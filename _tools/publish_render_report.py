import io
import json
import os
import re
import subprocess
import zipfile

from render_comparison import SHA, render_report


MARKER = "<!-- generated-site-comparison -->"


def api(endpoint, method="GET", data=None, binary=False, paginate=False):
    command = ["gh", "api", "--hostname", "github.com", "--method", method, endpoint]
    if paginate:
        command += ["--paginate", "--slurp"]
    if data is not None:
        command += ["--input", "-"]
    result = subprocess.run(command, input=json.dumps(data).encode() if data is not None else None,
                            stdout=subprocess.PIPE, check=True)
    return result.stdout if binary else json.loads(result.stdout)


def current_pull_request(pr, repository, head_sha):
    return (
        pr["state"] == "open" and pr["user"]["login"] == "dependabot[bot]"
        and pr["head"]["repo"] is not None
        and pr["head"]["repo"]["full_name"] == repository
        and pr["head"]["sha"] == head_sha and pr["base"]["ref"] == "preview"
    )


def validate_report(report, pr):
    if report.get("base_sha") != pr["base"]["sha"] or report.get("head_sha") != pr["head"]["sha"]:
        raise ValueError("Artifact does not describe the current PR base and head")
    if report.get("status") not in ("unchanged", "changed", "unavailable"):
        raise ValueError("Unknown comparison status")
    if report["status"] == "unavailable":
        return
    for key in ("base_count", "head_count"):
        if type(report.get(key)) is not int or report[key] < 1:
            raise ValueError("Invalid generated file count")
    for key in ("added", "removed", "changed", "normalized_only"):
        names = report.get(key)
        if not isinstance(names, list) or len(names) > 10000:
            raise ValueError("Invalid file list")
        if not all(isinstance(name, str) and len(name) <= 4096 for name in names):
            raise ValueError("Invalid filename")
    changed = any(report[key] for key in ("added", "removed", "changed"))
    if changed != (report["status"] == "changed"):
        raise ValueError("Comparison status contradicts its file lists")
    if report["base_count"] + len(report["added"]) - len(report["removed"]) != report["head_count"]:
        raise ValueError("File counts contradict the inventory changes")
    inputs = report.get("inputs", {})
    if inputs and (
        set(inputs) != {"ruby", "time", "theme"}
        or not all(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:/@+-]{1,200}", value)
                   for value in inputs.values())
    ):
        raise ValueError("Invalid shared input metadata")


def read_report(archive, pr):
    # Read one bounded JSON member; never extract or execute PR artifacts.
    with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
        if zipped.namelist().count("report.json") != 1 or zipped.getinfo("report.json").file_size > 1_000_000:
            raise ValueError("Missing or oversized JSON report")
        report = json.loads(zipped.read("report.json"))
    validate_report(report, pr)
    return report


def main():
    repository, run_id = os.environ["GITHUB_REPOSITORY"], os.environ["RUN_ID"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) or not run_id.isdigit():
        raise ValueError("Invalid repository/run")
    prefix = f"repos/{repository}"
    run = api(f"{prefix}/actions/runs/{run_id}")
    if (run["event"] != "pull_request" or run["status"] != "completed"
            or run["repository"]["full_name"] != repository
            or not SHA.fullmatch(run["head_sha"])):
        raise ValueError("Expected a completed pull-request run in this repository")
    for linked_pr in run["pull_requests"]:
        number = linked_pr["number"]
        if type(number) is not int or number < 1:
            raise ValueError("Invalid PR number")
        endpoint = f"{prefix}/pulls/{number}"
        pr = api(endpoint)
        if not current_pull_request(pr, repository, run["head_sha"]):
            continue
        artifacts = api(f"{prefix}/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
        artifact_name = f"render-comparison-{run['run_attempt']}"
        matches = [item for item in artifacts if item["name"] == artifact_name and not item["expired"]]
        report = {"status": "unavailable", "base_sha": pr["base"]["sha"], "head_sha": pr["head"]["sha"]}
        if len(matches) == 1:
            artifact = matches[0]
            if artifact["size_in_bytes"] > 30_000_000 or type(artifact["id"]) is not int:
                raise ValueError("Invalid or oversized comparison artifact")
            archive = api(f"{prefix}/actions/artifacts/{artifact['id']}/zip", binary=True)
            report = read_report(archive, pr)
        url = f"https://github.com/{repository}/actions/runs/{run_id}"
        body = (
            f"{MARKER}\n{render_report(report)}\n"
            f"**Build/audit workflow:** `{run['conclusion']}`. "
            f"[Report, exact file hashes and full diffs]({url}#artifacts).\n\n"
            "Check the PR's separate Cloudflare deployment result before merging. "
            "No model was used and no approval or merge was performed."
        )
        comments = [comment for page in api(f"{prefix}/issues/{number}/comments?per_page=100", paginate=True)
                    for comment in page]
        existing = [comment for comment in comments
                    if comment["user"]["login"] == "github-actions[bot]" and MARKER in (comment["body"] or "")]
        latest = api(endpoint)
        if (not current_pull_request(latest, repository, run["head_sha"])
                or latest["base"]["sha"] != pr["base"]["sha"]):
            print("PR advanced; skipping stale report")
            continue
        if existing:
            api(f"{prefix}/issues/comments/{existing[-1]['id']}", "PATCH", {"body": body})
        else:
            api(f"{prefix}/issues/{number}/comments", "POST", {"body": body})
        print(f"Published {report['status']} report for PR {number}, head {pr['head']['sha']}")


if __name__ == "__main__":
    main()
