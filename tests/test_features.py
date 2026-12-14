"""지킬 기능 회귀 테스트 — 「지금 동작」을 지킨다(원본의 버그 포함).

테스트 하나 = notes/keep.md의 한 줄 = tests/snapshots.py의 확인 항목 하나.
기대값은 2022년 원본이 실제로 낸 출력(tests/expected/*.json)이고, 이 파일은 그것을 읽기만 한다.
기대값 파일이 없으면 통과하지 않고 실패한다(「테스트 0개 통과」로 보이지 않게).
"""
from django.test import TestCase

from . import snapshots
from .helpers import GOLDEN_DIR, as_plain, case_environment, load_example_data, load_golden


class GoldenBase(TestCase):
    """예제 데이터를 넣은 테스트 DB(메모리)에서 화면을 읽고 기대값과 견준다."""
    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        load_example_data()

    def check(self, spec):
        golden_file = snapshots.FEATURES[spec['feature']][1]
        golden = load_golden(golden_file)
        if golden is None:
            self.fail('기대값 파일이 없다: %s (2022 원본 출력으로 만들어야 한다)' % (GOLDEN_DIR / (golden_file + '.json')))
        if spec['key'] not in golden:
            self.fail('기대값에 항목이 없다: %s / %s' % (golden_file, spec['key']))
        expected = golden[spec['key']]['값']
        with case_environment() as ctx:
            observed = as_plain(spec['fn'](ctx))
        label = '%s %s' % (spec['id'], spec['title'])
        if spec['bug']:
            label += ' [원본 버그를 지킨다: %s]' % spec['bug']
        self.assertEqual(observed, expected, label)


def _make_test(spec):
    def test(self):
        self.check(spec)
    test.__doc__ = '%s %s' % (spec['id'], spec['title'])
    return test


def _build():
    for fid, (name, _file) in snapshots.FEATURES.items():
        body = {}
        for spec in snapshots.CASES:
            if spec['feature'] != fid:
                continue
            tail = '_orig_bug' if spec['bug'] else ''
            body['test_%s_%s%s' % (spec['id'].lower().replace('-', '_'), spec['key'], tail)] = _make_test(spec)
        cls_name = '%sTests' % fid
        cls = type(cls_name, (GoldenBase,), body)
        cls.__doc__ = '%s %s' % (fid, name)
        cls.__module__ = __name__
        globals()[cls_name] = cls


_build()
