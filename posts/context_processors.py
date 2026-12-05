from django.conf import settings
def demo_mode(request): return {'demo_mode':settings.DEMO_MODE,'demo_visitante':settings.DEMO_MODE and request.user.is_authenticated and request.user.get_username()=='demonstracao'}
