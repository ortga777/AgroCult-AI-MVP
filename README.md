# AgroCult AI MVP

AgroCult AI é o módulo de inteligência agrícola do **Angola Cultiva**: uma plataforma de apoio à decisão que combina dados de parcelas, clima e regras transparentes para produzir sinais de risco e análises de adequação de culturas.

## Estado atual

**MVP 0.2 — backend funcional.**

Fluxo implementado:

`parcela → coordenadas → Open-Meteo → dados meteorológicos → Climate Risk Engine → Crop Suitability Engine → API`

A primeira versão usa regras explícitas e auditáveis. Não é um modelo de ML e não emite ordens autónomas de plantio.

## Stack

- Python + FastAPI
- HTTPX
- Pydantic Settings
- PostgreSQL/PostGIS preparado para a próxima fase
- React + Vite + TypeScript
- Open-Meteo para dados meteorológicos de previsão

## API

- `GET /health`
- `GET /api/v1/parcels`
- `POST /api/v1/parcels`
- `GET /api/v1/parcels/{id}`
- `GET /api/v1/parcels/{id}/weather`
- `GET /api/v1/parcels/{id}/analysis`
- `GET /api/v1/parcels/{id}/risks`
- `GET /api/v1/parcels/{id}/suitability`
- `GET /api/v1/parcels/{id}/climate/history?days=365`
- `GET /api/v1/parcels/{id}/planting-window?crop=maize&days=365`

## Exemplo

Criar uma parcela:

```json
{
  "name": "Parcela piloto",
  "latitude": -8.8383,
  "longitude": 13.2344,
  "area_hectares": 5,
  "crop": "maize"
}
```

Depois consultar `/api/v1/parcels/{id}/analysis`.

## Executar localmente

```bash
cp .env.example .env
docker compose up --build
```

A API ficará em `http://localhost:8000`.

Para desenvolvimento do frontend:

```bash
cd frontend
npm install
npm run dev
```

## Dados

O MVP consulta o Open-Meteo. A documentação atual do serviço expõe previsão horária por coordenadas, incluindo temperatura, precipitação, vento, humidade e ET₀. citeturn0search1

A arquitetura foi desenhada para adicionar dados históricos/climáticos e outras fontes abertas sem acoplar o motor de decisão a um único fornecedor.

## Princípios

1. **Dados antes de IA generativa.**
2. **Regras transparentes antes de ML.**
3. **Incerteza explícita.**
4. **Apoio à decisão, não decisão autónoma.**
5. **Toda análise deve poder ser rastreada até dados e regras.**

> Os resultados agrícolas são sinais de apoio à decisão. A validação agronómica e local continua necessária antes de decisões de produção.

## Próxima fase

- persistência real em PostgreSQL/PostGIS;
- histórico climático persistido;
- janelas de plantio indicativas;
- alertas persistentes;
- integração do dashboard com a API;
- validação com dados agrícolas reais de Angola;
- modelos ML apenas depois de existir uma base de dados suficiente para treino e avaliação.
