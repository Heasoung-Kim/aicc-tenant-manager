# 이 디렉토리 내 모든 ORM 모델 클래스를 자동으로 import합니다.
import pkgutil
import importlib

__all__ = []

for loader, module_name, is_pkg in pkgutil.iter_modules(__path__):
    if module_name == "__init__":
        continue
    module = importlib.import_module(f"{__name__}.{module_name}")
    for attr in dir(module):
        obj = getattr(module, attr)
        if isinstance(obj, type):
            globals()[attr] = obj
            __all__.append(attr)
