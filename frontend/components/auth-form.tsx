"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { saveAccessToken } from "@/lib/session";

type AuthFormProps = { mode: "login" | "register" };

export function AuthForm({ mode }: AuthFormProps) {
  const isRegister = mode === "register";
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (loading) return;
    setLoading(true);
    setError("");
    const fields = new FormData(event.currentTarget);
    const payload = isRegister
      ? { shop_name: fields.get("shop_name"), shop_slug: fields.get("shop_slug"), name: fields.get("name"), email: fields.get("email"), password: fields.get("password") }
      : { email: fields.get("email"), password: fields.get("password") };
    try {
      const response = await apiFetch(`/auth/${mode}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(typeof body.detail === "string" ? body.detail : "Não foi possível continuar. Tente novamente.");
      }
      const { access_token: token } = await response.json() as { access_token: string };
      saveAccessToken(token);
      window.location.assign("/dashboard");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Não foi possível continuar. Tente novamente.");
    } finally {
      setLoading(false);
    }
  }

  return <main className="auth-page">
    <Link className="auth-brand" href="/">Agenda<span>Flow</span></Link>
    <section className="auth-card" aria-labelledby="auth-heading">
      <p className="home-kicker">{isRegister ? "COMECE AGORA" : "BEM-VINDO DE VOLTA"}</p>
      <h1 id="auth-heading">{isRegister ? "Crie sua agenda" : "Entre na sua agenda"}</h1>
      <p className="muted">{isRegister ? "Organize atendimentos e horários em um só lugar." : "Use seu e-mail e senha para continuar."}</p>
      <form className="form" onSubmit={submit} aria-busy={loading}>
        {isRegister && <><label>Estabelecimento<input name="shop_name" required minLength={2} autoComplete="organization" /></label><label>Endereço público<input name="shop_slug" required pattern="[a-z0-9]+(-[a-z0-9]+)*" title="Use letras minúsculas, números e hífens" autoCapitalize="none" /><small className="muted">Exemplo: meu-salao</small></label><label>Seu nome<input name="name" required minLength={2} autoComplete="name" /></label></>}
        <label>E-mail<input name="email" type="email" required autoComplete="email" inputMode="email" /></label>
        <label>Senha<span className="auth-password"><input name="password" type={showPassword ? "text" : "password"} required minLength={8} autoComplete={isRegister ? "new-password" : "current-password"} /><button type="button" aria-label={showPassword ? "Ocultar senha" : "Mostrar senha"} aria-pressed={showPassword} onClick={() => setShowPassword(!showPassword)}>{showPassword ? "Ocultar" : "Mostrar"}</button></span></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="auth-submit" disabled={loading}>{loading ? "Processando…" : isRegister ? "Criar conta" : "Entrar"} <span aria-hidden="true">↗</span></button>
      </form>
      <p className="auth-switch">{isRegister ? "Já possui conta?" : "Ainda não possui conta?"} <Link href={isRegister ? "/login" : "/register"}>{isRegister ? "Entrar" : "Criar conta"}</Link></p>
    </section>
  </main>;
}
