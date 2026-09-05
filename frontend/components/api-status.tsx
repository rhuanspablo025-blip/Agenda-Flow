"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

export function ApiStatus() {
  const [message, setMessage] = useState("Verificando conexao com a API...");

  useEffect(() => {
    apiFetch("/health")
      .then((response) => setMessage(response.ok ? "API conectada." : "API indisponivel."))
      .catch(() => setMessage("API indisponivel."));
  }, []);

  return <p className="muted">{message}</p>;
}