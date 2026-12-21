"""Supabase-backed, tenant-scoped persistence for InclusiHire AI."""
import os
import streamlit as st
from supabase import Client, create_client


def _settings():
    try:
        url = st.secrets.get("SUPABASE_URL", "") or os.getenv("SUPABASE_URL", "") or "https://xwnmxwexajxvryztpbdk.supabase.co"
        key = st.secrets.get("SUPABASE_PUBLISHABLE_KEY", "") or os.getenv("SUPABASE_PUBLISHABLE_KEY", "") or "sb_publishable__3nHONFtVFLgf_7IRjlMZA_QUl0AAFA"
    except Exception:
        url = os.getenv("SUPABASE_URL", "")
        key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
    if not url or not key:
        raise RuntimeError("Supabase is not configured. Add SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY to app secrets.")
    return url, key


def client_for_session() -> Client:
    url, key = _settings()
    client = create_client(url, key)
    access = st.session_state.get("access_token")
    refresh = st.session_state.get("refresh_token")
    if access and refresh:
        client.auth.set_session(access, refresh)
    return client


def sign_in(email: str, password: str):
    client = create_client(*_settings())
    response = client.auth.sign_in_with_password({"email": email.strip(), "password": password})
    _store_session(response)
    return response.user


def sign_up(email: str, password: str):
    client = create_client(*_settings())
    response = client.auth.sign_up({"email": email.strip(), "password": password})
    if response.session:
        _store_session(response)
    return response


def _store_session(response):
    if response.session:
        st.session_state.access_token = response.session.access_token
        st.session_state.refresh_token = response.session.refresh_token
        st.session_state.user_id = response.user.id
        st.session_state.user_email = response.user.email


def sign_out():
    try:
        client_for_session().auth.sign_out()
    finally:
        for key in ("access_token", "refresh_token", "user_id", "user_email", "company_id", "company_name", "company_role"):
            st.session_state.pop(key, None)


def current_user():
    if not st.session_state.get("access_token"):
        return None
    try:
        client = client_for_session()
        user = client.auth.get_user().user
        st.session_state.user_id = user.id
        st.session_state.user_email = user.email
        return user
    except Exception:
        sign_out()
        return None


def list_companies():
    client = client_for_session()
    result = client.table("memberships").select("company_id,role,companies(id,name)").execute()
    return result.data or []


def create_company(name: str):
    client = client_for_session()
    user_id = st.session_state.user_id
    company = client.table("companies").insert({"name": name.strip(), "owner_user_id": user_id}).select("id,name").execute().data[0]
    client.table("memberships").insert({
        "company_id": company["id"], "user_id": user_id, "role": "company_admin"
    }).execute()
    return company


def save_audit(company_id: str, role_title: str, seniority: str, source_text: str, result, inclusivity_score: int):
    client = client_for_session()
    payload = {
        "company_id": company_id,
        "created_by": st.session_state.user_id,
        "role_title": role_title,
        "seniority": seniority,
        "source_text": source_text,
        "result": result.model_dump(mode="json"),
        "inclusivity_score": inclusivity_score,
        "clarity_score": result.clarity_score,
    }
    return client.table("audit_reports").insert(payload).execute().data[0]


def list_audits(company_id: str, limit: int = 100):
    return client_for_session().table("audit_reports").select(
        "id,role_title,seniority,inclusivity_score,clarity_score,created_at,result"
    ).eq("company_id", company_id).order("created_at", desc=True).limit(limit).execute().data or []


def delete_audit(audit_id: str):
    return client_for_session().table("audit_reports").delete().eq("id", audit_id).execute()
