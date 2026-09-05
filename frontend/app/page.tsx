import Link from "next/link";

export default function HomePage() {
  return (
    <main>
      <h1>AgendaFlow</h1>
      <p className="muted">Agendamentos organizados para estabelecimentos e clientes.</p>
      <nav aria-label="Navegacao principal">
        <Link href="/login">Entrar</Link>
        <Link href="/register">Criar conta</Link>
        <Link href="/dashboard">Dashboard</Link>
      </nav>
    </main>
  );
}