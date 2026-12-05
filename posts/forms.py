import hashlib
from django import forms
from django.utils import timezone
from .models import Publicacao

class FotoForm(forms.Form):
    foto=forms.ImageField(help_text='JPG ou PNG, até 5 MB')
    categoria=forms.ChoiceField(choices=Publicacao.CATEGORIAS)
    def clean_foto(self):
        f=self.cleaned_data['foto']
        if f.size>5*1024*1024 or f.image.format not in ('JPEG','PNG'):
            raise forms.ValidationError('A foto deve ser JPG ou PNG, de até 5 MB.')
        if f.image.width*f.image.height>20_000_000: raise forms.ValidationError('Escolha uma imagem menor.')
        return f

class PublicacaoForm(FotoForm):
    legenda=forms.CharField(max_length=2200,widget=forms.Textarea(attrs={'rows':5}))
    data_planejada=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}))
    def clean_data_planejada(self):
        data=self.cleaned_data['data_planejada']
        if data<timezone.localdate(): raise forms.ValidationError('Escolha hoje ou uma data futura.')
        return data

def hash_foto(f):
    f.seek(0); h=hashlib.sha256(f.read()).hexdigest(); f.seek(0); return h
