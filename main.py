import sys
import subprocess


def run_tests_for(topic: str):
    print(f"\033[34m[STARTUP] Running Tests for \033[95m{topic}\033[0m")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", f"tests/test_{topic}.py", "-x", "-v", "--no-header"]
    )
    if result.returncode != 0:
        print(f"\033[91m[STARTUP] {topic.capitalize()} Tests failed\033[0m")
        sys.exit(1)
    print("\033[92m[STARTUP] Tests passed\033[0m")


if __name__ == "__main__":
    run_tests_for("api")
    run_tests_for("data")
    print("\033[92m[STARTUP] Startup completed\033[0m")
