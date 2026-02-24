import json
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="app/templates")

def _fromjson(val):
    if not val:
        return {}
    try:
        return json.loads(val)
    except Exception:
        return {}

templates.env.filters["fromjson"] = _fromjson
