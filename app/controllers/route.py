from fastapi import APIRouter, FastAPI
from app.controllers import auth_controller
from app.controllers import blog_public_controller
from app.controllers import blog_admin_controller
from app.controllers import service_public_controller
from app.controllers import service_admin_controller
from app.controllers import portfolio_public_controller
from app.controllers import portfolio_admin_controller
from app.controllers import testimonial_public_controller
from app.controllers import testimonial_admin_controller

api_router = APIRouter()

@api_router.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok"}


def register_routers(app: FastAPI):
    app.include_router(api_router, prefix="/api")
    app.include_router(auth_controller.router)
    app.include_router(blog_public_controller.router, prefix="/api")
    app.include_router(blog_admin_controller.router, prefix="/api")
    app.include_router(service_public_controller.router, prefix="/api")
    app.include_router(service_admin_controller.router, prefix="/api")
    app.include_router(portfolio_public_controller.router, prefix="/api")
    app.include_router(portfolio_admin_controller.router, prefix="/api")
    app.include_router(testimonial_public_controller.router, prefix="/api")
    app.include_router(testimonial_admin_controller.router, prefix="/api")
