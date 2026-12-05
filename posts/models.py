from django.conf import settings
from django.db import models
from django.utils import timezone

class Hospedagem(models.Model):
    proprietario=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    nome=models.CharField(max_length=150,unique=True)
    cidade=models.CharField(max_length=100,default='Curvelo')
    descricao=models.TextField(blank=True)
    tom_de_voz=models.CharField(max_length=20,choices=[('acolhedor','Acolhedor'),('descontraido','Descontraído'),('rustico','Rústico')],default='acolhedor')
    whatsapp=models.CharField(max_length=15,blank=True)
    ativa=models.BooleanField(default=True)
    def __str__(self): return self.nome

class Publicacao(models.Model):
    CATEGORIAS=[('paisagem','Paisagem'),('quarto','Quarto'),('atividade','Atividade'),('depoimento','Depoimento')]
    STATUS=[('pendente','Pendente'),('publicada','Publicada')]
    hospedagem=models.ForeignKey(Hospedagem,on_delete=models.CASCADE)
    foto=models.ImageField(upload_to='fotos/')
    foto_hash=models.CharField(max_length=64,editable=False)
    categoria=models.CharField(max_length=20,choices=CATEGORIAS)
    legenda=models.TextField(max_length=2200)
    data_planejada=models.DateField(default=timezone.localdate,db_index=True)
    status=models.CharField(max_length=10,choices=STATUS,default='pendente')
    criado_em=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['data_planejada','id']
        constraints=[models.UniqueConstraint(fields=['hospedagem','foto_hash','data_planejada'],name='post_foto_data_unica')]
