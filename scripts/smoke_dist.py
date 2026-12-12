"""Install and exercise both Causift distributions in fresh environments."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from causift import __version__


def verify(archive: Path, directory: Path) -> None:
    """Exercise the installed entry points from outside the checkout."""
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    venv = directory / "venv"
    subprocess.run(
        ["uv", "venv", "--python", sys.executable, str(venv)],
        cwd=directory,
        env=env,
        check=True,
    )
    scripts = venv / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    console = scripts / ("causift.exe" if os.name == "nt" else "causift")
    subprocess.run(
        ["uv", "pip", "install", "--python", str(python), str(archive)],
        cwd=directory,
        env=env,
        check=True,
    )
    subprocess.run(
        ["uv", "pip", "check", "--python", str(python)], cwd=directory, env=env, check=True
    )

    for command in ([str(console)], [str(python), "-m", "causift"]):
        help_text = subprocess.check_output([*command, "--help"], cwd=directory, env=env, text=True)
        version_text = subprocess.check_output(
            [*command, "--version"], cwd=directory, env=env, text=True
        )
        if "usage: causift" not in help_text or version_text != f"causift {__version__}\n":
            raise SystemExit(f"Unexpected CLI output from {archive.name}")

    script = directory / "sample.py"
    script.write_text("import os\nraise SystemExit(int(os.environ['SAMPLE_FLAG']))\n")
    for value in (0, 1):
        subprocess.run(
            [
                str(console),
                "record",
                "-o",
                f"{value}.json",
                "--flag",
                f"SAMPLE_FLAG={value}",
                str(script),
            ],
            cwd=directory,
            env=env,
            check=True,
            timeout=10,
        )
    result = subprocess.run(
        [str(python), "-m", "causift", "diff", "0.json", "1.json"],
        cwd=directory,
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if (
        result.returncode != 1
        or result.stdout != "exit_code: 0 -> 1\nflags.SAMPLE_FLAG: false -> true\n"
    ):
        raise SystemExit(f"Unexpected investigation result from {archive.name}: {result.stderr}")

    print(f"Verified {archive.name}", flush=True)


def main() -> None:
    dist = Path("dist").resolve()
    wheels = list(dist.glob("causift-*.whl"))
    sdists = list(dist.glob("causift-*.tar.gz"))
    if len(wheels) != 1 or len(sdists) != 1:
        raise SystemExit("Expected one Causift wheel and one source archive in dist/")

    for archive in [*wheels, *sdists]:
        with TemporaryDirectory(prefix="causift-smoke-") as directory:
            verify(archive, Path(directory))


if __name__ == "__main__":
    main()
