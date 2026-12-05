# Hospedagem Primavera — execução do MVP

Python 3.12, Django 5.2, SQLite e Pillow. O gerador utiliza modelos por categoria, sem IA externa; a publicação no Instagram é manual.

1. Instale as dependências: `python -m pip install -r requirements.txt`.
2. Execute `python manage.py migrate` e `python manage.py createsuperuser`.
3. Execute `python manage.py runserver`. No painel `/admin/`, crie uma Hospedagem e associe ao usuário.
4. Acesse a página inicial, entre e crie uma publicação.
5. Execute `python manage.py test` para os testes automatizados.

Para produção, configure chave secreta, hosts, DEBUG=0, HTTPS e armazenamento persistente. Não publique credenciais, dados pessoais ou fotos privadas. A validação externa e a medição de desempenho ainda precisam ser realizadas.
