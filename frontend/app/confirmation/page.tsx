import Link from "next/link";

export default function ConfirmationPage() { return <main><h1>Agendamento confirmado</h1><p className="muted">Seu horario foi reservado. Enviaremos a confirmacao pelo WhatsApp informado.</p><Link href="/">Voltar ao AgendaFlow</Link></main>; }