#!/usr/bin/env python3
"""platform.py — Cross-platform detection (Termux, Linux, macOS, Windows, Docker/K8s, Cloud)."""

import os
import platform as _plat
import shutil
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Any


@dataclass
class PlatformInfo:
    os_name: str
    arch: str
    python_version: str
    is_termux: bool
    is_wsl: bool
    is_docker: bool
    is_kubernetes: bool
    cloud_provider: str
    linux_distro: str
    shell: str
    home_dir: str
    has_gpu: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _detect_linux_distro() -> str:
    os_release = Path("/etc/os-release")
    if os_release.exists():
        try:
            for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("ID="):
                    return line.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
    return ""


def _detect_cloud() -> str:
    if os.environ.get("AWS_EXECUTION_ENV") or os.environ.get("AWS_REGION"):
        return "aws"
    if os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("K_SERVICE"):
        return "gcp"
    if os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("AZURE_FUNCTIONS_ENVIRONMENT"):
        return "azure"
    return "local"


def detect_platform() -> PlatformInfo:
    """Detect runtime OS, container, Termux, WSL, cloud, and hardware cues."""
    sys_name = _plat.system().lower()
    is_termux = bool(os.environ.get("TERMUX_VERSION") or "com.termux" in os.environ.get("PREFIX", ""))
    is_wsl = False
    if sys_name == "linux":
        try:
            proc_ver = Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
            is_wsl = "microsoft" in proc_ver or "wsl" in proc_ver
        except OSError:
            pass
    is_docker = Path("/.dockerenv").exists() or os.environ.get("DOCKER_CONTAINER") == "1"
    is_k8s = bool(os.environ.get("KUBERNETES_SERVICE_HOST"))
    has_gpu = shutil.which("nvidia-smi") is not None or shutil.which("rocm-smi") is not None
    return PlatformInfo(
        os_name="android-termux" if is_termux else sys_name,
        arch=_plat.machine(),
        python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        is_termux=is_termux,
        is_wsl=is_wsl,
        is_docker=is_docker,
        is_kubernetes=is_k8s,
        cloud_provider=_detect_cloud(),
        linux_distro=_detect_linux_distro() if sys_name == "linux" else "",
        shell=os.environ.get("SHELL") or os.environ.get("COMSPEC", "unknown"),
        home_dir=str(Path.home()),
        has_gpu=has_gpu,
    )
