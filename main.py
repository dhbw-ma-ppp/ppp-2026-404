import argparse
import sys
import subprocess


def run_tests_for(topic: str):
    print(f"\033[34m[STARTUP] Running Tests for \033[95m{topic}\033[0m")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", f"tests/test_{topic}.py", "-x", "-v", "--no-header"]
    )
    if result.returncode != 0:
        print(f"\033[91m[STARTUP] {topic.capitalize()} Tests failed\033[0m")
        return False
    print("\033[92m[STARTUP] Tests passed\033[0m")
    return True


def exit():
    if server is not None:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    server = None
    api_res = False
    data_res = False
    if args.test:
        api_res = run_tests_for("api")
        data_res = run_tests_for("data")

    print("\033[92m[STARTUP] Startup completed\033[0m")
    if not args.test and not api_res or not data_res:
        exit()
    # Start server now
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "movie_api.setup_fastapi:app"])

    try:
        server.wait()
    except KeyboardInterrupt:
        server.terminate()
        server.wait()
