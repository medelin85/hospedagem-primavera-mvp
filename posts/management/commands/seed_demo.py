import io, hashlib
from PIL import Image, ImageDraw
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from posts.models import Hospedagem, Publicacao
from posts.views import gerar_legenda

class Command(BaseCommand):
    def handle(self,*args,**options):
        if not settings.DEMO_MODE: return
        user,created=get_user_model().objects.get_or_create(username='demonstracao',defaults={'is_staff':False,'is_superuser':False})
        if created: user.set_unusable_password(); user.save()
        h,_=Hospedagem.objects.get_or_create(proprietario=user,defaults={'nome':'Hospedagem Primavera','cidade':'Curvelo'})
        im=Image.new('RGB',(500,260),'#c7dbc9'); d=ImageDraw.Draw(im)
        d.polygon([(0,190),(140,70),(240,180),(380,60),(499,170),(499,259),(0,259)],fill='#315a40')
        d.text((20,230),'Imagem ilustrativa de demonstracao',fill='white')
        f=io.BytesIO(); im.save(f,format='PNG'); data=f.getvalue()
        p,created=Publicacao.objects.get_or_create(hospedagem=h,foto_hash=hashlib.sha256(data).hexdigest(),data_planejada=timezone.localdate(),defaults={'categoria':'paisagem','legenda':gerar_legenda(h,'paisagem'),'status':'pendente'})
        if created or not p.foto: p.foto.save('paisagem-demonstracao.png',ContentFile(data),save=True)
