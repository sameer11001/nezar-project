from app.core.infrastructure.database import PostgresDatabase
from app.core.infrastructure.storage import StorageClient
from app.repositories.storage_repository import StorageRepository
from app.repositories.blog_repository import BlogRepository
from app.services.blog_service import BlogService
from app.repositories.service_repository import ServiceRepository
from app.services.service_service import ServiceService
from app.repositories.portfolio_repository import PortfolioRepository
from app.services.portfolio_service import PortfolioService
from app.repositories.testimonial_repository import TestimonialRepository
from app.services.testimonial_service import TestimonialService
from dependency_injector import containers, providers

from app.core.config.settings import settings

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.controllers.blog_public_controller",
            "app.controllers.blog_admin_controller",
            "app.controllers.service_public_controller",
            "app.controllers.service_admin_controller",
            "app.controllers.portfolio_public_controller",
            "app.controllers.portfolio_admin_controller",
            "app.controllers.testimonial_public_controller",
            "app.controllers.testimonial_admin_controller",
        ]
    )
    
    _settings = providers.Configuration()
    _settings.from_dict(settings.model_dump())

    psql = providers.Singleton(
        PostgresDatabase,
        db_url=_settings.postgres_database_url,
    )

    storage_client = providers.Singleton(
        StorageClient,
        endpoint=_settings.minio_endpoint,
        access_key=_settings.minio_access_key,
        secret_key=_settings.minio_secret_key,
        use_ssl=_settings.minio_use_ssl,
        region=_settings.minio_region,
        bucket_name=_settings.minio_bucket_name,
        make_public=_settings.minio_make_public,
    )

    storage_repository = providers.Singleton(
        StorageRepository,
        storage_client=storage_client,
    )

    blog_repository = providers.Factory(
        BlogRepository,
        session=psql.provided.create_session.call(),
    )
    
    blog_service = providers.Factory(
        BlogService,
        blog_repository=blog_repository,
    )

    service_repository = providers.Factory(
        ServiceRepository,
        session=psql.provided.create_session.call(),
    )
    
    service_service = providers.Factory(
        ServiceService,
        service_repository=service_repository,
    )

    portfolio_repository = providers.Factory(
        PortfolioRepository,
        session=psql.provided.create_session.call(),
    )
    
    portfolio_service = providers.Factory(
        PortfolioService,
        portfolio_repository=portfolio_repository,
    )

    testimonial_repository = providers.Factory(
        TestimonialRepository,
        session=psql.provided.create_session.call(),
    )
    
    testimonial_service = providers.Factory(
        TestimonialService,
        testimonial_repository=testimonial_repository,
    )
