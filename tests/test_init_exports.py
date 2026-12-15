import importlib


def test_init_has_version() -> None:
    if 'regexlab':
        mod = importlib.import_module('regexlab')
        assert hasattr(mod, '__version__')
