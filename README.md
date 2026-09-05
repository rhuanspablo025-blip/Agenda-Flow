# AgendaFlow

## Arquitetura

- `frontend/`: Next.js 14, pronto para Vercel.
- `backend/`: FastAPI, pronto para Railway e PostgreSQL no Supabase.
- O banco e todos os secrets pertencem somente ao backend.

## Ambientes

Copie os arquivos `.env.example` para `.env.local` no frontend e `.env` no backend. Nunca versione esses arquivos.

| Ambiente | `NEXT_PUBLIC_API_URL` | `FRONTEND_URL` |
| --- | --- | --- |
| Desenvolvimento | URL HTTPS de desenvolvimento da API | URL local do frontend, quando aplicavel |
| Preview | URL HTTPS do deploy Railway de preview | URL HTTPS do preview Vercel |
| Producao | `https://api.agendaflow.com.br` | `https://agendaflow.com.br` |

Na Vercel, configure `NEXT_PUBLIC_API_URL` separadamente para Development, Preview e Production. No Railway, configure `DATABASE_URL`, `JWT_SECRET_KEY`, os tokens Z-API e `FRONTEND_URL` no ambiente correspondente. Para previews, `FRONTEND_URL` pode receber origens separadas por virgula.

## Executar

Frontend:

```bash
cd frontend
npm install
npm run build
npm run dev
```

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

O frontend usa exclusivamente `NEXT_PUBLIC_API_URL` para chamadas HTTP. Configure uma URL HTTPS real em preview/producao; `localhost` e bloqueado durante o build de producao. A API aceita apenas as origens declaradas em `FRONTEND_URL` e nao usa CORS curinga.

No Railway, defina o Start Command como `uvicorn app.main:app --host 0.0.0.0 --port $PORT` e execute `alembic upgrade head` durante o deploy. Programe uma chamada autenticada para `POST /internal/reminders/send` a cada 15 minutos com o header `X-Cron-Secret` igual a `REMINDER_CRON_SECRET`.

## API

- `POST /auth/register` e `POST /auth/login`: criam e autenticam a conta do estabelecimento.
- `/dashboard/*`: servicos, profissionais, disponibilidades e agenda; exige `Authorization: Bearer <token>` e determina o shop exclusivamente pelo token.
- `GET /public/{slug}`: dados publicos do estabelecimento.
- `GET /public/{slug}/slots`: slots de uma data, servico e profissional.
- `POST /public/{slug}/appointments`: cria reserva; retorna `409` quando houver conflito de horario.
- `POST /internal/reminders/send`: processa lembretes Z-API, protegido por `X-Cron-Secret`.

## Dominios

- `agendaflow.com.br`: landing page
- `agendaflow.com.br/login`: login
- `agendaflow.com.br/register`: cadastro
- `agendaflow.com.br/dashboard`: dashboard
- `agendaflow.com.br/{slug}`: pagina publica
- `api.agendaflow.com.br`: FastAPI