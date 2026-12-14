"""2022년 원본의 실제 출력을 기대값 파일로 뽑는다(올리기 전에 한 번만).

사용 (저장소 루트, 원본 .venv):
    .\.venv\Scripts\python.exe harness\capture_golden.py <출력 폴더>

- 테스트와 같은 등록부(tests/snapshots.py)와 같은 도구(tests/helpers.py)로 읽는다.
  그래서 테스트가 보는 값과 기대값이 다를 수 없다.
- 테스트 DB는 메모리에 만들고, 항목마다 롤백한다. 원본 DB(bakerydemodb)와 media는 건드리지 않는다.
- 출력 폴더에 파일을 쓴다. 기대값 폴더로 옮기는 일은 사람이 한다(기대값 폴더는 쓰기 금지다).
- 기대값은 「원본이 낸 값」이어야 하므로, 이 스크립트는 앱 코드가 기준 태그(legacy-start)와 같을 때만 돈다.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bakerydemo.settings.dev')

BASELINE_TAG = 'legacy-start'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out_dir = Path(sys.argv[1]).resolve()

    # 1) 앱 코드가 원본(기준 태그)과 같은지 확인한다. 다르면 멈춘다.
    diff = git('diff', BASELINE_TAG, '--stat', '--', 'bakerydemo', 'manage.py', 'requirements.txt', 'requirements')
    if diff.returncode != 0 or diff.stdout.strip():
        sys.exit('앱 코드가 %s와 다르다. 원본이 아닌 코드로는 기대값을 만들지 않는다.\n%s%s'
                 % (BASELINE_TAG, diff.stdout, diff.stderr))
    dirty = git('status', '--porcelain', '--', 'bakerydemo', 'manage.py').stdout.strip()
    if dirty:
        sys.exit('앱 코드에 커밋하지 않은 변경이 있다. 기대값을 만들지 않는다.\n' + dirty)

    import django
    django.setup()
    from django.db import transaction
    from django.test.runner import DiscoverRunner
    import wagtail

    db_path = ROOT / 'bakerydemodb'
    db_before = sha256(db_path) if db_path.exists() else None

    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()
    old = runner.setup_databases()
    try:
        from tests import snapshots
        from tests.helpers import as_plain, case_environment, load_example_data
        load_example_data()

        files = {}
        for spec in snapshots.CASES:
            with transaction.atomic():
                with case_environment() as ctx:
                    value = as_plain(spec['fn'](ctx))
                transaction.set_rollback(True)
            fname = snapshots.FEATURES[spec['feature']][1]
            files.setdefault(fname, {})[spec['key']] = {
                '번호': spec['id'], '설명': spec['title'], '원본_버그': spec['bug'], '값': value}
            print('  %s %s' % (spec['id'], spec['key']))
    finally:
        runner.teardown_databases(old)
        runner.teardown_test_environment()

    out_dir.mkdir(parents=True, exist_ok=True)
    for fname, data in files.items():
        with open(out_dir / (fname + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')

    db_after = sha256(db_path) if db_path.exists() else None
    meta = {
        '기준 태그': BASELINE_TAG,
        '기준 커밋': git('rev-parse', BASELINE_TAG).stdout.strip(),
        '캡처한 코드': git('rev-parse', 'HEAD').stdout.strip(),
        'python': sys.version.split()[0],
        'django': django.get_version(),
        'wagtail': wagtail.__version__,
        '항목 수': sum(len(v) for v in files.values()),
        '원본 DB sha256(전)': db_before,
        '원본 DB sha256(후)': db_after,
        '원본 DB 그대로': db_before == db_after,
    }
    with open(out_dir / '_meta.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    if db_before != db_after:
        sys.exit('원본 DB가 바뀌었다!')


if __name__ == '__main__':
    main()
