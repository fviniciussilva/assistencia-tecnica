# ⚡ Sistemix OS & Solucell SP

[![Deploy Status](https://img.shields.io/badge/Deploy-Streamlit_&_Vercel-black?logo=streamlit)](#)
[![Backend](https://img.shields.io/badge/Backend-Supabase_PostgreSQL-3ECF8E?logo=supabase&logoColor=white)](#)
[![Tech Stack](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](#)
[![Frontend](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)](#)
[![Styling](https://img.shields.io/badge/Tailwind_CSS-38B2AC?logo=tailwind-css&logoColor=white)](#)

Este repositório reúne a aplicação **Sistemix OS** (gestão de orçamentos, triagem de bancada, fila de serviços e histórico de atendimentos na nuvem com Python, Streamlit e Supabase) junto à landing page e documentação do ecossistema da **Solucell SP** e **Sistemix Brasil**.

🔗 Teste ao vivo (com Modo Demo): https://sistemix.streamlit.app/ 

---

## 📖 Evolução do Projeto: Bancada, Engenharia de Software e SaaS

O projeto nasceu na prática da assistência técnica móvel com a **Solucell SP**, resolvendo gargalos reais de balcão e bancada — como calcular margens e taxas de maquininha com rapidez, registrar checklists de entrada, enviar orçamentos e avisos de retirada pelo WhatsApp e manter o histórico de serviços prestados.

Com o avanço na graduação em **Análise e Desenvolvimento de Sistemas (ADS)**, a ferramenta evoluiu para o **Sistemix OS**, estruturado como aplicação multi-tenant na nuvem para atender tanto a operação própria quanto outras assistências técnicas por meio da vitrine **Sistemix Brasil**.

---

## 🚀 O que este repositório contém?

### 1. Sistemix OS — Aplicação Web em Python & Streamlit (`bot/`)
- **Autenticação e Conta Individual:** Login e cadastro via e-mail/senha e integração com Google OAuth via **Supabase Auth**, além de **Modo Demonstração (1 clique)** para avaliação sem gravação no banco.
- **Banco de Dados na Nuvem e Isolamento (RLS):** Persistência em **PostgreSQL (Supabase)** com **Row Level Security (RLS)** para isolar o perfil da loja, a fila de bancada, o catálogo importado e o histórico de cada usuário.
- **Busca de Peças, Precificação e WhatsApp:** Consulta rápida no catálogo de peças, calculadora avulsa com margem, mão de obra e taxa de maquininha, modo balcão (ocultando custos internos) e geração de links diretos para o WhatsApp.
- **Triagem, Fila de Bancada e Histórico de OS:** Checklist de entrada, fila de aparelhos em andamento, aviso de aparelho pronto e conclusão de OS movendo o atendimento para o **Histórico de OS** com busca e exportação em `.CSV`.
- **Importador de Planilhas:** Carregamento e mesclagem de tabelas de fornecedores em `.CSV` e `.xlsx` (`pandas` e `openpyxl`).
- **Organização Modular:** Código dividido em `app.py`, `supabase_db.py`, `catalogo_pecas.py` e configurações em `.streamlit/config.toml` e `.streamlit/secrets.toml` (ignorado via `.gitignore`).

### 2. Frontend / Landing Page & Documentação (Raiz)
- Interface web em **HTML5**, **Tailwind CSS** e **JavaScript** (`index.html`, `politica-de-privacidade.html`, `request-form.js`), com identidade visual escura e canais de contato.

---

## 🗂️ Estrutura de Arquivos

```text
├── bot/
│   ├── .streamlit/
│   │   ├── config.toml         # Tema escuro do Streamlit
│   │   └── secrets.toml        # Credenciais Supabase (local / não versionado)
│   ├── app.py                  # Interface principal, autenticação, abas e regras de precificação
│   ├── catalogo_pecas.py       # Base padrão de peças e modelos
│   ├── supabase_db.py          # Conexão Supabase, CRUD multi-tenant e histórico de OS
│   └── requirements.txt        # Dependências Python (streamlit, pandas, openpyxl, supabase)
├── .gitignore
├── index.html
├── politica-de-privacidade.html
├── request-form.js
└── solucell.jpg
⚙️ Como Rodar Localmente
Clone o repositório e acesse a pasta da aplicação:

Bash
git clone [https://github.com/fviniciussilva/assistencia-tecnica.git](https://github.com/fviniciussilva/assistencia-tecnica.git)
cd assistencia-tecnica/bot
Crie e ative um ambiente virtual e instale as dependências:

Bash
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Configure o Supabase:

Crie um projeto no Supabase e execute os scripts SQL das tabelas perfis_lojas, fila_bancada, catalogos_usuarios e historico_os com RLS habilitado.

Crie o arquivo .streamlit/secrets.toml dentro de bot/ com:

Ini, TOML
SUPABASE_URL = "SUA_PROJECT_URL"
SUPABASE_KEY = "SUA_CHAVE_PUBLICAVEL"
Inicie o Sistemix OS:

Bash
streamlit run app.py
🛠️ Stack Tecnológico
Linguagens: Python, SQL, HTML5, CSS3, JavaScript.

Frameworks e Bibliotecas: Streamlit, Supabase (supabase-py), Pandas, OpenPyXL, Tailwind CSS.

Banco de Dados e Cloud: Supabase (PostgreSQL + Auth + RLS), Streamlit Community Cloud, Vercel.

💡 Filosofia do Projeto
"Transformar problemas reais do dia a dia em software funcional, claro e acessível."

Desenvolvido por Fernando Vinícius da Silva — Estudante de Análise e Desenvolvimento de Sistemas (ADS) e técnico em manutenção de dispositivos móveis.
