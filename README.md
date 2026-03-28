# Plantão Service Pro (PS-Pro)> **⚠️ AVISO IMPORTANTE:** Este sistema **NÃO É UM PAINEL (DASHBOARD)**. O PS-Pro é uma ferramenta de **Workflow Transacional de Missão Crítica**. Enquanto painéis apenas visualizam dados, o PS-Pro gerencia o estado, a custódia e a responsabilidade técnica de operações em tempo real.


O **Plantão Service Pro** é uma plataforma robusta de missão crítica desenvolvida para a gestão e passagem de plantões técnicos. Diferente de um simples painel de visualização, o sistema é uma ferramenta operacional completa que garante a rastreabilidade, continuidade e integridade das informações transferidas entre equipes técnicas em regimes de escala.

## 🚀 O Projeto

O PS-Pro foi desenhado para resolver o problema de perda de informações em turnos críticos. Ele permite que técnicos registrem incidentes, manutenções pendentes e status de infraestrutura de forma estruturada, utilizando uma arquitetura moderna de microserviços para garantir alta disponibilidade e escalabilidade.

### Principais Diferenciais
*   **Não é um Painel:** É um sistema transacional de workflow técnico.
*   **Arquitetura de Microserviços:** Componentes independentes para autenticação, registros de plantão, notificações e relatórios.
*   **Rastreabilidade Total:** Histórico imutável de passagens de turno.
*   **Resiliência:** Design focado em tolerância a falhas.

## 🏗️ Arquitetura

O sistema é composto pelos seguintes microserviços:

1.  **Auth Service:** Gestão de identidade, permissões (RBAC) e sessões.
2.  **Duty Service:** Núcleo do sistema, responsável pela criação, edição e fechamento de plantões.
3.  **Asset Service:** Gerenciamento dos ativos e sistemas monitorados durante o plantão.
4.  **Report Service:** Geração de indicadores de performance (KPIs) e relatórios de incidentes.

## 🛠️ Tecnologias Utilizadas

*   **Backend:**  Python (Flask)
*   **Banco de Dados:** SQLite (Dados relacionais) Com possibilidades de mudança para outros bancos pois o sistema é desenvolvido com SQLAlchemy e BluePrints.
*   **Infraestrutura:** Docker & Docker Compose.

## 📋 Pré-requisitos

*   Docker e Docker Compose
*   Python && Flask (3.13++)
*   Demais dependencias podem ser checadas no Toml