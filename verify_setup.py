import sys
import httpx
import pydantic
import fastapi

assert sys.version_info >= (3, 11), f"Need Python 3.11+, got {sys.version}"
print(f"Python {sys.version}")
print(f"httpx {httpx.__version__}")
print(f"pydantic {pydantic.__version__}")
print(f"fastapi {fastapi.__version__}")
print("Setup OK")
