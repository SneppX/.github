#!/usr/bin/env python3
"""Generate reproducible SneppX repository metrics using the ALG CTM scanner."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

SOURCE_LANGUAGES = {
    "C", "C headers", "C++", "C++ headers", "Python", "JavaScript",
    "TypeScript", "Go", "Rust", "Java", "Kotlin", "Swift", "Ruby",
    "PHP", "Shell", "PowerShell", "Batch", "CUDA", "CUDA headers",
    "Assembly", "SQL", "HTML", "CSS", "SCSS",
}
DOC_LANGUAGES = {"Markdown", "reStructuredText"}
CONFIG_LANGUAGES = {"JSON", "YAML", "TOML", "XML", "CMake", "Makefile"}


def tracked_tree_counts(root: Path) -> dict:
    """Count Git-index files, parent directories, and stored object bytes.

    Read object sizes from Git rather than the working tree. This keeps metrics
    stable when files are modified after staging and avoids following symlinks.
    """
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--stage", "-z"],
        check=True, capture_output=True, timeout=30,
    )
    paths = []
    object_ids = []
    for entry in result.stdout.split(b"\\0"):
        if not entry:
            continue
        metadata, separator, raw_path = entry.partition(b"\\t")
        if not separator:
            raise RuntimeError("git ls-files returned a malformed index entry")
        fields = metadata.split()
        if len(fields) != 3:
            raise RuntimeError("git ls-files returned an unexpected index record")
        _mode, object_id, stage = fields
        if stage != b"0":
            raise RuntimeError(
                "cannot measure an index with unresolved merge entries"
            )
        paths.append(raw_path.decode("utf-8", "surrogateescape"))
        object_ids.append(object_id)

    directories = set()
    for relative in paths:
        parent = Path(relative).parent
        while str(parent) not in {".", ""}:
            directories.add(parent.as_posix())
            parent = parent.parent

    total_bytes = 0
    if object_ids:
        sizes = subprocess.run(
            ["git", "-C", str(root), "cat-file", "--batch-check=%(objectsize)"],
            input=b"\\n".join(object_ids) + b"\\n",
            check=True, capture_output=True, timeout=30,
        )
        size_lines = sizes.stdout.splitlines()
        if len(size_lines) != len(object_ids):
            raise RuntimeError("Git returned an incomplete object-size response")
        try:
            total_bytes = sum(int(line) for line in size_lines)
        except ValueError as error:
            raise RuntimeError("Git returned an invalid object size") from error

    return {
        "tracked_files": len(paths),
        "tracked_directories": len(directories),
        "tracked_bytes": total_bytes,
        "unreadable_tracked_files": [],
    }

def collect(root: Path, name: str, scanner) -> dict:
    root = root.resolve()
    tree = tracked_tree_counts(root)
    report = scanner.scan(root)
    languages = report["languages"]

    def aggregate(names: set[str]) -> dict:
        return {
            "files": sum(languages.get(key, {}).get("files", 0) for key in names),
            "physical_lines": sum(languages.get(key, {}).get("loc", 0) for key in names),
            "bytes": sum(languages.get(key, {}).get("bytes", 0) for key in names),
        }

    return {
        "repository": name,
        "path": str(root),
        **tree,
        "ctm": {
            "recognized_text_files": report["files"],
            "recognized_text_directories": report["directories"],
            "physical_text_lines": report["lines_of_code"],
            "recognized_text_bytes": report["bytes"],
            "skipped_binary_or_symlink": report["skipped_binary_or_symlink"],
            "unreadable_files": report["unreadable_files"],
            "skipped_by_reason": report["skipped_by_reason"],
        },
        "source_code": aggregate(SOURCE_LANGUAGES),
        "documentation": aggregate(DOC_LANGUAGES),
        "configuration_and_markup": aggregate(CONFIG_LANGUAGES),
        "languages": languages,
    }


def run_focused_tools(ctm_path: Path, root: Path, name: str, output_dir: Path) -> dict:
    """Run the focused CTM utilities and retain their JSON reports."""
    tools = [
        "ctm_count_functions.py",
        "ctm_count_headers.py",
        "ctm_list_large_files.py",
        "ctm_todo_scan.py",
        "ctm_doc_links.py",
        "ctm_duplicate_files.py",
        "ctm_license_inventory.py",
        "ctm_encoding_report.py",
        "ctm_ignore_audit.py",
    ]
    if name == "sneppx-alg/gh-pages":
        tools = ["ctm_list_large_files.py", "ctm_doc_links.py"]
    results = {}
    for filename in tools:
        tool_path = ctm_path / filename
        report_path = output_dir / name.replace("/", "__") / (filename.removesuffix(".py") + ".json")
        report_path.parent.mkdir(parents=True, exist_ok=True)
        command = [
            sys.executable, str(tool_path), str(root),
            "--format", "json", "--output", str(report_path),
        ]
        if filename == "ctm_list_large_files.py":
            command.extend(["--limit", "25"])
        if filename == "ctm_duplicate_files.py":
            command.extend(["--min-size", "1024"])
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=300, check=False
        )
        if completed.returncode != 0:
            raise RuntimeError(
                f"{filename} failed for {name} (exit {completed.returncode}): "
                f"{completed.stderr[-2000:]}"
            )
        report = json.loads(report_path.read_text(encoding="utf-8"))
        summary = {"report": str(report_path)}
        for key in (
            "functions", "header_files", "source_files", "files_scanned",
            "total", "counts", "links_checked", "broken", "groups",
            "wasted_bytes", "files_with_license_header", "by_spdx",
            "summary", "files_total", "files_included", "files_excluded",
            "count_by_reason", "bytes_by_reason",
        ):
            if key in report:
                value = report[key]
                if key == "groups":
                    summary["duplicate_groups"] = len(value)
                else:
                    summary[key] = value
        if "files" in report and filename == "ctm_list_large_files.py":
            summary["largest_files"] = report["files"][:25]
        results[filename.removesuffix(".py")] = summary
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit SneppX repository tree and physical LOC.")
    parser.add_argument("--ctm-path", required=True, help="Path to ALG ctm_tools/py directory.")
    parser.add_argument("--output-dir", default="audit-output")
    parser.add_argument("--repo", action="append", required=True, metavar="NAME=PATH")
    args = parser.parse_args()

    sys.path.insert(0, str(Path(args.ctm_path).resolve()))
    import ctm

    results = []
    for item in args.repo:
        if "=" not in item:
            parser.error(f"invalid --repo value: {item!r}; expected NAME=PATH")
        name, raw_path = item.split("=", 1)
        root = Path(raw_path).resolve()
        if not root.is_dir():
            raise SystemExit(f"repository directory does not exist: {root}")
        item = collect(root, name, ctm)
        results.append(item)

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    ctm_path = Path(args.ctm_path).resolve()
    focused = {}
    for item in results:
        focused[item["repository"]] = run_focused_tools(
            ctm_path, Path(item["path"]), item["repository"], output / "tools"
        )

    payload = {
        "schema_version": 1,
        "measurement": "SneppX-ALG CTM; physical UTF-8 lines, not logical statements",
        "exclusions": "CTM default ignored directories, known binary suffixes, symlinks, unsupported extensions and undecodable files",
        "repositories": results,
        "focused_tools": focused,
    }
    (output / "metrics.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "# SneppX repository metrics",
        "",
        "Generated by the SneppX-ALG CTM scanner. LOC means physical UTF-8 lines in recognized text files; it includes blank and comment lines.",
        "",
        "| Repository / branch | Tracked files | Tracked folders | Source files | Source physical LOC | Documentation LOC | All recognized text LOC | Tracked bytes |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for item in results:
        lines.append(
            "| {repository} | {tracked_files:,} | {tracked_directories:,} | {src_files:,} | {src_loc:,} | {docs_loc:,} | {all_loc:,} | {tracked_bytes:,} |".format(
                repository=item["repository"],
                tracked_files=item["tracked_files"],
                tracked_directories=item["tracked_directories"],
                src_files=item["source_code"]["files"],
                src_loc=item["source_code"]["physical_lines"],
                docs_loc=item["documentation"]["physical_lines"],
                all_loc=item["ctm"]["physical_text_lines"],
                tracked_bytes=item["tracked_bytes"],
            )
        )
    for item in results:
        lines.extend([
            "",
            f"## {item['repository']} language breakdown",
            "",
            "| Language | Files | Physical LOC | Bytes |",
            "| --- | ---: | ---: | ---: |",
        ])
        for language, values in sorted(
            item["languages"].items(),
            key=lambda pair: pair[1].get("loc", 0),
            reverse=True,
        ):
            lines.append(
                "| {language} | {files:,} | {loc:,} | {bytes:,} |".format(
                    language=language,
                    files=values.get("files", 0),
                    loc=values.get("loc", 0),
                    bytes=values.get("bytes", 0),
                )
            )

    (output / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nFocused CTM tools:")
    for repository, tools in focused.items():
        print(f"  {repository}: " + ", ".join(tools))
        for tool_name, summary in tools.items():
            key = "total" if "total" in summary else "broken" if "broken" in summary else "functions" if "functions" in summary else "duplicate_groups" if "duplicate_groups" in summary else None
            if key:
                print(f"    {tool_name}: {key}={summary[key]}")
    print(f"\nDetailed metrics and focused-tool reports: {output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
