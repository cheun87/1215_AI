"""2022년 원본(태그 legacy-start)이 실제로 낸 출력을 기대값 파일로 기록한다.

한 번만, 사람이 돌린다. 테스트(`manage.py test`)는 기대값을 읽기만 하고 이 스크립트만 쓴다.

사용(저장소 루트에서):
    .\\.venv\\Scripts\\python.exe tests\\record_legacy.py --out <폴더>
    (폴더를 생략하면 tests/expected)

지키는 것:
- 앱 코드가 legacy-start와 같고 Wagtail 2.16 · Django 4.0 · Python 3.10일 때만 쓴다.
- 이미 있는 파일은 덮어쓰지 않는다.
- 기대값은 지금 출력이 아니라 「원본 출력」이므로, 올린 뒤에는 다시 돌리지 않는다.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")
# 기록 중에는 기대값 폴더가 없어도 값은 관찰기로 받는다(비교 실패는 무시한다).
os.environ["LEGACY_EXPECTED_DIR"] = str(ROOT / "tests" / "__no_expected_while_recording__")

EXPECTED_KEYS = ["K%02d" % n for n in range(1, 53)]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "tests" / "expected"))
    out = Path(ap.parse_args().out)

    import django
    django.setup()
    import wagtail

    problems = []
    if sys.version_info[:2] != (3, 10):
        problems.append("Python 3.10이 아니다: %s" % sys.version.split()[0])
    if not wagtail.__version__.startswith("2.16"):
        problems.append("Wagtail 2.16이 아니다: %s" % wagtail.__version__)
    if not django.get_version().startswith("4.0"):
        problems.append("Django 4.0이 아니다: %s" % django.get_version())
    diff = git("diff", "--stat", "legacy-start", "--", "bakerydemo", "manage.py",
               "requirements", "requirements.txt")
    if diff.returncode != 0 or diff.stdout.strip():
        problems.append("앱 코드가 legacy-start와 다르다:\n" + (diff.stdout or diff.stderr))
    if problems:
        sys.exit("원본이 아니라서 기록하지 않는다:\n- " + "\n- ".join(problems))

    from tests import support
    seen = {}

    def observe(key, value, bug):
        seen[key] = {"bug": bug, "value": value}

    support.OBSERVERS.append(observe)

    from django.test.runner import DiscoverRunner
    DiscoverRunner(verbosity=0).run_tests(["tests"])  # 비교 실패(기대값 없음)는 여기서는 무시

    missing = [k for k in EXPECTED_KEYS if k not in seen]
    if missing:
        sys.exit("값을 못 받은 번호가 있어 기록하지 않는다: " + ", ".join(missing))

    out.mkdir(parents=True, exist_ok=True)
    clash = [k for k in seen if (out / (k + ".json")).exists()]
    if clash:
        sys.exit("이미 있는 파일은 덮어쓰지 않는다: " + ", ".join(sorted(clash)))
    for key in sorted(seen):
        (out / (key + ".json")).write_text(
            json.dumps(seen[key], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    head = git("rev-parse", "legacy-start").stdout.strip()
    (out / "_source.json").write_text(json.dumps({
        "출처": "2022년 원본(태그 legacy-start)이 실제로 낸 출력",
        "legacy-start": head, "python": sys.version.split()[0],
        "wagtail": wagtail.__version__, "django": django.get_version(),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("기록한 파일 %d개 → %s" % (len(seen), out))


if __name__ == "__main__":
    main()
