import io, tempfile
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from .models import Hospedagem,Publicacao
from .views import gerar_legenda

class FluxoTest(TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.override=override_settings(MEDIA_ROOT=self.tmp.name); self.override.enable(); self.addCleanup(self.override.disable)
        self.user=get_user_model().objects.create_user(username='demo',password='teste-local-123')
        self.h=Hospedagem.objects.create(proprietario=self.user,nome='Hospedagem Primavera')
    def imagem(self):
        f=io.BytesIO(); Image.new('RGB',(10,10),'green').save(f,'PNG'); return SimpleUploadedFile('paisagem.png',f.getvalue(),content_type='image/png')
    def test_legenda(self):
        self.assertIn('Hospedagem Primavera',gerar_legenda(self.h,'paisagem'))
    @override_settings(DEMO_MODE=True)
    def test_demo(self):
        from django.core.management import call_command
        self.h.nome='Outra hospedagem'; self.h.save()
        call_command('seed_demo',verbosity=0)
        self.assertEqual(self.client.post('/demo/').status_code,302)
        self.assertContains(self.client.get('/calendario/'),'Pendente')
        self.assertEqual(self.client.post('/novo-post/',{}).status_code,403)
        self.assertEqual(self.client.get('/health/').status_code,200)
    def test_fluxo(self):
        self.assertEqual(self.client.get('/menu/').status_code,302)
        self.client.force_login(self.user)
        r=self.client.post('/legenda/',{'foto':self.imagem(),'categoria':'paisagem'}); self.assertEqual(r.status_code,200)
        r=self.client.post('/novo-post/',{'foto':self.imagem(),'categoria':'paisagem','legenda':r.json()['legenda'],'data_planejada':timezone.localdate()}); self.assertEqual(r.status_code,302)
        p=Publicacao.objects.get(); self.assertEqual(p.status,'pendente')
        self.assertContains(self.client.get('/calendario/'),'Pendente')
        self.client.post(f'/publicacao/{p.pk}/publicada/'); p.refresh_from_db(); self.assertEqual(p.status,'publicada')
