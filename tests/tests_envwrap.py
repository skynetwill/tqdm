import os
import sys
from io import StringIO
from subprocess import check_output  # nosec B404

from pytest import mark

from tqdm import tqdm


def env_update(env):
    return {**{k: v for k, v in os.environ.items() if not k.startswith('TQDM_')}, **env}


def repr_getattr_tqdm(attr, **env):
    return check_output(  # nosec B603
        [sys.executable, '-c', f"from tqdm import tqdm; print(repr(tqdm().{attr}), end='')"],
        text=True, env=env_update(env))


@mark.slow
@mark.parametrize('value,expected', [
    ('None', True), ('null', True), ('', False), ('yes', True), ('no', False),
    ('off', False), ('0', False), ('1', True), ('garbage', 'garbage')])
def test_env_disable(value, expected):
    assert repr(expected) == repr_getattr_tqdm('disable', TQDM_DISABLE=value)


@mark.slow
@mark.parametrize('attr,value,expected', [
    ('ncols', '42', 42), ('total', '1e3', 1000.0), ('leave', 'off', False),
    ('colour', 'red', 'red')])
def test_env_types(attr, value, expected):
    assert repr(expected) == repr_getattr_tqdm(attr, **{f'TQDM_{attr}': value})


def test_env_disable_runtime(monkeypatch):
    """`TQDM_DISABLE` is honoured even when set after import (#1526)"""
    monkeypatch.delenv('TQDM_DISABLE', raising=False)

    def disabled():
        with tqdm(file=StringIO()) as t:
            return t.disable

    assert not disabled()
    monkeypatch.setenv('TQDM_DISABLE', '1')
    assert disabled()
    monkeypatch.setenv('TQDM_DISABLE', '0')  # same size, new value
    assert not disabled()
