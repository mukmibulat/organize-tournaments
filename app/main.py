from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.exceptions import AuthRequiredError, AccessDeniedError, NotFoundError
from app.seed import init_db
from app.templates import templates

from app.routes.auth import router as auth_router
from app.routes.tournaments import router as tournaments_router

app = FastAPI()

init_db()
app.include_router(auth_router)
app.include_router(tournaments_router)

@app.exception_handler(AuthRequiredError)
def not_logged_in(request:Request, exc: AuthRequiredError):
    response = RedirectResponse('/login', status_code=303)
    response.delete_cookie('session_id')
    return response

@app.exception_handler(AccessDeniedError)
def not_the_right_role(request:Request, exc: AccessDeniedError):
    return templates.TemplateResponse(
        request=request,
        name = 'error.html',
        context = {'code': 403, 'message': 'недостаток прав'},
        status_code = 403
    )

@app.exception_handler(NotFoundError)
def not_found(request:Request, exc: NotFoundError):
    return templates.TemplateResponse(
        request=request,
        name = 'error.html',
        context = {'code': 404, 'message': 'страница не найдена'},
        status_code = 404
    )
