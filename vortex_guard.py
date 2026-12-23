import argparse
import hashlib
import io
import json
import os
import posixpath
import re
import sys
import zipfile
from pathlib import Path

DANGEROUS_EXTENSIONS = {
    ".exe", ".scr", ".pif", ".bat", ".cmd", ".vbs", ".vbe", ".js", ".jse",
    ".wsf", ".wsh", ".ps1", ".psm1", ".msi", ".dll", ".apk", ".jar"
}

SUSPICIOUS_PATTERNS = [
    re.compile(rb"powershell\s+-enc", re.IGNORECASE),
    re.compile(rb"invoke-expression|iex\s*\(", re.IGNORECASE),
    re.compile(rb"base64\.b64decode", re.IGNORECASE),
    re.compile(rb"eval\s*\(\s*__import__", re.IGNORECASE),
    re.compile(rb"discord\.com/api/webhooks", re.IGNORECASE),
]

MAX_TEXT_SCAN_BYTES = 2 * 1024 * 1024  # 2 Mo
DEFAULT_MAX_ZIP_ENTRIES = 500
DEFAULT_MAX_ZIP_UNCOMPRESSED_BYTES = 250 * 1024 * 1024  # 250 Mo
DEFAULT_MAX_ZIP_RATIO = 100.0
DEFAULT_MAX_ZIP_DEPTH = 2


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_allowlist(path: Path | None) -> set[str]:
    if not path or not path.exists():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    return set(data.get("sha256", []))


def is_zip_slip(entry_name: str) -> bool:
    normalized = entry_name.replace("\\", "/")
    if normalized.startswith("/") or normalized.startswith("~"):
        return True
    if re.match(r"^[A-Za-z]:/", normalized):
        return True
    clean = posixpath.normpath(normalized)
    return clean == ".." or clean.startswith("../")


def scan_bytes_for_patterns(data: bytes, label: str, digest: str, findings: list[dict]) -> None:
    if len(data) > MAX_TEXT_SCAN_BYTES:
        return
    for pattern in SUSPICIOUS_PATTERNS:
        if pattern.search(data):
            findings.append({
                "file": label,
                "severity": "MEDIUM",
                "reason": f"Motif suspect detecte: {pattern.pattern.decode('latin1')}",
                "sha256": digest,
            })


def scan_zip_stream(
    source_bytes: bytes,
    archive_label: str,
    allowlist: set[str],
    findings: list[dict],
    limits: dict,
    depth: int = 1,
) -> None:
    if depth > limits["max_depth"]:
        findings.append({
            "file": archive_label,
            "severity": "HIGH",
            "reason": f"ZIP imbrique trop profond (profondeur > {limits['max_depth']})",
            "sha256": sha256_bytes(source_bytes),
        })
        return

    try:
        zf = zipfile.ZipFile(io.BytesIO(source_bytes))
    except zipfile.BadZipFile:
        findings.append({
            "file": archive_label,
            "severity": "MEDIUM",
            "reason": "Archive ZIP corrompue ou invalide",
            "sha256": sha256_bytes(source_bytes),
        })
        return

    with zf:
        infos = zf.infolist()
        if len(infos) > limits["max_entries"]:
            findings.append({
                "file": archive_label,
                "severity": "HIGH",
                "reason": f"Trop d'entrees dans le ZIP ({len(infos)} > {limits['max_entries']})",
                "sha256": sha256_bytes(source_bytes),
            })
            return

        total_uncompressed = 0
        total_compressed = 0

        for info in infos:
            entry_label = f"{archive_label}::{info.filename}"

            if is_zip_slip(info.filename):
                findings.append({
                    "file": entry_label,
                    "severity": "HIGH",
                    "reason": "Tentative de Zip Slip / chemin hors archive",
                    "sha256": sha256_bytes(source_bytes),
                })
                return

            if info.is_dir():
                continue

            total_uncompressed += info.file_size
            total_compressed += max(info.compress_size, 1)

            if total_uncompressed > limits["max_uncompressed_bytes"]:
                findings.append({
                    "file": archive_label,
                    "severity": "HIGH",
                    "reason": "Zip bomb suspectee: taille decompressee maximale depassee",
                    "sha256": sha256_bytes(source_bytes),
                })
                return

            ratio = total_uncompressed / total_compressed
            if total_compressed > 0 and info.compress_size > 0:
                entry_ratio = info.file_size / info.compress_size
                if entry_ratio > limits["max_ratio"] or ratio > limits["max_ratio"]:
                    findings.append({
                        "file": entry_label,
                        "severity": "HIGH",
                        "reason": f"Zip bomb suspectee: ratio de compression trop eleve ({entry_ratio:.1f}x)",
                        "sha256": sha256_bytes(source_bytes),
                    })
                    return

            entry_ext = Path(info.filename).suffix.lower()
            if entry_ext in DANGEROUS_EXTENSIONS:
                findings.append({
                    "file": entry_label,
                    "severity": "HIGH",
                    "reason": f"Extension dangereuse dans ZIP ({entry_ext})",
                    "sha256": sha256_bytes(source_bytes),
                })

            # Lecture bornee pour eviter une decompression massive meme avec un en-tete menteur
            read_budget = min(info.file_size, MAX_TEXT_SCAN_BYTES)
            try:
                with zf.open(info, "r") as member:
                    data = member.read(read_budget + 1)
                    if len(data) > read_budget and info.file_size <= MAX_TEXT_SCAN_BYTES:
                        findings.append({
                            "file": entry_label,
                            "severity": "HIGH",
                            "reason": "Zip bomb suspectee: flux reel superieur a la taille declaree",
                            "sha256": sha256_bytes(source_bytes),
                        })
                        return
            except (RuntimeError, zipfile.BadZipFile, OSError) as exc:
                findings.append({
                    "file": entry_label,
                    "severity": "MEDIUM",
                    "reason": f"Lecture d'entree ZIP impossible: {exc}",
                    "sha256": sha256_bytes(source_bytes),
                })
                continue

            digest = sha256_bytes(data)
            if digest not in allowlist:
                scan_bytes_for_patterns(data, entry_label, digest, findings)

            if entry_ext == ".zip" and len(data) <= limits["max_uncompressed_bytes"]:
                scan_zip_stream(data, entry_label, allowlist, findings, limits, depth=depth + 1)


def scan_directory(target: Path, allowlist: set[str], limits: dict) -> dict:
    findings = []
    scanned_files = 0

    for root, _, files in os.walk(target):
        for name in files:
            file_path = Path(root) / name
            scanned_files += 1
            ext = file_path.suffix.lower()
            digest = sha256_file(file_path)

            if digest in allowlist:
                continue

            if ext in DANGEROUS_EXTENSIONS:
                findings.append({
                    "file": str(file_path),
                    "severity": "HIGH",
                    "reason": f"Extension executable/script a verifier ({ext})",
                    "sha256": digest,
                })

            try:
                size = file_path.stat().st_size
                if ext == ".zip":
                    raw = file_path.read_bytes()
                    scan_zip_stream(raw, str(file_path), allowlist, findings, limits, depth=1)
                elif size <= MAX_TEXT_SCAN_BYTES:
                    content = file_path.read_bytes()
                    scan_bytes_for_patterns(content, str(file_path), digest, findings)
            except OSError as exc:
                findings.append({
                    "file": str(file_path),
                    "severity": "LOW",
                    "reason": f"Lecture impossible: {exc}",
                    "sha256": digest,
                })

    return {
        "target": str(target),
        "scanned_files": scanned_files,
        "findings_count": len(findings),
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Vortex GitHub Guard Scanner")
    parser.add_argument("target", type=Path, help="Dossier a analyser")
    parser.add_argument("--allowlist", type=Path, default=None, help="JSON de hash autorises")
    parser.add_argument("--json-out", type=Path, default=None, help="Fichier de rapport JSON")
    parser.add_argument("--fail-on-high", action="store_true", help="Exit 1 si alerte HIGH")
    parser.add_argument("--max-zip-entries", type=int, default=DEFAULT_MAX_ZIP_ENTRIES)
    parser.add_argument("--max-zip-uncompressed-mb", type=int, default=250)
    parser.add_argument("--max-zip-ratio", type=float, default=DEFAULT_MAX_ZIP_RATIO)
    parser.add_argument("--max-zip-depth", type=int, default=DEFAULT_MAX_ZIP_DEPTH)
    args = parser.parse_args()

    if not args.target.exists():
        print(f"Cible introuvable: {args.target}", file=sys.stderr)
        return 2

    limits = {
        "max_entries": args.max_zip_entries,
        "max_uncompressed_bytes": args.max_zip_uncompressed_mb * 1024 * 1024,
        "max_ratio": args.max_zip_ratio,
        "max_depth": args.max_zip_depth,
    }

    allowlist = load_allowlist(args.allowlist)
    report = scan_directory(args.target, allowlist, limits)

    if args.json_out:
        args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Fichiers analyses: {report['scanned_files']} | Alertes: {report['findings_count']}")
    for item in report["findings"]:
        print(f"[{item['severity']}] {item['file']} -> {item['reason']}")

    if args.fail_on_high and any(f["severity"] == "HIGH" for f in report["findings"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())