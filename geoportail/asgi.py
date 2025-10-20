"""
ASGI config for geoportail project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'geoportail.settings')

# Initialiser Django ASGI application
django_asgi_app = get_asgi_application()

# Configuration simple pour le développement
try:
    from channels.routing import ProtocolTypeRouter, URLRouter
    from channels.auth import AuthMiddlewareStack
    import mygeo.routing
    
    application = ProtocolTypeRouter({
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(
            URLRouter(
                mygeo.routing.websocket_urlpatterns
            )
        ),
    })
except ImportError:
    # Fallback si channels n'est pas disponible
    application = django_asgi_app
