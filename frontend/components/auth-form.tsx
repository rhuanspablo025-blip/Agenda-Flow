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

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError("");
    const fields = new FormData(event.currentTarget);
    const payload = isRegister
      ? { shop_name: fields.get("shop_name"), shop_slug: fields.get("shop_slug"), name: fields.get("name"), email: fields.get("email"), password: fields.get("password") }
      : { email: fields.get("email"), password: fields.get("password") };
    try {
      const response = await apiFetch(`/auth/${mode}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (!response.ok) throw new Error((await response.json()).detail ?? "Nao foi possivel continuar.");
      const { access_token: token } = await response.json() as { access_token: string };
      saveAccessToken(token);
      window.location.assign("/dashboard");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Nao foi possivel continuar.");
    } finally {
      setLoading(false);
    }
  }

  return <main><h1>{isRegister ? "Criar conta" : "Entrar"}</h1><form className="panel form" onSubmit={submit}>
    {isRegister && <><label>Estabelecimento<input name="shop_name" required minLength={2} /></label><label>Endereco publico<input name="shop_slug" required pattern="[a-z0-9]+(-[a-z0-9]+)*" /></label><label>Seu nome<input name="name" required minLength={2} /></label></>}
    <label>E-mail<input name="email" type="email" required /></label><label>Senha<input name="password" type="password" required minLength={8} /></label>
    {error && <p className="error">{error}</p>}<button disabled={loading}>{loading ? "Aguarde..." : isRegister ? "Criar conta" : "Entrar"}</button>
  </form><p className="muted">{isRegister ? "Ja possui conta?" : "Ainda nao possui conta?"} <Link href={isRegister ? "/login" : "/register"}>{isRegister ? "Entrar" : "Criar conta"}</Link></p></main>;
}