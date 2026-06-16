# 💀 IdentityReaper

**IdentityReaper** é um motor automatizado de Governança de Identidades e Acessos (IGA) desenvolvido em Python. O projeto simula um cenário corporativo real onde os dados do sistema de Recursos Humanos (RH) são cruzados com os privilégios ativos no Active Directory (AD) para identificar e mitigar riscos críticos de segurança e conformidade (IAM).

---

## 🎯 Problemas de Negócio Mitigados

Em auditorias de conformidade (como ISO 27001 e SOC2), o controle do ciclo de vida da identidade (*Joiner, Mover, Leaver*) é crítico. O IdentityReaper atua na detecção automática de:

* **🚨 Contas Órfãs (Ghost Accounts):** Usuários que já foram desligados da empresa no banco do RH, mas que continuam com credenciais ativas e funcionais nos sistemas e redes operacionais.
* **⚠️ Conflito de Interesse / Desvio de Função (SoD - Segregação de Funções):** Usuários que mudaram de departamento (ex: migração do Suporte para o Financeiro), mas acumularam privilégios residuais perigosos do cargo anterior.
* **💤 Contas Inativas (Stale Accounts):** Dispositivos ou identidades que violaram a política de tempo limite de inatividade configurada (ex: mais de 90 dias sem realizar uma autenticação válida).

---

## ⚙️ Diferenciais Arquiteturais (Enterprise-Ready)

* **Parametrização via `config.json`:** Regras de negócio e caminhos de arquivos totalmente isolados do código-fonte.
* **Logs Estruturados:** Substituição de saídas simples por logging profissional nativo (`logging`), gerando arquivos de auditoria com timestamps precisos no padrão SIEM.
* **Relatório Executivo HTML/CSS:** Compilação automática de um dashboard web limpo e responsivo para apresentação direta a gestores e auditores não técnicos.
* **Testes Automatizados:** Cobertura de regras críticas via framework `pytest`, garantindo resiliência lógica antes de deploys em produção.

---

## 🚀 Como Executar o Laboratório

### 1. Clonar o repositório e preparar o ambiente
```bash
git clone [https://github.com/SEU_USUARIO/IdentityReaper.git](https://github.com/SEU_USUARIO/IdentityReaper.git)
cd IdentityReaper
2. Instalar as dependências de desenvolvimento
Bash
pip install pytest
3. Rodar o Motor de Auditoria de IAM
Bash
python reaper_engine.py
Isso irá processar as bases, gerar o arquivo de logs identity_reaper.log, o payload de orquestração ordens_mitigacao.json e o painel visual relatorio_auditoria_iam.html.

4. Executar a Suíte de Testes Unitários
Bash
python -m pytest
📁 Estrutura do Projeto
Plaintext
├── base_rh.json              # Fonte da verdade (Base simulada do RH)
├── active_directory_sim.json # Telemetria de acessos simulada do AD
├── config.json               # Parâmetros de thresholds e caminhos
├── reaper_engine.py          # Core engine do motor de regras de IAM
├── test_reaper.py            # Validações automatizadas (Pytest)
└── README.md                 # Documentação técnica do projeto
