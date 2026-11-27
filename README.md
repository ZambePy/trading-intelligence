# Trading Intelligence

Plataforma de inteligência quantitativa e suporte à tomada de decisão para traders, integrando dados financeiros em tempo real, indicadores técnicos determinísticos, gerenciamento de risco e agente de IA contextual.

---

## 🎯 Visão Geral do Projeto

O **Trading Intelligence** foi concebido com uma premissa fundamental de engenharia:
> **Separação estrita entre cálculos determinísticos e modelos de linguagem generativos.**

O sistema não utiliza inteligência artificial para inventar preços ou calcular indicadores. O fluxo operacional segue o padrão:
`Dados Confiáveis → Cálculos Determinísticos → Análise Quantitativa → Gestão de Risco → Interpretação por IA (Claude) → Decisão Humana`.

No estágio atual (MVP), o sistema atua como copiloto e dashboard analítico. **Não há execução autônoma de ordens.**

---

## 🏗️ Arquitetura

O projeto adota a arquitetura de **Monólito Modular**:

```mermaid
flowchart TD
    A[Plataforma Tryd] --> B[Tryd Adapter]
    B --> C[Ingestão e Validação de Dados]
    C --> D[(PostgreSQL + TimescaleDB)]
    C --> E[Motor Quantitativo em Python]

    E --> F[Indicadores Personalizados]
    E --> G[Análise de Regime de Mercado]
    E --> H[Motor de Risco]

    F --> I[Avaliação de Sinais]
    G --> I
    H --> I

    I --> J[Orquestrador de IA - Claude]
    J --> K[API FastAPI]
    D --> K

    K --> L[Dashboard / Frontend React]
```

### Componentes Principais

* **`integrations/tryd`**: Camada adaptadora desacoplada para ingestão de cotações e fluxo do Tryd.
* **`src/trading_intelligence/quantitative`**: Núcleo matemático determinístico (Polars, NumPy, TA-Lib).
* **`src/trading_intelligence/risk`**: Regras de gerenciamento de risco, limites de perda e dimensionamento de posição.
* **`src/trading_intelligence/agent`**: Orquestrador com Claude API e Ferramentas (Tool Use via Pydantic).
* **`apps/api`**: Backend assíncrono em FastAPI com suporte a WebSockets para tempo real.
* **`apps/dashboard`**: Frontend para acompanhamento de gráficos, alertas e chat com o copiloto.

---

## 🚀 Como Começar

### Pré-requisitos
* Python 3.12+
* Docker e Docker Compose
* Git

### Configuração do Ambiente

1. Clone o repositório:
   ```bash
   git clone <https://github.com/ZambePy/trading-intelligence.git>
   cd trading-intelligence
   ```

2. Configure as variáveis de ambiente:
   ```bash
   cp .env.example .env
   # Edite o arquivo .env com suas chaves de API e configurações locais
   ```

3. Crie e ative o ambiente virtual Python:
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/macOS:
   source venv/bin/activate
   ```

---

## 📚 Documentação Adicional

* [Arquitetura Detalhada](docs/architecture/ARCHITECTURE.md)
* [Registros de Decisões de Arquitetura (ADRs)](docs/decisions/)
