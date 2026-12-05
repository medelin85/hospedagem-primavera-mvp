from datetime import timedelta
from urllib.parse import quote
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, get_user_model
from django.conf import settings
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.http import JsonResponse, FileResponse, HttpResponse, HttpResponseForbidden, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import FotoForm, PublicacaoForm, hash_foto
from .models import Hospedagem, Publicacao

def gerar_legenda(h,categoria):
    modelos={'paisagem':'Manhã de sol e silêncio no campo.', 'quarto':'Um cantinho aconchegante para descansar.', 'atividade':'Descubra experiências e momentos especiais no campo.', 'depoimento':'Compartilhe suas boas lembranças da estadia.'}
    convite={'acolhedor':'Venha descansar', 'descontraido':'Bora conhecer', 'rustico':'Sinta a tranquilidade de'}
    return f'{modelos[categoria]} {convite[h.tom_de_voz]} na {h.nome}, em {h.cidade}!'

def propria(request): return get_object_or_404(Hospedagem,proprietario=request.user,ativa=True)
def visitante(request): return settings.DEMO_MODE and request.user.get_username()=='demonstracao'
@require_POST
def demo(request):
    if not settings.DEMO_MODE: raise Http404
    u=get_object_or_404(get_user_model(),username='demonstracao',is_active=True)
    login(request,u,backend='django.contrib.auth.backends.ModelBackend')
    return redirect('menu')
def contato(h):
    return 'https://wa.me/55'+h.whatsapp+'?text='+quote('Olá, gostaria de saber datas e valores') if h.whatsapp.isdigit() and len(h.whatsapp) in (10,11) else ''

@login_required
def menu(request):
    h=propria(request); return render(request,'posts/menu.html',{'h':h,'whatsapp':contato(h)})

@login_required
@require_POST
def legenda(request):
    h=propria(request); form=FotoForm(request.POST,request.FILES)
    if not form.is_valid(): return JsonResponse({'erro':'A foto deve ser JPG ou PNG, de até 5 MB, e a categoria é obrigatória.'},status=400)
    return JsonResponse({'legenda':gerar_legenda(h,form.cleaned_data['categoria'])})

@login_required
def novo_post(request):
    if request.method=='POST' and visitante(request): return HttpResponseForbidden('Demonstração: registros não podem ser alterados.')
    h=propria(request); form=PublicacaoForm(request.POST or None,request.FILES or None,initial={'data_planejada':timezone.localdate()})
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data; digest=hash_foto(data['foto'])
        if Publicacao.objects.filter(hospedagem=h,foto_hash=digest,data_planejada=data['data_planejada']).exists(): form.add_error('foto','Esta foto já está agendada para esta data.')
        else:
            with transaction.atomic(): Publicacao.objects.create(hospedagem=h,foto_hash=digest,**data)
            messages.success(request,'Publicação salva com sucesso.'); return redirect('calendario')
    return render(request,'posts/novo.html',{'form':form})

@login_required
def calendario(request):
    h=propria(request); hoje=timezone.localdate(); inicio=hoje-timedelta(days=hoje.weekday()); fim=inicio+timedelta(days=6)
    publicacoes=Publicacao.objects.filter(hospedagem=h,data_planejada__range=(inicio,fim))
    return render(request,'posts/calendario.html',{'publicacoes':publicacoes,'inicio':inicio,'fim':fim,'pendentes':publicacoes.filter(status='pendente').count(),'whatsapp':contato(h)})

@login_required
@require_POST
def publicada(request,pk):
    if visitante(request): return HttpResponseForbidden('Demonstração: registros não podem ser alterados.')
    p=get_object_or_404(Publicacao,pk=pk,hospedagem=propria(request)); p.status='publicada'; p.save(update_fields=['status']); messages.success(request,'Status atualizado.'); return redirect('calendario')

@login_required
def foto(request,pk):
    p=get_object_or_404(Publicacao,pk=pk,hospedagem=propria(request)); return FileResponse(p.foto.open('rb'))

@login_required
@require_POST
def contraste(request):
    request.session['alto_contraste']=not request.session.get('alto_contraste',False)
    return redirect('menu')

def health(request):
    Hospedagem.objects.exists()
    return HttpResponse('OK',content_type='text/plain')
