# AgroCult

AgroCult é uma plataforma SaaS de inteligência agrícola para apoiar produtores, organizações e operações agrícolas com dados de parcelas, clima, risco, produção, mercado e logística.

## Arquitetura atual

- API FastAPI
- PostgreSQL + PostGIS
- worker para tarefas assíncronas e atualização automática de alertas
- Alembic para migrations
- React + Vite + TypeScript
- integração com Open-Meteo
- motor de decisão agrícola baseado em regras auditáveis

O sistema é desenvolvido com foco em operação real, segurança, observabilidade, isolamento de dados e evolução incremental.

## Execução local

1. Copie `.env.example` para `.env`.
2. Execute `docker compose up --build`.
3. A API ficará disponível em `http://localhost:8000`.

O Compose executa as migrations antes de iniciar a API e o worker.

Para o frontend: `cd frontend && npm install && npm run dev`.

## Princípios

1. Dados antes de IA generativa.
2. Regras transparentes antes de ML.
3. Incerteza explícita.
4. Apoio à decisão, não decisão autónoma.
5. Toda análise deve poder ser rastreada até dados e regras.
6. Segurança e isolamento de dados são requisitos de produto.

## Evolução SaaS

- organizações e multi-tenancy;
- autenticação e autorização;
- utilizadores e papéis;
- isolamento de dados por organização;
- auditoria;
- observabilidade;
- limites de utilização;
- billing e subscrições;
- ambientes de staging e produção;
- backups e recuperação;
- políticas de segurança e retenção de dados.
