"""
scripts/build_cpp.py

Construit le module natif `apex_core` (cpp/) et le depose dans `cpp/lib/`.

Pourquoi un script plutot qu'un simple appel cmake : sur cette machine,
`cl.exe` n'est PAS dans le PATH (Visual Studio est installe hors des
emplacements par defaut). Ce script localise l'installation via `vswhere`,
capture l'environnement produit par `vcvars64.bat`, puis lance cmake/ninja
dedans - de sorte qu'une seule commande suffise, sans terminal developpeur
prealable.

Sous macOS et Linux, le compilateur du systeme (clang, g++) est deja dans le
PATH : pas d'environnement a capturer, cmake (et ninja s'il est present) sont
pris dans le venv puis dans le PATH. Le module produit est alors un `.so`.

Usage :
    .venv\\Scripts\\python.exe scripts/build_cpp.py [--clean] [--debug]   (Windows)
    .venv/bin/python scripts/build_cpp.py [--clean] [--debug]             (macOS, Linux)
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CPP_DIR = REPO_ROOT / "cpp"
BUILD_DIR = CPP_DIR / "build"
LIB_DIR = CPP_DIR / "lib"


def _find_vcvars() -> Path:
    """Chemin de vcvars64.bat, via vswhere (l'outil officiel de localisation)."""
    program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    vswhere = Path(program_files_x86) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if not vswhere.is_file():
        raise SystemExit(f"vswhere introuvable : {vswhere}\nVisual Studio Build Tools requis.")

    result = subprocess.run(
        [
            str(vswhere), "-products", "*", "-latest",
            "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
            "-property", "installationPath",
        ],
        capture_output=True, text=True, check=True,
    )
    for line in result.stdout.splitlines():
        candidate = Path(line.strip()) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
        if candidate.is_file():
            return candidate
    raise SystemExit(
        "Aucune installation Visual Studio avec le workload C++ (VC.Tools.x86.x64) trouvee."
    )


def _msvc_environment() -> dict[str, str]:
    """
    Environnement complet apres vcvars64.bat.

    `vcvars64.bat` positionne une trentaine de variables (PATH, INCLUDE, LIB,
    ...) ; on ne peut pas les deviner, il faut les lire apres execution. D'ou
    le `&& set` et le parsing : c'est la methode standard, pas un contournement.
    """
    vcvars = _find_vcvars()
    result = subprocess.run(
        f'"{vcvars}" >nul 2>&1 && set',
        shell=True, capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise SystemExit(f"vcvars64.bat a echoue :\n{result.stderr}")

    env: dict[str, str] = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, _, value = line.partition("=")
            env[key] = value
    if "INCLUDE" not in env:
        raise SystemExit("vcvars64.bat n'a pas produit d'environnement MSVC exploitable.")
    return env


def _windows_toolchain() -> tuple[dict[str, str], Path, Path]:
    """Environnement MSVC, cmake et ninja du venv (Windows)."""
    env = _msvc_environment()
    # cmake et ninja sont installes DANS le venv (paquets pip) : on les appelle
    # par leur chemin absolu plutot que de dependre du PATH.
    scripts_dir = Path(sys.executable).parent
    cmake = scripts_dir / "cmake.exe"
    # Le lanceur Scripts/cmake.exe du paquet pip a cesse de fonctionner
    # (code 1 sans aucune sortie, constate le 2026-09-30) alors que le binaire
    # qu'il enveloppe marche : on appelle ce binaire directement s'il existe.
    try:
        import cmake as _cmake_pkg  # noqa: PLC0415
        real = Path(_cmake_pkg.CMAKE_BIN_DIR) / "cmake.exe"
        if real.is_file():
            cmake = real
    except (ImportError, AttributeError):
        pass
    if not cmake.is_file():
        raise SystemExit(f"cmake introuvable dans le venv : {cmake}\nFaire : pip install cmake ninja")
    return env, cmake, scripts_dir / "ninja.exe"


def _posix_toolchain() -> tuple[dict[str, str], Path, Path | None]:
    """macOS, Linux : compilateur du systeme ; cmake et ninja du venv, sinon du PATH (ninja facultatif)."""
    scripts_dir = Path(sys.executable).parent

    def find(name: str) -> Path | None:
        local = scripts_dir / name
        if local.is_file():
            return local
        found = shutil.which(name)
        return Path(found) if found else None

    cmake = find("cmake")
    if cmake is None:
        raise SystemExit("cmake introuvable (venv et PATH).\nFaire : pip install cmake ninja")
    return dict(os.environ), cmake, find("ninja")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true", help="Supprime cpp/build avant de configurer")
    parser.add_argument("--debug", action="store_true", help="Compile en Debug plutot qu'en Release")
    parser.add_argument("--dev-name", default="build_dev",
                        help="Nom du repertoire de --dev sous cpp/ (un second permet de construire pendant que "
                             "le premier est verrouille)")
    parser.add_argument("--dev", action="store_true",
                        help="Construit dans cpp/build_dev/ (module dans cpp/build_dev/lib) sans toucher "
                             "cpp/lib, verrouille par un calcul en cours ; charger avec "
                             "APEX_CPP_LIB_DIR=cpp/build_dev/lib")
    parser.add_argument("--vulkan", action="store_true",
                        help="Construit le backend Vulkan compute (APEX_WITH_VULKAN, SDK : variable VULKAN_SDK). "
                             "Sans cette option, le backend est explicitement desactive.")
    args = parser.parse_args(argv)
    global BUILD_DIR, LIB_DIR
    if args.dev:
        BUILD_DIR = CPP_DIR / args.dev_name
        LIB_DIR = BUILD_DIR / "lib"
    elif os.name != "nt":
        # cpp/build/ est suivi par git avec un cache CMake de Windows, que CMake refuse ailleurs :
        # dossier de construction propre a la plateforme (cpp/build_darwin, cpp/build_linux).
        BUILD_DIR = CPP_DIR / f"build_{sys.platform}"

    if args.clean and BUILD_DIR.exists():
        print(f"[build_cpp] suppression de {BUILD_DIR}")
        shutil.rmtree(BUILD_DIR)

    env, cmake, ninja = _windows_toolchain() if os.name == "nt" else _posix_toolchain()
    build_type = "Debug" if args.debug else "Release"

    import pybind11  # noqa: PLC0415 - dependance de build, pas d'execution

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    LIB_DIR.mkdir(parents=True, exist_ok=True)

    configure = [
        str(cmake), "-S", str(CPP_DIR), "-B", str(BUILD_DIR),
        *(["-G", "Ninja", f"-DCMAKE_MAKE_PROGRAM={ninja}"] if ninja else []),
        f"-DCMAKE_BUILD_TYPE={build_type}",
        f"-DPython_EXECUTABLE={sys.executable}",
        f"-Dpybind11_DIR={pybind11.get_cmake_dir()}",
        f"-DAPEX_LIB_DIR={LIB_DIR.as_posix()}",
        f"-DAPEX_WITH_VULKAN={'ON' if args.vulkan else 'OFF'}",
    ]
    print("[build_cpp] configuration...")
    if subprocess.run(configure, env=env).returncode != 0:
        return 1

    print("[build_cpp] compilation...")
    if subprocess.run([str(cmake), "--build", str(BUILD_DIR), "--parallel"], env=env).returncode != 0:
        return 1

    produced = sorted(LIB_DIR.glob("apex_core*.pyd")) + sorted(LIB_DIR.glob("apex_core*.so"))
    if not produced:
        print(f"[build_cpp] ECHEC : aucun module apex_core (.pyd / .so) produit dans {LIB_DIR}")
        return 1
    for path in produced:
        print(f"[build_cpp] OK -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
