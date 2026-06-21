from fastapi import FastAPI
from app.controllers.route import register_routers
from app.core.config.container import Container
from app.core.config.middle_wares import register_middlewares
from app.core.exceptions.exception_handlers import register_exception_handlers

main = FastAPI(
    redirect_slashes=False,
    docs_url="/docs",
    openapi_version="3.1.0",
)


register_middlewares(main)
register_exception_handlers(main)
register_routers(main)
