#!/usr/bin/env python3
"""Download Hare Code SDK Python runner binary for bundling in wheel."""

from __future__ import annotations

import os
import platform
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

RELEASE_REPO = os.environ.get("HARE_CODE_RELEASE_REPO", "go-hare/hare-code")


def get_cli_version() -> str:
    """Get the SDK runner version to download from environment or default."""
    return os.environ.get("HARE_CODE_CLI_VERSION", "latest")


def get_asset_name() -> str:
    """Return the release asset name for the current platform."""
    system = platform.system()
    machine = platform.machine().lower()

    if system == "Windows" and machine in {"amd64", "x86_64"}:
        return "hare-sdk-python-windows-x64.exe"
    if system == "Linux" and machine in {"amd64", "x86_64"}:
        return "hare-sdk-python-linux-x64-baseline"
    if system == "Linux" and machine in {"aarch64", "arm64"}:
        return "hare-sdk-python-linux-arm64"
    if system == "Darwin" and machine in {"x86_64"}:
        return "hare-sdk-python-darwin-x64"
    if system == "Darwin" and machine in {"arm64"}:
        return "hare-sdk-python-darwin-arm64"

    print(
        f"Unsupported platform for bundled Hare SDK Python runner: {system}/{machine}",
        file=sys.stderr,
    )
    sys.exit(1)


def download_url(version: str, asset_name: str) -> str:
    """Build the download URL for a release asset."""
    if version == "latest":
        return f"https://github.com/{RELEASE_REPO}/releases/latest/download/{asset_name}"
    normalized = version if version.startswith("v") else f"v{version}"
    return f"https://github.com/{RELEASE_REPO}/releases/download/{normalized}/{asset_name}"


def bundle_dir() -> Path:
    """Return the _bundled directory inside the package."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    target = project_root / "src" / "claude_agent_sdk" / "_bundled"
    target.mkdir(parents=True, exist_ok=True)
    return target


def bundle_target_name() -> str:
    """Return the filename used inside the wheel."""
    return "hare-sdk-python.exe" if platform.system() == "Windows" else "hare-sdk-python"


def download_cli() -> None:
    """Download release binary and place it in the package bundle directory."""
    version = get_cli_version()
    asset_name = get_asset_name()
    url = download_url(version, asset_name)
    target_path = bundle_dir() / bundle_target_name()

    print(f"Downloading Hare Code SDK Python runner version: {version}")
    print(f"URL: {url}")
    print(f"Target: {target_path}")

    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            target_path.write_bytes(response.read())
    except urllib.error.HTTPError as exc:
        print(
            f"Failed to download Hare Code SDK Python runner: HTTP {exc.code} for {url}",
            file=sys.stderr,
        )
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Failed to download Hare Code SDK Python runner: {exc}", file=sys.stderr)
        sys.exit(1)

    if platform.system() != "Windows":
        target_path.chmod(0o755)

    size_mb = target_path.stat().st_size / (1024 * 1024)
    print(f"Bundled Hare SDK Python runner at {target_path} ({size_mb:.2f} MB)")


def main() -> None:
    """Main entry point."""
    print("=" * 60)
    print("Hare Code SDK Python Runner Download Script")
    print("=" * 60)
    download_cli()
    print("=" * 60)
    print("SDK runner download and bundling complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
