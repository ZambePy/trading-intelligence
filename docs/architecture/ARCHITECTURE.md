# Arquitetura do Sistema - Trading Intelligence

Este documento consolida a arquitetura de software, princípios de design e as fronteiras modulares da plataforma.

---

## 1. Princípios Arquiteturais

1. **Separação entre Processamento Quantitativo e IA:**
   Cálculos matemáticos, médias, volatilidade, canais e sinais são estritamente determinísticos e calculados em Python com código testado unitariamente. O LLM (Claude) nunca inventa números, apenas interpreta saídas estruturadas.
2. **Independência de Provedores de Mercado:**
   O Tryd é a plataforma inicial, mas o núcleo de negócios consome uma interface abstrata (`MarketDataProvider`). É possível plugar arquivos de backtest, simuladores ou outras plataformas sem alterar o motor quantitativo.
3. **Auditoria e Rastreabilidade:**
   Todas as recomendações, análises geradas e chamadas de ferramentas da IA registram timestamp, parâmetros, dados de entrada e versão do prompt.
4. **Segurança no MVP:**
   Sem execução autônoma de ordens em conta real no escopo do MVP.

---

## 2. Camadas do Sistema

| Camada | Diretório | Responsabilidade |
| :--- | :--- | :--- |
| **Layer 1: Market Data** | `integrations/tryd`, `src/.../market_data` | Conexão com feeds, normalização para contratos canônicos e validação temporal. |
| **Layer 2: Database** | `src/.../database` | Persistência de séries temporais (PostgreSQL/TimescaleDB) e histórico de sessões. |
| **Layer 3: Quantitative** | `src/.../quantitative` | Indicadores personalizados, feature engineering, detecção de regimes e geração de sinais. |
| **Layer 4: Risk** | `src/.../risk` | Validação de limites financeiros, drawdown máximo aceitável e status de risco operacional. |
| **Layer 5: AI Copilot** | `src/.../agent` | Orquestração do Claude, schemas de function calling e geração de parecer contextual. |
| **Layer 6: API Backend** | `apps/api` | Endpoints REST e streaming via WebSockets com FastAPI. |
| **Layer 7: Presentation** | `apps/dashboard` | Interface web em React/Next.js com gráficos e painel de controle. |

---

## 3. Fluxo de Processamento de Dados

```text
[Feed Tryd / Simulação]
         │
         ▼
[Normalização & Validação de Candles/Ticks]
         │
         ├──► [Persistência em Banco de Séries Temporais]
         │
         ▼
[Cálculo de Indicadores & Features Quantitativas]
         │
         ▼
[Avaliação de Regras de Sinais & Gestão de Risco]
         │
         ▼
[Geração de Contexto Estruturado em JSON]
         │
         ▼
[Agente Claude (via Tool Use / Function Calling)]
         │
         ▼
[Entrega ao Trader via WebSocket / Dashboard]
```
