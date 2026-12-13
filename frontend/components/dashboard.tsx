"use client";

import { FormEvent, useEffect, useState } from "react";
import { authenticatedFetch } from "@/lib/api";
import { clearAccessToken, getAccessToken } from "@/lib/session";

type Shop = { name: string; slug: string; whatsapp_number: string | null };
type Service = { id: string; name: string; duration_minutes: number; price_cents: number };
type Professional = { id: string; name: string };
type Appointment = { id: string; customer_name: string; starts_at: string; status: string };

export function Dashboard() {
  const [token, setToken] = useState<string | null>(null);
  const [shop, setShop] = useState<Shop | null>(null);
  const [services, setServices] = useState<Service[]>([]);
  const [professionals, setProfessionals] = useState<Professional[]>([]);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [selectedProfessional, setSelectedProfessional] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function load(activeToken: string) {
    try {
      const [shopResponse, servicesResponse, professionalsResponse, appointmentsResponse] = await Promise.all([
        authenticatedFetch("/dashboard/shop", activeToken), authenticatedFetch("/dashboard/services", activeToken), authenticatedFetch("/dashboard/professionals", activeToken), authenticatedFetch("/dashboard/appointments", activeToken),
      ]);
      if ([shopResponse, servicesResponse, professionalsResponse, appointmentsResponse].some((response) => response.status === 401)) { clearAccessToken(); window.location.assign("/login"); return; }
      if (![shopResponse, servicesResponse, professionalsResponse, appointmentsResponse].every((response) => response.ok)) throw new Error("Nao foi possivel carregar o dashboard.");
      setShop(await shopResponse.json()); setServices(await servicesResponse.json()); setProfessionals(await professionalsResponse.json()); setAppointments(await appointmentsResponse.json());
    } catch (caughtError) {
      setMessage(caughtError instanceof Error ? caughtError.message : "Nao foi possivel carregar o dashboard.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { const activeToken = getAccessToken(); if (!activeToken) { window.location.assign("/login"); return; } setToken(activeToken); void load(activeToken); }, []);

  async function submit(path: string, event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!token || saving) return;
    const form = event.currentTarget;
    const fields = new FormData(form);
    const payload = Object.fromEntries(fields);
    if ("duration_minutes" in payload) { payload.duration_minutes = Number(payload.duration_minutes); payload.price_cents = Number(payload.price_cents); }
    if ("weekday" in payload) payload.weekday = Number(payload.weekday);
    setSaving(true); setMessage("");
    try {
      const response = await authenticatedFetch(path, token, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (!response.ok) { const body = await response.json().catch(() => ({})); throw new Error(typeof body.detail === "string" ? body.detail : "Não foi possível salvar."); }
      form.reset();
      await load(token);
      setMessage("Salvo com sucesso.");
    } catch (error) { setMessage(error instanceof Error ? error.message : "Não foi possível salvar."); }
    finally { setSaving(false); }
  }

  async function saveSettings(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!token || saving) return;
    const fields = new FormData(event.currentTarget);
    setSaving(true); setMessage("");
    try {
      const response = await authenticatedFetch("/dashboard/shop", token, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: fields.get("name"), whatsapp_number: fields.get("whatsapp_number") || null }) });
      if (!response.ok) { const body = await response.json().catch(() => ({})); throw new Error(typeof body.detail === "string" ? body.detail : "Não foi possível salvar."); }
      await load(token);
      setMessage("Configurações salvas.");
    } catch (error) { setMessage(error instanceof Error ? error.message : "Não foi possível salvar."); }
    finally { setSaving(false); }
  }

  if (!shop) return <main><p role="status">{loading ? "Carregando agenda…" : message || "Não foi possível carregar a agenda."}</p></main>;
  return <main><header><div><h1>{shop.name}</h1><p className="muted">agendaflow.com.br/{shop.slug}</p></div><button onClick={() => { clearAccessToken(); window.location.assign("/login"); }}>Sair</button></header>
    <p className={message ? "notice" : "sr-only"} role="status" aria-live="polite">{message || (saving ? "Salvando alterações…" : loading ? "Atualizando agenda…" : "")}</p>
    <section className="dashboard-grid">
      <section className="panel"><h2>Servicos</h2><ul>{services.map((service) => <li key={service.id}>{service.name} · {service.duration_minutes} min</li>)}</ul><form className="form" onSubmit={(event) => void submit("/dashboard/services", event)}><label>Nome<input name="name" required /></label><label>Duracao (min)<input name="duration_minutes" type="number" min="1" required /></label><label>Preco (centavos)<input name="price_cents" type="number" min="0" defaultValue="0" required /></label><button disabled={saving}>{saving ? "Salvando…" : "Adicionar serviço"}</button></form></section>
      <section className="panel"><h2>Profissionais</h2><ul>{professionals.map((professional) => <li key={professional.id}>{professional.name}</li>)}</ul><form className="form" onSubmit={(event) => void submit("/dashboard/professionals", event)}><label>Nome<input name="name" required /></label><button disabled={saving}>{saving ? "Salvando…" : "Adicionar profissional"}</button></form></section>
      <section className="panel"><h2>Horarios</h2><select value={selectedProfessional} onChange={(event) => setSelectedProfessional(event.target.value)}><option value="">Selecione um profissional</option>{professionals.map((professional) => <option key={professional.id} value={professional.id}>{professional.name}</option>)}</select>{selectedProfessional && <form className="form" onSubmit={(event) => void submit(`/dashboard/professionals/${selectedProfessional}/availability`, event)}><label>Dia (0=segunda)<input name="weekday" type="number" min="0" max="6" required /></label><label>Inicio<input name="start_time" type="time" required /></label><label>Fim<input name="end_time" type="time" required /></label><button disabled={saving}>{saving ? "Salvando…" : "Adicionar horário"}</button></form>}</section>
      <section className="panel"><h2>Agenda</h2><ul>{appointments.map((appointment) => <li key={appointment.id}>{new Date(appointment.starts_at).toLocaleString("pt-BR", { timeZone: "America/Sao_Paulo" })} · {appointment.customer_name} · {appointment.status}</li>)}</ul></section>
      <section className="panel"><h2>Configuracoes</h2><form className="form" onSubmit={(event) => void saveSettings(event)}><label>Nome do estabelecimento<input name="name" required defaultValue={shop.name} /></label><label>WhatsApp para contato<input name="whatsapp_number" defaultValue={shop.whatsapp_number ?? ""} /></label><button disabled={saving}>{saving ? "Salvando…" : "Salvar configurações"}</button></form></section>
    </section>
  </main>;
}