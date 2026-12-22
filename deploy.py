"""Production ASGI entrypoint: React, Django and authenticated ML on one service."""
import os
import sys
from pathlib import Path
from collections import defaultdict, deque
from time import monotonic
from asgiref.sync import sync_to_async

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'trinetra_backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trinetra_backend.settings')
from django.core.asgi import get_asgi_application
django_app = get_asgi_application()
from rest_framework_simplejwt.authentication import JWTAuthentication
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from trinetra_ml.main import app as ml_app

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
DIST = ROOT / 'trinetra_frontend' / 'dist'
requests_by_user = defaultdict(deque)

@sync_to_async
def authenticate(header):
    auth = JWTAuthentication()
    scheme, token = header.split(' ', 1)
    if scheme.lower() != 'bearer':
        raise ValueError('Invalid auth')
    return auth.get_user(auth.get_validated_token(token)).pk

@app.middleware('http')
async def secure_ml(request: Request, call_next):
    if request.url.path.startswith('/ml/') and request.url.path not in ('/ml/health',):
        try:
            user = await authenticate(request.headers.get('authorization', ''))
        except Exception:
            return JSONResponse({'detail': 'Authentication required'}, status_code=401)
        if request.method == 'POST':
            try:
                size = int(request.headers.get('content-length', '0'))
            except ValueError:
                return JSONResponse({'detail': 'Invalid content length'}, status_code=400)
            if size > 9 * 1024 * 1024:
                return JSONResponse({'detail': 'Request too large'}, status_code=413)
            now = monotonic()
            for uid in list(requests_by_user):
                if not requests_by_user[uid] or requests_by_user[uid][-1] < now - 60:
                    del requests_by_user[uid]
            times = requests_by_user[user]
            while times and times[0] < now - 60:
                times.popleft()
            if len(times) >= 3:
                return JSONResponse({'detail': 'Too many analyses. Try again in a minute.'}, status_code=429)
            times.append(now)
    return await call_next(request)

app.mount('/ml', ml_app)
# Django expects full /api and /admin paths; dispatch without stripping them.
app.mount('/assets', StaticFiles(directory=DIST / 'assets', check_dir=False))
@app.get('/health')
def health():
    return {'status': 'ok'}

@app.get('/{path:path}')
async def frontend(path: str, request: Request):
    if path.split('/')[0] in ('api', 'admin', 'static'):
        return JSONResponse({'detail': 'Not found'}, status_code=404)
    candidate = (DIST / path).resolve()
    if candidate.is_relative_to(DIST) and candidate.is_file():
        return FileResponse(candidate)
    return FileResponse(DIST / 'index.html')

# Preserve Django's original incoming paths, including API POST/PATCH/DELETE.
frontend_app = app
async def app(scope, receive, send):
    if scope['type'] == 'http' and scope.get('path', '').split('/')[1:2] in (['api'], ['admin'], ['static']):
        await django_app(scope, receive, send)
    else:
        await frontend_app(scope, receive, send)
