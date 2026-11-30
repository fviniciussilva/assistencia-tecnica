# -*- coding: utf-8 -*-
from datetime import datetime
import difflib
import unicodedata
import urllib.parse
import pandas as pd
import streamlit as st
from catalogo_pecas import CATALOGO
from supabase_db import (
    iniciar_supabase,
    carregar_dados_usuario,
    salvar_perfil_loja,
    adicionar_os_bancada,
    concluir_os_para_historico,
    remover_os_bancada,
    salvar_catalogo_usuario,
    verificar_status_assinatura,
)

# 1. Configuração da Página
st.set_page_config(
    page_title="Sistemix OS | Orçamentos, Bancada & Histórico",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Dados do Desenvolvedor
DEV_WHATSAPP = "5511939432371"
DEV_WHATSAPP_EXIBICAO = "(11) 93943-2371"

# 3. Estados da Sessão
if "termo_busca" not in st.session_state:
    st.session_state.termo_busca = ""
if "sb_user" not in st.session_state:
    st.session_state.sb_user = None
if "sb_session" not in st.session_state:
    st.session_state.sb_session = None
if "modo_demo" not in st.session_state:
    st.session_state.modo_demo = False

# 4. CSS Moderno (Tema Dark Slate Profissional Blindado)
css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: #0b1120 !important;
    color: #f1f5f9 !important;
}

section[data-testid="stSidebar"], [data-testid="stSidebarContent"] {
    background-color: #111827 !important;
    border-right: 1px solid #1e293b !important;
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

.stTextInput label, .stNumberInput label, .stSelectbox label, .stSlider label, .stTextArea label, .stRadio label, .stCheckbox label p {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}

div[data-baseweb="input"],
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"],
div[data-baseweb="base-input"] > div,
div[data-baseweb="textarea"],
div[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border-color: #334155 !important;
}

input, textarea, div[data-baseweb="select"] span {
    background-color: transparent !important;
    color: #f8fafc !important;
    -webkit-text-fill-color: #f8fafc !important;
}

input::placeholder, textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}

ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {
    background-color: #1e293b !important;
    color: #f8fafc !important;
}

ul[data-baseweb="menu"] li:hover {
    background-color: #334155 !important;
}

div[data-testid="stNumberInput"] button {
    background-color: #334155 !important;
    color: #f8fafc !important;
    border-color: #475569 !important;
}

.hero-header {
    background: linear-gradient(135deg, #111827 0%, #1e293b 100%);
    border: 1px solid #334155;
    border-left: 5px solid #10b981;
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 18px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
}

.main-title {
    font-size: 1.85rem;
    font-weight: 800;
    color: #ffffff !important;
    margin: 0;
    letter-spacing: -0.02em;
}

.sub-title {
    font-size: 0.92rem;
    color: #94a3b8 !important;
    margin-top: 6px;
    margin-bottom: 0;
}

.produto-card {
    background-color: #111827;
    border: 1px solid #1e293b;
    border-left: 5px solid #10b981;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
    transition: transform 0.15s ease, border-color 0.15s ease;
}

.produto-card:hover {
    transform: translateY(-2px);
    border-color: #3b82f6;
}

.modelo-titulo {
    font-size: 1.15rem;
    font-weight: 800;
    color: #f8fafc !important;
}

.badge-qualidade {
    display: inline-block;
    background-color: rgba(59, 130, 246, 0.15);
    color: #60a5fa !important;
    border: 1px solid rgba(59, 130, 246, 0.35);
    font-size: 0.78rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    margin-left: 8px;
}

.argumento-texto {
    font-size: 0.88rem;
    color: #94a3b8 !important;
    margin-top: 8px;
}

.preco-destaque {
    font-size: 1.45rem;
    color: #34d399 !important;
    font-weight: 800;
    margin: 10px 0 6px 0;
}

.custo-interno {
    font-size: 0.84rem;
    color: #cbd5e1 !important;
    background-color: #1e293b;
    padding: 6px 12px;
    border-radius: 8px;
    border: 1px solid #334155;
    display: inline-block;
    margin-bottom: 10px;
}

.btn-whatsapp {
    display: inline-block;
    background: linear-gradient(90deg, #059669 0%, #10b981 100%);
    color: #ffffff !important;
    text-decoration: none;
    padding: 10px 20px;
    border-radius: 8px;
    font-weight: 700;
    font-size: 0.9rem;
    margin-top: 6px;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
}

.btn-whatsapp:hover {
    background: linear-gradient(90deg, #047857 0%, #059669 100%);
    color: #ffffff !important;
}

div[data-testid="stMetric"] {
    background-color: #111827 !important;
    border: 1px solid #334155 !important;
    border-radius: 12px;
    padding: 14px 18px;
}

div[data-testid="stMetricLabel"] p {
    color: #94a3b8 !important;
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] div {
    color: #f8fafc !important;
    font-weight: 800 !important;
}

div.stButton > button, div.stDownloadButton > button {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
    font-weight: 600 !important;
}

div.stButton > button:hover, div.stDownloadButton > button:hover {
    border-color: #10b981 !important;
    color: #34d399 !important;
}

button[data-baseweb="tab"] p {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}

button[data-baseweb="tab"][aria-selected="true"] p {
    color: #34d399 !important;
}

div[data-testid="stAlert"] {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
}
</style>
"""
st.markdown(css, unsafe_allow_html=True)

# 5. Tela de Autenticação (Login / Cadastro / Google / Demo)
supabase = iniciar_supabase()

query_params = st.query_params
if "code" in query_params and st.session_state.sb_user is None:
    try:
        res_oauth = supabase.auth.exchange_code_for_session({"auth_code": query_params["code"]})
        st.session_state.sb_user = res_oauth.user
        st.session_state.sb_session = res_oauth.session
        st.query_params.clear()
        st.rerun()
    except Exception:
        st.query_params.clear()

if st.session_state.sb_user is None and not st.session_state.modo_demo:
    _, col_login, _ = st.columns([1, 1.4, 1])
    with col_login:
        st.markdown(
            '<div class="hero-header" style="text-align:center; margin-top: 30px;">'
            '<p class="main-title">⚡ SISTEMIX OS</p>'
            '<p class="sub-title">Plataforma de Orçamentos, Triagem & Bancada na Nuvem</p>'
            '</div>',
            unsafe_allow_html=True
        )

        aba_entrar, aba_criar, aba_demo = st.tabs([
            "🔐 Entrar na Conta",
            "🆕 Criar Conta Grátis",
            "⚡ Testar Grátis (Demo)"
        ])

        with aba_entrar:
            email_login = st.text_input("E-mail", key="login_email", placeholder="tecnico@suabancada.com.br")
            senha_login = st.text_input("Senha", type="password", key="login_senha", placeholder="••••••••")

            if st.button("🚀 Entrar no Sistema", use_container_width=True, type="primary"):
                try:
                    res = supabase.auth.sign_in_with_password({"email": email_login, "password": senha_login})
                    st.session_state.sb_user = res.user
                    st.session_state.sb_session = res.session
                    st.session_state.modo_demo = False
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao entrar: verifique e-mail e senha. ({e})")

            st.divider()
            try:
                oauth_data = supabase.auth.sign_in_with_oauth({
                    "provider": "google",
                    "options": {"redirect_to": "http://localhost:8501"}
                })
                st.markdown(
                    f'<a href="{oauth_data.url}" target="_self" class="btn-whatsapp" '
                    f'style="display:block; text-align:center; background: linear-gradient(90deg, #2563eb 0%, #3b82f6 100%);">'
                    f'🔵 Entrar com Conta Google</a>',
                    unsafe_allow_html=True
                )
            except Exception:
                pass

        with aba_criar:
            email_cad = st.text_input("Seu melhor E-mail", key="cad_email", placeholder="contato@sualoja.com.br")
            senha_cad = st.text_input("Crie uma Senha (mín. 6 dígitos)", type="password", key="cad_senha")
            if st.button("✅ Criar Minha Conta", use_container_width=True):
                try:
                    res = supabase.auth.sign_up({"email": email_cad, "password": senha_cad})
                    if res.session:
                        st.session_state.sb_user = res.user
                        st.session_state.sb_session = res.session
                        st.session_state.modo_demo = False
                        st.rerun()
                    else:
                        st.success("Conta criada! Verifique seu e-mail ou faça login na aba ao lado.")
                except Exception as e:
                    st.error(f"Não foi possível criar a conta: {e}")

        with aba_demo:
            st.info(
                "👋 **Quer conhecer o sistema sem cadastro?**\n\n"
                "Explore todas as ferramentas agora mesmo com um catálogo completo de peças, "
                "ordens de serviço em bancada e histórico de atendimentos concluídos."
            )
            if st.button("⚡ Entrar no Modo Demonstração (1 Clique)", use_container_width=True, type="primary"):
                st.session_state.modo_demo = True
                st.session_state.dados_carregados = False
                st.rerun()

    st.stop()

# 6. Carregamento dos Dados (Nuvem ou Modo Demo)
is_demo = st.session_state.modo_demo
user_id = None if is_demo else st.session_state.sb_user.id
user_email = "Visitante (Modo Demo)" if is_demo else st.session_state.sb_user.email

# Verificação de Assinatura / Trial para Contas Reais
status_conta = {"ativo": True, "plano": "demo", "dias_restantes": 999, "mensagem": "⚡ Modo Demonstração"}
if not is_demo and user_id:
    status_conta = verificar_status_assinatura(user_id, user_email)

if "dados_carregados" not in st.session_state or not st.session_state.dados_carregados:
    if is_demo:
        st.session_state.perfil_loja = {
            "nome_loja": "ASSISTÊNCIA DEMO — SISTEMIX",
            "whatsapp_loja": "(11) 93943-2371",
            "garantia_padrao": "90 dias",
            "prazo_padrao": "No mesmo dia (2h a 4h)",
            "mao_de_obra": 120.0,
            "margem_peca": 25,
            "taxa_cartao": 5.0,
        }
        st.session_state.fila_bancada = [
            {"id": "demo-1", "cliente": "Carlos Andrade (Exemplo)", "whatsapp": "11988887777", "aparelho": "iPhone 12 Preto", "defeito": "Troca de tela OLED"},
            {"id": "demo-2", "cliente": "Mariana Silva (Exemplo)", "whatsapp": "11977776666", "aparelho": "Galaxy A54", "defeito": "Troca de frontal com aro"},
        ]
        st.session_state.historico_os = [
            {
                "id": "hist-demo-1",
                "cliente": "Lucas Ferreira",
                "whatsapp": "11966665555",
                "aparelho": "iPhone 11 Branco 128GB",
                "defeito_relatado": "Display trincado após queda",
                "servico_realizado": "Troca de Tela OLED VIVID + Película",
                "valor_cobrado": 480.00,
                "forma_pagamento": "Pix ou Dinheiro",
                "garantia": "90 dias",
                "concluido_em": "2026-11-28T16:40:00",
            },
            {
                "id": "hist-demo-2",
                "cliente": "Beatriz Costa",
                "whatsapp": "11955554444",
                "aparelho": "Moto G22 Azul",
                "defeito_relatado": "Não carrega",
                "servico_realizado": "Troca de Subplaca / Conector Tipo-C",
                "valor_cobrado": 160.00,
                "forma_pagamento": "Pix, Dinheiro ou Cartão",
                "garantia": "90 dias",
                "concluido_em": "2026-11-29T11:15:00",
            },
        ]
        st.session_state.origem_catalogo = "Catálogo Padrão (Demo)"
        st.session_state.catalogo_ativo = CATALOGO.copy()
    else:
        dados_nuvem = carregar_dados_usuario(user_id, CATALOGO)
        st.session_state.perfil_loja = dados_nuvem["perfil"]
        st.session_state.fila_bancada = dados_nuvem["fila"]
        st.session_state.historico_os = dados_nuvem["historico"]
        st.session_state.origem_catalogo = dados_nuvem["origem_catalogo"]
        st.session_state.catalogo_ativo = dados_nuvem["catalogo"]
    st.session_state.dados_carregados = True

perfil_atual = st.session_state.perfil_loja

# 7. Funções Utilitárias & Busca Inteligente
def brl_to_float(valor_str: str) -> float:
    return float(str(valor_str).replace(".", "").replace(",", "."))

def float_to_brl(valor: float) -> str:
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def limpar_telefone(tel: str) -> str:
    digitos = "".join(filter(str.isdigit, tel))
    if not digitos:
        return ""
    if not digitos.startswith("55") and len(digitos) <= 11:
        digitos = "55" + digitos
    return digitos

def formatar_data_br(iso_str: str) -> str:
    if not iso_str:
        return "-"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%d/%m/%Y às %H:%M")
    except Exception:
        return str(iso_str)[:16]

def normalizar_texto(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode("utf-8")
    texto = texto.lower().strip()
    correcoes = {
        "ifone": "iphone",
        "samsug": "samsung",
        "sansung": "samsung",
        "xaiomi": "xiaomi",
        "xiomi": "xiaomi",
        "motorolla": "motorola",
        "motog": "moto g",
        "motoe": "moto e",
    }
    for errado, certo in correcoes.items():
        texto = texto.replace(errado, certo)
    return texto

def buscar_modelos_eficaz(catalogo_dict: dict, consulta: str, marca_filtrada: str) -> tuple[list, str | None]:
    busca_norm = normalizar_texto(consulta)
    if not busca_norm:
        return [], None

    palavras_busca = busca_norm.split()
    busca_compacta = busca_norm.replace(" ", "")
    resultados = []

    for modelo, opcoes in catalogo_dict.items():
        modelo_norm = normalizar_texto(modelo)
        modelo_compacto = modelo_norm.replace(" ", "")

        for opcao in opcoes:
            if marca_filtrada != "Todas" and marca_filtrada.lower() not in opcao["marca"].lower():
                continue

            texto_completo = f"{modelo_norm} {normalizar_texto(opcao['tipo'])} {normalizar_texto(opcao['marca'])}"
            todas_palavras_batem = all(p in texto_completo for p in palavras_busca)
            match_compacto = busca_compacta in modelo_compacto or modelo_compacto in busca_compacta

            if todas_palavras_batem or match_compacto:
                resultados.append((modelo.upper(), opcao))

    if resultados:
        sugestao = busca_norm.upper() if busca_norm != consulta.strip().lower() else None
        return resultados, sugestao

    modelos_unicos = list({normalizar_texto(m) for m in catalogo_dict.keys()})
    parecidos = difflib.get_close_matches(busca_norm, modelos_unicos, n=3, cutoff=0.58)

    if parecidos:
        for modelo, opcoes in catalogo_dict.items():
            if normalizar_texto(modelo) in parecidos:
                for opcao in opcoes:
                    if marca_filtrada == "Todas" or marca_filtrada.lower() in opcao["marca"].lower():
                        resultados.append((modelo.upper(), opcao))
        return resultados, parecidos[0].upper()

    return [], None

# 8. Barra Lateral (Configurações da Loja Salvas na Conta)
with st.sidebar:
    st.markdown(f"👤 **{user_email}**")
    if not is_demo:
        st.info(status_conta["mensagem"])
        if status_conta["plano"] == "trial":
            msg_upgrade = urllib.parse.quote(
                f"Olá Fernando! Estou testando o Sistemix OS ({user_email}) e quero assinar o Plano Pro (R$ 49,90/mês)."
            )
            st.link_button(
                "🚀 Assinar Plano Pro (R$ 49,90)",
                f"https://wa.me/{DEV_WHATSAPP}?text={msg_upgrade}",
                use_container_width=True,
            )

    texto_sair = "🔙 Sair do Demo / Criar Conta" if is_demo else "🚪 Sair da Conta"
    if st.button(texto_sair, use_container_width=True):
        if not is_demo:
            supabase.auth.sign_out()
        for chave in ["sb_user", "sb_session", "modo_demo", "dados_carregados", "perfil_loja", "fila_bancada", "historico_os", "catalogo_ativo"]:
            st.session_state.pop(chave, None)
        st.rerun()

    st.divider()
    st.markdown("#### 🏪 Identidade da Assistência")
    nome_loja = st.text_input("Nome da Loja", value=perfil_atual.get("nome_loja", "SISTEMIX ASSISTÊNCIA"))
    whatsapp_loja = st.text_input("WhatsApp da Loja", value=perfil_atual.get("whatsapp_loja", "(11) 93943-2371"))
    opcoes_garantia = ["90 dias", "6 meses", "1 ano", "30 dias"]
    garantia_salva = perfil_atual.get("garantia_padrao", "90 dias")
    idx_garantia = opcoes_garantia.index(garantia_salva) if garantia_salva in opcoes_garantia else 0
    garantia_padrao = st.selectbox("Garantia Padrão", opcoes_garantia, index=idx_garantia)
    prazo_padrao = st.text_input("Prazo de Entrega", value=perfil_atual.get("prazo_padrao", "No mesmo dia (2h a 4h)"))

    st.divider()
    st.markdown("#### 💰 Cálculo de Preço")
    mao_de_obra = st.number_input("Mão de Obra (R$)", min_value=0.0, value=float(perfil_atual.get("mao_de_obra", 120.0)), step=10.0)
    margem_peca = st.slider("Margem sobre Peça (%)", min_value=0, max_value=150, value=int(perfil_atual.get("margem_peca", 25)), step=5)
    taxa_cartao = st.slider("Taxa Maquininha (%)", min_value=0.0, max_value=25.0, value=float(perfil_atual.get("taxa_cartao", 5.0)), step=0.5)

    if st.button("💾 Salvar Configurações na Nuvem", use_container_width=True):
        if is_demo:
            st.warning("⚠️ No Modo Demo as alterações não ficam salvas. Crie uma conta grátis para salvar!")
        else:
            novos_dados = {
                "nome_loja": nome_loja,
                "whatsapp_loja": whatsapp_loja,
                "garantia_padrao": garantia_padrao,
                "prazo_padrao": prazo_padrao,
                "mao_de_obra": mao_de_obra,
                "margem_peca": margem_peca,
                "taxa_cartao": taxa_cartao,
            }
            salvar_perfil_loja(user_id, novos_dados)
            st.session_state.perfil_loja = novos_dados
            st.success("✅ Configurações salvas na sua conta!")

    st.divider()
    modo_balcao = st.toggle(
        "Modo Balcão (Ocultar Custo)",
        value=False,
        help="Esconde o custo do fornecedor e lucro quando o cliente estiver perto."
    )

    filtro_marca = st.selectbox(
        "🎯 Filtrar Fabricante:",
        ["Todas", "Apple", "Motorola", "Samsung", "Xiaomi", "Realme", "Infinix"]
    )

    st.divider()
    msg_venda_dev = (
        "Olá Fernando! Vi o sistema de orçamentos para assistências técnicas "
        "e quero implantar uma versão personalizada na minha loja."
    )
    link_dev = f"https://wa.me/{DEV_WHATSAPP}?text={urllib.parse.quote(msg_venda_dev)}"
    st.info("🚀 **Sistema White-Label para Assistências**")
    st.markdown(f"[📲 Suporte / Implantação: {DEV_WHATSAPP_EXIBICAO}]({link_dev})")

# Bloqueio caso o período de teste ou assinatura da conta real tenha expirado
if not is_demo and not status_conta["ativo"]:
    st.markdown(
        '<div class="hero-header">'
        '<p class="main-title">🔒 Período de Teste / Assinatura Encerrado</p>'
        '<p class="sub-title">Renove seu acesso ao Sistemix OS para continuar usando sua bancada, catálogo e histórico na nuvem.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.warning(f"A conta **{user_email}** não possui dias ativos no momento.")
    st.markdown(
        """
        ### Planos disponíveis para sua assistência técnica
        * **Plano Bancada Mensal:** **R$ 49,90 / mês** *(Pix ou Cartão)*
        * **Plano Loja Anual:** **R$ 39,90 / mês** *(condição especial no pacote anual)*
        """
    )
    msg_renovar = urllib.parse.quote(
        f"Olá Fernando! Meu teste no Sistemix OS venceu ({user_email}) e quero liberar meu acesso."
    )
    st.link_button(
        "💬 Liberar Acesso Agora pelo WhatsApp",
        f"https://wa.me/{DEV_WHATSAPP}?text={msg_renovar}",
        type="primary",
    )
    st.stop()

# 9. Precificação & Argumento Técnico
def calcular_preco_final(custo_peca: float) -> dict:
    peca_com_margem = custo_peca * (1 + margem_peca / 100)
    subtotal = peca_com_margem + mao_de_obra
    divisor_taxa = max(1 - (taxa_cartao / 100), 0.1)
    valor_cliente = subtotal / divisor_taxa
    lucro_liquido = (valor_cliente * (1 - taxa_cartao / 100)) - custo_peca
    return {"valor_cliente": valor_cliente, "lucro_liquido": lucro_liquido}

def obter_argumento_tecnico(tipo_peca: str) -> str:
    t = tipo_peca.lower()
    if "genuina" in t or "original" in t:
        return "Peça original de fábrica: 100% fidelidade de cores, brilho máximo e encaixe perfeito."
    if "oled" in t:
        return "Tecnologia OLED: pretos reais, alto brilho sob o sol e espessura fina original."
    if "vivid" in t and "hd" not in t:
        return "Linha Vivid Premium: cores vibrantes, ótimo contraste e excelente custo-benefício."
    if "jk" in t or "fhd" in t:
        return "Linha Full HD / JK: boa definição de imagem, toque fluido e ótimo equilíbrio."
    if "incell" in t or "hd" in t:
        return "Linha Econômica (Incell/HD): opção acessível com funcionalidade total e garantia."
    if "nacional" in t:
        return "Linha Nacional Homologada: padrão de fábrica com encaixe seguro e alta durabilidade."
    return "Peça testada em bancada com controle de qualidade e garantia da loja."

def montar_link_whatsapp(telefone_cliente_str: str, mensagem: str) -> str:
    tel_limpo = limpar_telefone(telefone_cliente_str)
    texto_codificado = urllib.parse.quote(mensagem)
    if tel_limpo:
        return f"https://wa.me/{tel_limpo}?text={texto_codificado}"
    return f"https://api.whatsapp.com/send?text={texto_codificado}"

# 10. Cabeçalho Principal
st.markdown(
    f'<div class="hero-header">'
    f'<p class="main-title">⚡ {nome_loja} — Painel de Orçamentos</p>'
    f'<p class="sub-title">Base ativa: <strong>{st.session_state.origem_catalogo}</strong> ({len(st.session_state.catalogo_ativo)} modelos) • Garantia: <strong>{garantia_padrao}</strong> • Prazo: <strong>{prazo_padrao}</strong></p>'
    f'</div>',
    unsafe_allow_html=True
)

# 11. Indicadores Rápidos (KPIs)
total_variacoes = sum(len(v) for v in st.session_state.catalogo_ativo.values())
precos_clientes = []
lucros_liquidos = []
for opcoes in st.session_state.catalogo_ativo.values():
    for op in opcoes:
        calc = calcular_preco_final(brl_to_float(op["varejo"]))
        precos_clientes.append(calc["valor_cliente"])
        lucros_liquidos.append(calc["lucro_liquido"])

m1, m2, m3, m4 = st.columns(4)
m1.metric("📱 Modelos Cadastrados", f"{len(st.session_state.catalogo_ativo)}")
m2.metric("🔧 Na Bancada / Concluídos", f"{len(st.session_state.fila_bancada)} / {len(st.session_state.historico_os)}")
m3.metric("💵 Ticket Médio Cliente", f"R$ {float_to_brl(sum(precos_clientes) / max(len(precos_clientes), 1))}")
if modo_balcao:
    m4.metric("🛡️ Garantia", garantia_padrao)
else:
    m4.metric("📈 Lucro Médio / Serviço", f"R$ {float_to_brl(sum(lucros_liquidos) / max(len(lucros_liquidos), 1))}")

st.write("")

# 12. Abas do Sistema
aba_busca, aba_calc, aba_triagem, aba_pronto, aba_historico, aba_importar = st.tabs([
    "🔍 Buscar Peça & Orçamento",
    "🧮 Calculadora Avulsa",
    "📋 Checklist de Entrada (OS)",
    "✅ Aparelho Pronto (WhatsApp)",
    "📜 Histórico de OS",
    "📂 Importar Planilha"
])

# ==================== ABA 1: BUSCA EFICAZ & ENVIO WHATSAPP ====================
with aba_busca:
    st.markdown("**Atalhos de 1 clique:**")
    b1, b2, b3, b4, b5, b6 = st.columns(6)
    if b1.button("iPhone 11", use_container_width=True):
        st.session_state.termo_busca = "iphone 11"
    if b2.button("iPhone 12", use_container_width=True):
        st.session_state.termo_busca = "iphone 12"
    if b3.button("iPhone 13", use_container_width=True):
        st.session_state.termo_busca = "iphone 13"
    if b4.button("Samsung A15", use_container_width=True):
        st.session_state.termo_busca = "a15"
    if b5.button("Moto G22", use_container_width=True):
        st.session_state.termo_busca = "moto g22"
    if b6.button("Telas OLED", use_container_width=True):
        st.session_state.termo_busca = "oled"

    col_busca, col_zap_cliente = st.columns([2, 1])
    with col_busca:
        consulta = st.text_input(
            "🔎 Qual aparelho ou linha você procura?",
            value=st.session_state.termo_busca,
            placeholder="Ex: iPhone 11, 12 oled, Moto G22, Note 11, A54..."
        )
    with col_zap_cliente:
        zap_cliente = st.text_input(
            "📲 WhatsApp do Cliente (Opcional)",
            placeholder="Ex: 11988887777 (vazio = escolher contato)"
        )

    if consulta.strip():
        resultados, sugestao = buscar_modelos_eficaz(st.session_state.catalogo_ativo, consulta, filtro_marca)

        if sugestao:
            st.info(f"💡 Busca inteligente ajustada para: **{sugestao}**")

        if not resultados:
            st.warning(f"Nenhuma peça encontrada para **'{consulta}'**. Use a aba **🧮 Calculadora Avulsa**.")
        else:
            st.success(f"✅ **{len(resultados)} opção(ões) encontrada(s)**")
            linhas_comparativo_wa = []

            for modelo, dados in resultados:
                custo_base = brl_to_float(dados["varejo"])
                calc = calcular_preco_final(custo_base)
                preco_final_str = float_to_brl(calc["valor_cliente"])
                lucro_str = float_to_brl(calc["lucro_liquido"])
                argumento = obter_argumento_tecnico(dados["tipo"])

                msg_orcamento = (
                    f"Olá! Segue o orçamento da *{nome_loja}*:\n\n"
                    f"📱 *Aparelho:* {modelo}\n"
                    f"🔹 *Peça/Qualidade:* {dados['tipo']}\n"
                    f"✨ *Diferencial:* {argumento}\n"
                    f"💵 *Valor Total (Peça + Instalação):* R$ {preco_final_str}\n"
                    f"🛡️ *Garantia:* {garantia_padrao}\n"
                    f"⏱️ *Prazo:* {prazo_padrao}\n\n"
                    f"Podemos agendar o seu atendimento?"
                )
                link_wa = montar_link_whatsapp(zap_cliente, msg_orcamento)
                texto_botao = (
                    f"📲 Enviar direto para {zap_cliente}"
                    if limpar_telefone(zap_cliente)
                    else "📲 Enviar Orçamento no WhatsApp"
                )

                info_interna = (
                    ""
                    if modo_balcao
                    else f'<div class="custo-interno">📦 Custo Peça: R$ {dados["varejo"]} &nbsp;|&nbsp; 📈 Lucro Líquido: <strong>R$ {lucro_str}</strong></div><br>'
                )

                st.markdown(
                    f'<div class="produto-card">'
                    f'<span class="modelo-titulo">📱 {modelo}</span> <span class="badge-qualidade">{dados["marca"]} • {dados["tipo"]}</span>'
                    f'<div class="argumento-texto">💡 {argumento}</div>'
                    f'<div class="preco-destaque">💵 R$ {preco_final_str} <span style="font-size:0.85rem; font-weight:500; color:#94a3b8;">(peça + instalação)</span></div>'
                    f'{info_interna}'
                    f'<a href="{link_wa}" target="_blank" class="btn-whatsapp">{texto_botao}</a>'
                    f'</div>',
                    unsafe_allow_html=True
                )

                linhas_comparativo_wa.append(
                    f"▪️ *{modelo} ({dados['tipo']})* — *R$ {preco_final_str}*\n   _{argumento}_"
                )

            if 2 <= len(resultados) <= 8:
                texto_comparativo = (
                    f"Olá! Para o seu aparelho, temos estas opções disponíveis na *{nome_loja}* "
                    f"(instalação inclusa, garantia de *{garantia_padrao}* e entrega *{prazo_padrao}*):\n\n"
                    + "\n\n".join(linhas_comparativo_wa)
                    + "\n\nQual dessas opções faz mais sentido para você?"
                )
                link_comp = montar_link_whatsapp(zap_cliente, texto_comparativo)
                st.markdown(
                    f'<div style="margin-top: 8px; margin-bottom: 18px;">'
                    f'<a href="{link_comp}" target="_blank" class="btn-whatsapp" style="background: linear-gradient(90deg, #2563eb 0%, #3b82f6 100%);">'
                    f'📊 Enviar Comparativo com Todas as {len(resultados)} Opções no WhatsApp</a>'
                    f'</div>',
                    unsafe_allow_html=True
                )
    else:
        st.info("👆 Clique em um atalho acima ou digite o modelo do aparelho para calcular o orçamento na hora.")

# ==================== ABA 2: CALCULADORA AVULSA ====================
with aba_calc:
    st.subheader("🧮 Calculadora Rápida para Qualquer Serviço")
    col1, col2 = st.columns(2)
    with col1:
        modelo_avulso = st.text_input("Modelo do Aparelho", placeholder="Ex: iPhone 13 Pro Max")
        servico_avulso = st.selectbox(
            "Tipo de Serviço",
            ["Troca de Tela / Display", "Troca de Bateria", "Reparo Conector de Carga", "Desoxidação / Placa", "Software / Desbloqueio"]
        )
        custo_avulso = st.number_input("Custo da Peça no Fornecedor (R$)", min_value=0.0, value=150.0, step=10.0)
        taxa_entrega = st.number_input("Custo Coleta / Entrega (R$)", min_value=0.0, value=0.0, step=5.0)
        zap_avulso = st.text_input("WhatsApp do Cliente (Opcional)", key="zap_avulso", placeholder="Ex: 11988887777")

    resultado_avulso = calcular_preco_final(custo_avulso + taxa_entrega)
    preco_avulso_str = float_to_brl(resultado_avulso["valor_cliente"])
    lucro_avulso_str = float_to_brl(resultado_avulso["lucro_liquido"])

    with col2:
        st.metric("💵 Preço Sugerido ao Cliente", f"R$ {preco_avulso_str}")
        if not modo_balcao:
            st.metric("📈 Seu Lucro Líquido Real", f"R$ {lucro_avulso_str}")

        texto_proposta = (
            f"Olá! Segue a avaliação técnica da *{nome_loja}*:\n\n"
            f"📱 *Aparelho:* {modelo_avulso or 'Smartphone'}\n"
            f"🔧 *Serviço:* {servico_avulso}\n"
            f"💰 *Valor Total:* R$ {preco_avulso_str}\n"
            f"🛡️ *Garantia:* {garantia_padrao}\n"
            f"⏱️ *Prazo:* {prazo_padrao}\n\n"
            f"Podemos confirmar o início do serviço?"
        )
        st.text_area("📋 Prévia da mensagem:", value=texto_proposta, height=180)
        link_wa_avulso = montar_link_whatsapp(zap_avulso, texto_proposta)
        st.markdown(
            f'<a href="{link_wa_avulso}" target="_blank" class="btn-whatsapp">📲 Enviar Orçamento Avulso no WhatsApp</a>',
            unsafe_allow_html=True
        )

# ==================== ABA 3: CHECKLIST DE ENTRADA ====================
with aba_triagem:
    st.subheader("📋 Checklist de Entrada & Triagem Técnica")
    c1, c2 = st.columns(2)
    with c1:
        cliente_nome = st.text_input("Nome do Cliente", key="triagem_cliente", placeholder="Ex: Carlos Andrade")
        zap_triagem = st.text_input("WhatsApp do Cliente", key="triagem_zap", placeholder="Ex: 11988887777")
        aparelho_triagem = st.text_input("Aparelho / Cor / Capacidade", key="triagem_aparelho", placeholder="Ex: Galaxy S23 Preto 256GB")
        relato_cliente = st.text_area("Defeito Relatado pelo Cliente", key="triagem_relato", placeholder="Ex: Tela apagou após queda.")
    with c2:
        st.markdown("**Estado Visual e Funcional na Entrada:**")
        liga = st.checkbox("Aparelho liga / dá sinal de vida", value=True)
        tela_quebrada = st.checkbox("Vidro / Display trincado ou sem imagem", value=True)
        carcaca_empenada = st.checkbox("Aro / Tampa traseira amassada ou trincada", value=False)
        contato_liquido = st.checkbox("Sinais de umidade / oxidação", value=False)
        sem_teste_previo = st.checkbox("Demais funções serão testadas após troca da tela", value=True)

    observacoes = []
    if liga:
        observacoes.append("✅ Liga/vibra")
    if tela_quebrada:
        observacoes.append("⚠️ Tela danificada")
    if carcaca_empenada:
        observacoes.append("⚠️ Carcaça/aro com avaria")
    if contato_liquido:
        observacoes.append("💧 Sinais de líquido")
    if sem_teste_previo:
        observacoes.append("🔒 Funções internas a testar pós-abertura")

    resumo_os = (
        f"📋 *COMPROVANTE DE TRIAGEM — {nome_loja.upper()}*\n"
        f"👤 *Cliente:* {cliente_nome or 'Não informado'}\n"
        f"📱 *Aparelho:* {aparelho_triagem or 'Não informado'}\n"
        f"📝 *Relato:* {relato_cliente or 'Avaliação técnica'}\n"
        f"🔍 *Checklist:* {' | '.join(observacoes)}\n\n"
        f"_Orçamento sujeito à confirmação após análise técnica._"
    )
    st.text_area("📄 Comprovante de Entrada:", value=resumo_os, height=160)
    link_wa_os = montar_link_whatsapp(zap_triagem, resumo_os)
    st.markdown(
        f'<a href="{link_wa_os}" target="_blank" class="btn-whatsapp">📲 Enviar Comprovante de Entrada no WhatsApp</a>',
        unsafe_allow_html=True
    )
    if st.button("💾 Salvar Aparelho na Fila de Bancada", use_container_width=True):
        if is_demo:
            st.session_state.fila_bancada.append({
                "id": f"demo-{len(st.session_state.fila_bancada) + 1}",
                "cliente": cliente_nome or "Cliente",
                "whatsapp": zap_triagem,
                "aparelho": aparelho_triagem or "Smartphone",
                "defeito": relato_cliente or "Manutenção",
            })
            st.success("✅ Salvo na demonstração! Vá na aba '✅ Aparelho Pronto' para testar.")
        else:
            adicionar_os_bancada(
                user_id,
                cliente_nome or "Cliente",
                zap_triagem,
                aparelho_triagem or "Smartphone",
                relato_cliente or "Manutenção",
            )
            st.session_state.dados_carregados = False
            st.success("✅ Aparelho salvo na nuvem! Ele já está disponível na aba '✅ Aparelho Pronto'.")
            st.rerun()

# ==================== ABA 4: APARELHO PRONTO (AVISO DE RETIRADA & CONCLUSÃO) ====================
with aba_pronto:
    st.subheader("✅ Avisar Cliente que o Aparelho Está Pronto")
    st.caption("Envie o aviso no WhatsApp e conclua a OS para registrá-la no Histórico de Atendimentos.")

    cliente_pronto_default = ""
    zap_pronto_default = ""
    aparelho_pronto_default = ""
    servico_pronto_default = ""
    defeito_original_os = ""
    os_id_selecionada = None

    if st.session_state.fila_bancada:
        opcoes_fila = ["Preencher manualmente..."] + [
            f"{item['cliente']} — {item['aparelho']}" for item in st.session_state.fila_bancada
        ]
        selecionado = st.selectbox("📥 Puxar aparelho da bancada:", opcoes_fila)

        if selecionado != "Preencher manualmente...":
            idx = opcoes_fila.index(selecionado) - 1
            dados_os = st.session_state.fila_bancada[idx]
            os_id_selecionada = dados_os.get("id")
            cliente_pronto_default = dados_os["cliente"]
            zap_pronto_default = dados_os["whatsapp"]
            aparelho_pronto_default = dados_os["aparelho"]
            servico_pronto_default = dados_os["defeito"]
            defeito_original_os = dados_os["defeito"]

    c1, c2 = st.columns(2)
    with c1:
        nome_retirada = st.text_input("Nome do Cliente", value=cliente_pronto_default, key="pronto_cliente", placeholder="Ex: Carlos Andrade")
        zap_retirada = st.text_input("WhatsApp do Cliente", value=zap_pronto_default, key="pronto_zap", placeholder="Ex: 11988887777")
        aparelho_retirada = st.text_input("Aparelho", value=aparelho_pronto_default, key="pronto_aparelho", placeholder="Ex: iPhone 11 Preto")
        servico_realizado = st.text_input(
            "Serviço Concluído",
            value=servico_pronto_default,
            key="pronto_servico",
            placeholder="Ex: Troca de tela OLED + limpeza interna"
        )
    with c2:
        valor_final_retirada = st.number_input("Valor Final Combinado (R$)", min_value=0.0, value=250.0, step=10.0)
        forma_pagamento = st.selectbox(
            "Condição de Pagamento",
            ["Pix ou Dinheiro", "Pix, Dinheiro ou Cartão", "Já pago antecipadamente"]
        )
        chave_pix = st.text_input("Chave Pix da Loja (Opcional)", placeholder="Ex: 11939432371 ou CNPJ")

        st.markdown("**Testes Finais Realizados:**")
        t1, t2 = st.columns(2)
        testado_ok = t1.checkbox("100% Testado em bancada", value=True)
        pelicula_brinde = t2.checkbox("Película de proteção aplicada", value=False)

    extras_msg = []
    if testado_ok:
        extras_msg.append("✅ Aparelho 100% testado e higienizado")
    if pelicula_brinde:
        extras_msg.append("🎁 Película de proteção aplicada de brinde")

    bloco_pix = f"\n🔑 *Chave Pix:* {chave_pix}" if chave_pix.strip() else ""
    valor_retirada_str = float_to_brl(valor_final_retirada)

    msg_aparelho_pronto = (
        f"Olá{', *' + nome_retirada + '*' if nome_retirada.strip() else ''}! Ótima notícia da *{nome_loja}* 🎉\n\n"
        f"Seu aparelho já está *PRONTO* para retirada!\n\n"
        f"📱 *Aparelho:* {aparelho_retirada or 'Seu smartphone'}\n"
        f"🔧 *Serviço:* {servico_realizado or 'Manutenção concluída'}\n"
        f"💵 *Valor Total:* R$ {valor_retirada_str} ({forma_pagamento}){bloco_pix}\n"
        f"🛡️ *Garantia:* {garantia_padrao}\n"
        + ("\n".join(extras_msg) + "\n\n" if extras_msg else "\n")
        + f"📍 Qual horário fica melhor para você passar aqui ou combinar a entrega?"
    )

    st.text_area("📋 Prévia da Mensagem de Retirada:", value=msg_aparelho_pronto, height=210)

    link_wa_pronto = montar_link_whatsapp(zap_retirada, msg_aparelho_pronto)
    texto_btn_pronto = (
        f"📲 Avisar {nome_retirada or 'Cliente'} no WhatsApp Agora"
        if limpar_telefone(zap_retirada)
        else "📲 Enviar Aviso de Aparelho Pronto no WhatsApp"
    )

    col_btn_zap, col_btn_concluir, col_btn_excluir = st.columns([2, 1.5, 1])
    with col_btn_zap:
        st.markdown(
            f'<a href="{link_wa_pronto}" target="_blank" class="btn-whatsapp" style="font-size: 0.95rem; padding: 11px 20px;">'
            f'{texto_btn_pronto}</a>',
            unsafe_allow_html=True
        )
    with col_btn_concluir:
        if st.button("✅ Concluir OS & Salvar no Histórico", use_container_width=True):
            if is_demo:
                st.session_state.historico_os.insert(0, {
                    "id": f"hist-demo-{len(st.session_state.historico_os) + 1}",
                    "cliente": nome_retirada or "Cliente",
                    "whatsapp": zap_retirada,
                    "aparelho": aparelho_retirada or "Smartphone",
                    "defeito_relatado": defeito_original_os or servico_realizado,
                    "servico_realizado": servico_realizado or "Manutenção concluída",
                    "valor_cobrado": valor_final_retirada,
                    "forma_pagamento": forma_pagamento,
                    "garantia": garantia_padrao,
                    "concluido_em": datetime.now().isoformat(),
                })
                if os_id_selecionada:
                    st.session_state.fila_bancada = [x for x in st.session_state.fila_bancada if x.get("id") != os_id_selecionada]
            else:
                concluir_os_para_historico(
                    user_id=user_id,
                    os_id=os_id_selecionada,
                    cliente=nome_retirada or "Cliente",
                    whatsapp=zap_retirada,
                    aparelho=aparelho_retirada or "Smartphone",
                    defeito_relatado=defeito_original_os or servico_realizado,
                    servico_realizado=servico_realizado or "Manutenção concluída",
                    valor_cobrado=valor_final_retirada,
                    forma_pagamento=forma_pagamento,
                    garantia=garantia_padrao,
                )
                st.session_state.dados_carregados = False
            st.success("🎉 OS concluída e salva no Histórico!")
            st.rerun()

    with col_btn_excluir:
        if os_id_selecionada and st.button("🗑️ Cancelar OS", use_container_width=True):
            if is_demo:
                st.session_state.fila_bancada = [x for x in st.session_state.fila_bancada if x.get("id") != os_id_selecionada]
            else:
                remover_os_bancada(os_id_selecionada)
                st.session_state.dados_carregados = False
            st.warning("OS removida da fila sem ir para o histórico.")
            st.rerun()

# ==================== ABA 5: HISTÓRICO DE OS & CLIENTES ====================
with aba_historico:
    st.subheader("📜 Histórico de Aparelhos e Serviços Concluídos")
    historico_lista = st.session_state.historico_os

    if not historico_lista:
        st.info("📭 Ainda não há ordens de serviço concluídas. Finalize um atendimento na aba **✅ Aparelho Pronto** para registrar aqui.")
    else:
        total_os_hist = len(historico_lista)
        faturamento_hist = sum(float(item.get("valor_cobrado") or 0) for item in historico_lista)
        ticket_hist = faturamento_hist / max(total_os_hist, 1)

        h1, h2, h3 = st.columns(3)
        h1.metric("📋 Serviços Concluídos", f"{total_os_hist}")
        h2.metric("💰 Faturamento Registrado", f"R$ {float_to_brl(faturamento_hist)}")
        h3.metric("🎯 Ticket Médio Histórico", f"R$ {float_to_brl(ticket_hist)}")

        st.write("")
        filtro_hist = st.text_input(
            "🔎 Pesquisar no Histórico (por cliente, aparelho ou serviço):",
            placeholder="Ex: Carlos, iPhone 11, OLED, Conector..."
        )

        registros_filtrados = []
        termo_h = normalizar_texto(filtro_hist)
        for item in historico_lista:
            bloco_texto = normalizar_texto(
                f"{item.get('cliente', '')} {item.get('aparelho', '')} {item.get('servico_realizado', '')} {item.get('whatsapp', '')}"
            )
            if not termo_h or termo_h in bloco_texto:
                registros_filtrados.append(item)

        st.caption(f"Exibindo **{len(registros_filtrados)}** registro(s)")

        for item in registros_filtrados:
            cliente_h = item.get("cliente", "Cliente")
            zap_h = item.get("whatsapp", "")
            aparelho_h = item.get("aparelho", "Smartphone")
            servico_h = item.get("servico_realizado", "Manutenção")
            defeito_h = item.get("defeito_relatado", "")
            valor_h = float_to_brl(float(item.get("valor_cobrado") or 0))
            pag_h = item.get("forma_pagamento", "")
            gar_h = item.get("garantia", "90 dias")
            data_h = formatar_data_br(item.get("concluido_em", ""))

            msg_garantia_wa = (
                f"Olá, *{cliente_h}*! Tudo bem? Aqui é da *{nome_loja}*.\n\n"
                f"Passando para saber como está o funcionamento do seu *{aparelho_h}* "
                f"após o serviço de *{servico_h}* realizado em {data_h}.\n\n"
                f"Qualquer dúvida, sua garantia de *{gar_h}* está ativa!"
            )
            link_pos_venda = montar_link_whatsapp(zap_h, msg_garantia_wa)

            st.markdown(
                f'<div class="produto-card">'
                f'<span class="modelo-titulo">👤 {cliente_h} — 📱 {aparelho_h}</span>'
                f'<span class="badge-qualidade">📅 {data_h}</span>'
                f'<div class="argumento-texto">'
                f'🔧 <strong>Serviço:</strong> {servico_h}'
                f'{f" &nbsp;|&nbsp; 📝 <strong>Relato inicial:</strong> {defeito_h}" if defeito_h and defeito_h != servico_h else ""}'
                f'</div>'
                f'<div class="preco-destaque" style="font-size: 1.2rem;">'
                f'💵 R$ {valor_h} <span style="font-size:0.85rem; font-weight:500; color:#94a3b8;">({pag_h} • Garantia: {gar_h})</span>'
                f'</div>'
                f'<a href="{link_pos_venda}" target="_blank" class="btn-whatsapp" style="padding: 7px 14px; font-size: 0.82rem;">'
                f'📲 Pós-Venda / Garantia no WhatsApp ({zap_h or "escolher contato"})</a>'
                f'</div>',
                unsafe_allow_html=True
            )

        df_export = pd.DataFrame([
            {
                "Data Conclusão": formatar_data_br(x.get("concluido_em", "")),
                "Cliente": x.get("cliente", ""),
                "WhatsApp": x.get("whatsapp", ""),
                "Aparelho": x.get("aparelho", ""),
                "Defeito Relatado": x.get("defeito_relatado", ""),
                "Serviço Realizado": x.get("servico_realizado", ""),
                "Valor Cobrado (R$)": float(x.get("valor_cobrado") or 0),
                "Pagamento": x.get("forma_pagamento", ""),
                "Garantia": x.get("garantia", ""),
            }
            for x in registros_filtrados
        ])
        csv_hist = df_export.to_csv(index=False, sep=";").encode("utf-8-sig")
        st.download_button(
            label="📥 Exportar Histórico Completo (.CSV / Excel)",
            data=csv_hist,
            file_name="historico_os_sistemix.csv",
            mime="text/csv",
        )

# ==================== ABA 6: IMPORTADOR DE PLANILHA ====================
with aba_importar:
    st.subheader("📂 Importar Tabela de Preços do Fornecedor")
    st.markdown(
        "Suba a planilha do seu fornecedor em **CSV** ou **Excel (.xlsx)** com as colunas: `modelo`, `marca`, `tipo` e `custo`."
    )

    csv_modelo = (
        "modelo;marca;tipo;custo\n"
        "iPhone 13;Apple;OLED VIVID;320,00\n"
        "iPhone 13;Apple;Incell FHD;155,00\n"
        "Samsung Galaxy A54;Samsung;OLED Com Aro;380,00\n"
        "Motorola Moto G84;Motorola;Nacional;210,00\n"
        "Xiaomi Redmi Note 13;Xiaomi;OLED;195,00\n"
    ).encode("utf-8-sig")

    col_dl, col_reset = st.columns(2)
    with col_dl:
        st.download_button(
            label="📥 Baixar Planilha Modelo (.CSV)",
            data=csv_modelo,
            file_name="modelo_tabela_fornecedor.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col_reset:
        if st.button("🔄 Restaurar Catálogo Padrão", use_container_width=True):
            st.session_state.catalogo_ativo = CATALOGO.copy()
            st.session_state.origem_catalogo = "Catálogo Padrão"
            if not is_demo:
                salvar_catalogo_usuario(user_id, "Catálogo Padrão", CATALOGO)
                st.success("Catálogo padrão restaurado na nuvem!")
            else:
                st.success("Catálogo padrão restaurado na demonstração!")
            st.rerun()

    st.divider()
    modo_importacao = st.radio(
        "Modo de importação:",
        ["Substituir todo o catálogo atual", "Mesclar (adicionar aos modelos já existentes)"],
        horizontal=True
    )

    arquivo_subido = st.file_uploader("Selecione o arquivo (.csv ou .xlsx)", type=["csv", "xlsx"])

    if arquivo_subido is not None:
        try:
            if arquivo_subido.name.endswith(".csv"):
                df = pd.read_csv(arquivo_subido, sep=None, engine="python")
            else:
                df = pd.read_excel(arquivo_subido)

            df.columns = [str(c).strip().lower() for c in df.columns]
            colunas_obrigatorias = {"modelo", "marca", "tipo", "custo"}

            if not colunas_obrigatorias.issubset(set(df.columns)):
                st.error(f"❌ Colunas obrigatórias: **modelo, marca, tipo, custo**. Lidas: `{list(df.columns)}`")
            else:
                st.dataframe(df.head(10), use_container_width=True)

                if st.button("✅ Aplicar Tabela Agora", type="primary"):
                    novo_catalogo = {} if modo_importacao.startswith("Substituir") else st.session_state.catalogo_ativo.copy()
                    itens_importados = 0

                    for _, linha in df.dropna(subset=["modelo", "custo"]).iterrows():
                        chave_modelo = str(linha["modelo"]).strip().lower()
                        marca_item = str(linha["marca"]).strip() if pd.notna(linha["marca"]) else "Outras"
                        tipo_item = str(linha["tipo"]).strip() if pd.notna(linha["tipo"]) else "Padrão"

                        custo_bruto = str(linha["custo"]).replace("R$", "").strip()
                        if "," in custo_bruto and "." in custo_bruto:
                            custo_bruto = custo_bruto.replace(".", "").replace(",", ".")
                        elif "," in custo_bruto:
                            custo_bruto = custo_bruto.replace(",", ".")

                        valor_float = float(custo_bruto)
                        valor_formatado = float_to_brl(valor_float)

                        entrada = {
                            "tabela": arquivo_subido.name,
                            "tipo": tipo_item,
                            "atacado": valor_formatado,
                            "varejo": valor_formatado,
                            "marca": marca_item
                        }

                        if chave_modelo not in novo_catalogo:
                            novo_catalogo[chave_modelo] = []
                        novo_catalogo[chave_modelo].append(entrada)
                        itens_importados += 1

                    origem_nova = f"Planilha: {arquivo_subido.name}"
                    st.session_state.catalogo_ativo = novo_catalogo
                    st.session_state.origem_catalogo = origem_nova
                    if not is_demo:
                        salvar_catalogo_usuario(user_id, origem_nova, novo_catalogo)
                        st.success(f"🎉 {itens_importados} peças importadas e salvas na nuvem!")
                    else:
                        st.success(f"🎉 {itens_importados} peças importadas na demonstração!")
                    st.rerun()

        except Exception as erro:
            st.error(f"Erro ao processar o arquivo: {erro}")