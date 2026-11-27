# ADR-001: Adoção de Monólito Modular e Escopo do MVP

* **Status:** Aceito
* **Data:** 2026-11-27
* **Autor:** Equipe de Arquitetura

---

## 1. Contexto

A plataforma de Trading Intelligence precisa conectar-se a feeds de mercado financeiro, calcular indicadores determinísticos sob alta exigência de precisão, suportar um copiloto de inteligência artificial via LLM (Claude API) e servir dados em tempo real para um dashboard web.

Existe o risco comum de:
1. Fragmentar a solução prematuramente em múltiplos microsserviços, gerando sobrecarga de deploy, rede e orquestração.
2. Permitir que o modelo de IA execute cálculos matemáticos ou tome decisões sem base estatística confiável.
3. Tentar implementar envio autônomo de ordens logo no início, gerando riscos financeiros e de compliance antes de validar a fidelidade dos dados.

---

## 2. Decisão

1. **Arquitetura Base:** Adotamos o padrão de **Monólito Modular** em Python 3.12 (FastAPI), mantendo todas as fronteiras de domínio estritamente separadas por pacotes internos.
2. **Separação de Papéis IA vs. Motor Quantitativo:** Toda matemática financeira será calculada por bibliotecas nativas determinísticas (NumPy, Polars, TA-Lib). O Claude atuará exclusivamente como intérprete analítico consumindo ferramentas com tipagem Pydantic.
3. **Escopo do MVP:** O escopo inicial é estritamente de **suporte à tomada de decisão e monitoramento**. Nenhuma ordem será enviada à corretora pelo sistema nesta fase.

---

## 3. Consequências

### Positivas
* Velocidade de desenvolvimento sem complexidade de infraestrutura de rede entre microsserviços.
* Risco zero de alucinação numérica nos preços e indicadores, pois o Claude não calcula valores financeiros.
* Facilidade de testes unitários e reprodutibilidade de backtests.

### Negativas / Desafios Mitigados
* A ingestão de dados em tempo real no mesmo processo da API exige atenção com código assíncrono para não travar o loop de eventos (mitigado com workers assíncronos e Redis quando necessário).
