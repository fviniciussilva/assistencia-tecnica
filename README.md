# ⚡ Solucell SP & Sistemix OS

[![Deploy Site](https://img.shields.io/badge/Site-solucellsp.com.br-e5a94e?style=flat-square)](https://www.solucellsp.com.br/)
[![Deploy SaaS](https://img.shields.io/badge/SaaS-sistemix.streamlit.app-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://sistemix.streamlit.app/)
[![Backend](https://img.shields.io/badge/Backend-Supabase_PostgreSQL-3ECF8E?style=flat-square&logo=supabase&logoColor=white)](#)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](#)

Repositório oficial unificando duas frentes complementares:

1. **Landing Page Solucell SP (`/` + `assets/`)** — Site oficial em produção na Vercel ([www.solucellsp.com.br](https://www.solucellsp.com.br/)), focado em captação de orçamentos via WhatsApp e SEO local para assistência técnica móvel de smartphones em São Paulo.
2. **Sistemix OS (`bot/`)** — Aplicação web multi-tenant em Python, Streamlit e Supabase ([sistemix.streamlit.app](https://sistemix.streamlit.app/)) para precificação de peças, triagem de bancada, fila de ordens de serviço (OS) e histórico na nuvem.

---

## 🗂️ Arquitetura e Organização do Repositório

```text
assistencia-tecnica/
├── assets/
│   ├── css/
│   │   └── styles.css                  # Design system Preto & Dourado da Solucell SP
│   ├── img/
│   │   └── logo-solucell.jpg           # Avatar otimizado (320x320) para carregamento rápido
│   └── js/
│       └── main.js                     # Menu mobile, FAQ acessível e gerador de orçamento WhatsApp
├── bot/                                # Sistemix OS (Streamlit + Supabase)
│   ├── .streamlit/
│   │   ├── config.toml                 # Tema visual do Streamlit
│   │   └── secrets.toml.example        # Modelo de credenciais locais (secrets.toml real é ignorado)
│   ├── app.py                          # Interface principal, login, precificação e gestão de OS
│   ├── catalogo_pecas.py               # Catálogo base de peças e modelos
│   ├── supabase_db.py                  # Camada de dados Supabase (Auth + CRUD + RLS)
│   └── requirements.txt                # Dependências Python
├── .devcontainer/
│   └── devcontainer.json               # Configuração de container de desenvolvimento
├── .github/
│   └── workflows/
│       └── keep-alive.yml              # GitHub Action para manter o app Streamlit ativo
├── .gitignore                          # Proteção contra versionamento de segredos e caches
├── index.html                          # Página principal Solucell SP (SEO local + Schema JSON-LD)
├── politica-de-privacidade.html        # Política de Privacidade (LGPD) alinhada à marca
├── robots.txt                          # Diretivas de rastreamento para buscadores e bloqueio de /bot/
├── sitemap.xml                         # Mapa XML oficial para indexação no Google Search Console
├── solucell.jpg                        # Banner OpenGraph otimizado (1280x714) para compartilhamento
├── vercel.json                         # Redirecionamentos, headers de segurança e cache na Vercel
└── README.md
```

---

## 🌐 1. Site Institucional — Solucell SP (Vercel)

- **Identidade Visual:** Preto grafite e dourado metálico, alinhada ao Instagram oficial [`@solucellsp`](https://www.instagram.com/solucellsp/).
- **Conversão Direta:** Botão flutuante e CTAs abrindo o WhatsApp oficial em **1 clique**, além de simulador rápido que pré-seleciona o serviço e monta a ficha do aparelho.
- **Performance & SEO Local:** Imagens otimizadas (< 60 KB), dados estruturados `LocalBusiness` (Schema.org JSON-LD), URLs canônicas padronizadas e cobertura explícita das regiões de São Paulo.

Para testar localmente:

```bash
python -m http.server 8000
# Acesse http://localhost:8000
```

---

## 🛠️ 2. Sistemix OS — Gestão de Assistência Técnica (`bot/`)

- **Autenticação Multi-Tenant:** Login via e-mail/senha, Google OAuth (Supabase Auth) e **Modo Demonstração** em 1 clique.
- **Isolamento com RLS:** Tabelas `perfis_lojas`, `fila_bancada`, `catalogos_usuarios` e `historico_os` no PostgreSQL (Supabase).
- **Calculadora e Triagem:** Cálculo automático de margem, mão de obra e taxas de maquininha, modo balcão, importação de planilhas `.csv`/`.xlsx` e disparo de status pelo WhatsApp.

### Como rodar o Sistemix OS localmente

```bash
cd bot
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Crie seu arquivo local de credenciais a partir do exemplo:
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
streamlit run app.py
```

---

## 👤 Autor

Desenvolvido por **Fernando Vinícius da Silva** — Análise e Desenvolvimento de Sistemas (ADS) & Especialista em Manutenção de Dispositivos Móveis (**Solucell SP / Sistemix Brasil**).
