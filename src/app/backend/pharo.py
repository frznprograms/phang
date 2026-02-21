import subprocess
from pathlib import Path
from loguru import logger
from src.app.utils.schemas import PharokkaConfig


class PharokkaRunner:
    def __init__(self, config: PharokkaConfig) -> None:
        self.config = config

    def _build_command(self):
        cmd = [
            "python",
            "pharokka.py",
            "-i",
            self.config.input,
            "-o",
            self.config.output,
            "-t",
            self.config.threads,
            "--force",
            self.config.force,
        ]
        return cmd

    def run(self):
        cmd = self._build_command()
        Path(self.config.output).mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=self.config.timeout,
            )
        except subprocess.CalledProcessError as e:
            logger.error("Pharokka execution failed.")
            print(f"STDOUT: {e.stdout}")
            print(f"STDERR: {e.stderr}")
