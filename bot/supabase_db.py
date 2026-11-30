# -*- coding: utf-8 -*-
from datetime import datetime, timezone, timedelta
import json
from supabase import create_client, Client
import streamlit as st

ADMIN_EMAILS = ["fv050795@gmail.com"]


@st.cache_resource
def iniciar_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


def _cliente_autenticado() -> Client:
    sb = iniciar_supabase()
    sessao = st.session_state.get("sb_session")
    if sessao and getattr(sessao, "access_token", None):
        try:
            sb.postgrest.auth(sessao.access_token)
        except Exception:
            pass
    return sb


def _parse_data_iso(valor) -> datetime | None:
    if not valor:
        return None
    if isinstance(valor, datetime):
        return valor if valor.tzinfo else valor.replace(tzinfo=timezone.utc)
    try:
        dt = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def verificar_status_assinatura(user_id: str, email_usuario: str = "") -> dict:
    """
    Consulta `perfis_lojas` por `user_id` e retorna o status do acesso:
    - ativo (bool)
    - plano ('admin', 'pro', 'trial' ou 'expirado')
    - dias_restantes (int)
    - mensagem (str)
    """
    email_limpo = (email_usuario or "").strip().lower()
    if email_limpo in [e.lower() for e in ADMIN_EMAILS]:
        return {
            "ativo": True,
            "plano": "admin",
            "dias_restantes": 999,
            "mensagem": "👑 Conta Administrador (Sistemix Brasil)",
        }

    sb = _cliente_autenticado()
    agora = datetime.now(timezone.utc)

    try:
        resp = (
            sb.table("perfis_lojas")
            .select("plano, trial_ate, assinatura_ate")
            .eq("user_id", user_id)
            .execute()
        )
    except Exception:
        # Fallback seguro caso as colunas ainda não existam no banco
        return {
            "ativo": True,
            "plano": "trial",
            "dias_restantes": 7,
            "mensagem": "🎁 Teste Grátis: 7 dias restantes",
        }

    if not resp.data:
        trial_fim = agora + timedelta(days=7)
        try:
            sb.table("perfis_lojas").upsert(
                {
                    "user_id": user_id,
                    "plano": "trial",
                    "trial_ate": trial_fim.isoformat(),
                },
                on_conflict="user_id",
            ).execute()
        except Exception:
            pass
        return {
            "ativo": True,
            "plano": "trial",
            "dias_restantes": 7,
            "mensagem": "🎁 Teste Grátis: 7 dias restantes",
        }

    dados = resp.data[0]
    plano = (dados.get("plano") or "trial").lower()
    assinatura_ate = _parse_data_iso(dados.get("assinatura_ate"))
    trial_ate = _parse_data_iso(dados.get("trial_ate"))

    # 1. Assinatura Pro ativa
    if plano == "pro" and assinatura_ate and assinatura_ate >= agora:
        dias = max(0, (assinatura_ate - agora).days)
        return {
            "ativo": True,
            "plano": "pro",
            "dias_restantes": dias,
            "mensagem": f"✅ Plano Pro ativo ({dias} dia(s) restante(s))",
        }

    # Se o plano estava marcado como 'pro' mas a data expirou, cai para checar trial ou expirar
    if trial_ate and trial_ate >= agora:
        dias = max(1, (trial_ate - agora).days)
        return {
            "ativo": True,
            "plano": "trial",
            "dias_restantes": dias,
            "mensagem": f"⏳ Teste Grátis: {dias} dia(s) restante(s)",
        }

    return {
        "ativo": False,
        "plano": "expirado",
        "dias_restantes": 0,
        "mensagem": "🔒 Período de teste encerrado",
    }


def carregar_dados_usuario(user_id: str, catalogo_padrao: dict) -> dict:
    sb = _cliente_autenticado()

    # 1. Perfil da loja
    perfil_padrao = {
        "nome_loja": "SISTEMIX ASSISTÊNCIA",
        "whatsapp_loja": "(11) 93943-2371",
        "garantia_padrao": "90 dias",
        "prazo_padrao": "No mesmo dia (2h a 4h)",
        "mao_de_obra": 120.0,
        "margem_peca": 25,
        "taxa_cartao": 5.0,
    }
    try:
        res_perfil = sb.table("perfis_lojas").select("*").eq("user_id", user_id).execute()
        if res_perfil.data:
            dados = res_perfil.data[0]
            perfil = {
                "nome_loja": dados.get("nome_loja") or perfil_padrao["nome_loja"],
                "whatsapp_loja": dados.get("whatsapp_loja") or perfil_padrao["whatsapp_loja"],
                "garantia_padrao": dados.get("garantia_padrao") or perfil_padrao["garantia_padrao"],
                "prazo_padrao": dados.get("prazo_padrao") or perfil_padrao["prazo_padrao"],
                "mao_de_obra": float(dados.get("mao_de_obra") if dados.get("mao_de_obra") is not None else perfil_padrao["mao_de_obra"]),
                "margem_peca": int(dados.get("margem_peca") if dados.get("margem_peca") is not None else perfil_padrao["margem_peca"]),
                "taxa_cartao": float(dados.get("taxa_cartao") if dados.get("taxa_cartao") is not None else perfil_padrao["taxa_cartao"]),
            }
        else:
            sb.table("perfis_lojas").insert({"user_id": user_id, **perfil_padrao}).execute()
            perfil = perfil_padrao
    except Exception:
        perfil = perfil_padrao

    # 2. Fila da bancada
    fila = []
    try:
        res_fila = (
            sb.table("fila_bancada")
            .select("*")
            .eq("user_id", user_id)
            .order("criado_em", desc=False)
            .execute()
        )
        for row in res_fila.data or []:
            fila.append({
                "id": row.get("id"),
                "cliente": row.get("cliente", "Cliente"),
                "whatsapp": row.get("whatsapp", ""),
                "aparelho": row.get("aparelho", "Smartphone"),
                "defeito": row.get("defeito", "Manutenção"),
            })
    except Exception:
        fila = []

    # 3. Histórico de OS concluídas
    historico = []
    try:
        res_hist = (
            sb.table("historico_os")
            .select("*")
            .eq("user_id", user_id)
            .order("concluido_em", desc=True)
            .execute()
        )
        for row in res_hist.data or []:
            historico.append({
                "id": row.get("id"),
                "cliente": row.get("cliente", "Cliente"),
                "whatsapp": row.get("whatsapp", ""),
                "aparelho": row.get("aparelho", "Smartphone"),
                "defeito_relatado": row.get("defeito_relatado", ""),
                "servico_realizado": row.get("servico_realizado", "Manutenção"),
                "valor_cobrado": float(row.get("valor_cobrado") or 0),
                "forma_pagamento": row.get("forma_pagamento", ""),
                "garantia": row.get("garantia", "90 dias"),
                "concluido_em": row.get("concluido_em", ""),
            })
    except Exception:
        historico = []

    # 4. Catálogo personalizado do usuário
    origem_catalogo = "Catálogo Padrão"
    catalogo = catalogo_padrao.copy()
    try:
        res_cat = sb.table("catalogos_usuarios").select("*").eq("user_id", user_id).execute()
        if res_cat.data and res_cat.data[0].get("dados_json"):
            raw = res_cat.data[0]["dados_json"]
            catalogo = json.loads(raw) if isinstance(raw, str) else raw
            origem_catalogo = res_cat.data[0].get("origem_nome") or "Catálogo Personalizado"
    except Exception:
        catalogo = catalogo_padrao.copy()

    return {
        "perfil": perfil,
        "fila": fila,
        "historico": historico,
        "origem_catalogo": origem_catalogo,
        "catalogo": catalogo,
    }


def salvar_perfil_loja(user_id: str, dados: dict) -> None:
    sb = _cliente_autenticado()
    sb.table("perfis_lojas").upsert({"user_id": user_id, **dados}, on_conflict="user_id").execute()


def adicionar_os_bancada(user_id: str, cliente: str, whatsapp: str, aparelho: str, defeito: str) -> None:
    sb = _cliente_autenticado()
    sb.table("fila_bancada").insert({
        "user_id": user_id,
        "cliente": cliente,
        "whatsapp": whatsapp,
        "aparelho": aparelho,
        "defeito": defeito,
    }).execute()


def remover_os_bancada(os_id) -> None:
    if not os_id:
        return
    sb = _cliente_autenticado()
    sb.table("fila_bancada").delete().eq("id", os_id).execute()


def concluir_os_para_historico(
    user_id: str,
    os_id,
    cliente: str,
    whatsapp: str,
    aparelho: str,
    defeito_relatado: str,
    servico_realizado: str,
    valor_cobrado: float,
    forma_pagamento: str,
    garantia: str,
) -> None:
    sb = _cliente_autenticado()
    sb.table("historico_os").insert({
        "user_id": user_id,
        "cliente": cliente,
        "whatsapp": whatsapp,
        "aparelho": aparelho,
        "defeito_relatado": defeito_relatado,
        "servico_realizado": servico_realizado,
        "valor_cobrado": float(valor_cobrado),
        "forma_pagamento": forma_pagamento,
        "garantia": garantia,
    }).execute()
    if os_id:
        sb.table("fila_bancada").delete().eq("id", os_id).execute()


def salvar_catalogo_usuario(user_id: str, origem_nome: str, catalogo_dict: dict) -> None:
    sb = _cliente_autenticado()
    sb.table("catalogos_usuarios").upsert({
        "user_id": user_id,
        "origem_nome": origem_nome,
        "dados_json": json.dumps(catalogo_dict, ensure_ascii=False),
    }, on_conflict="user_id").execute()