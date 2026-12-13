import Link from "next/link";

export default function HomePage() {
  return (
    <main className="home-page">
      <header className="home-header"><a href="#inicio" className="home-brand" aria-label="AgendaFlow, início">Agenda<span>Flow</span></a><nav aria-label="Navegação principal"><Link href="/login">Entrar</Link><Link href="/register">Criar conta</Link></nav></header>
      <section className="home-hero" id="inicio" aria-labelledby="home-title">
        <div><p className="home-kicker">TEMPO BEM ORGANIZADO</p><h1 id="home-title">A agenda flui.<br /><em>Seu negócio também.</em></h1><p>Agendamentos claros para estabelecimentos e clientes, do primeiro horário até a confirmação.</p><div className="home-actions"><Link className="home-primary" href="/register">Criar minha conta <span aria-hidden="true">↗</span></Link><Link className="home-secondary" href="/login">Já tenho conta</Link></div></div>
        <div className="home-preview" aria-label="Resumo ilustrativo de uma agenda"><div className="preview-title"><span>Agenda de hoje</span><b>● Disponível</b></div><div className="preview-row"><time>09:00</time><span>Primeiro atendimento</span><b>Confirmado</b></div><div className="preview-row"><time>10:30</time><span>Próximo horário</span><b>Confirmado</b></div><div className="preview-row open"><time>14:00</time><span>Horário livre</span><b>Disponível</b></div><p>Uma visão simples para decidir o próximo passo.</p></div>
      </section>
      <footer className="home-footer"><span>AgendaFlow</span><Link href="/dashboard">Ir ao painel <span aria-hidden="true">↗</span></Link></footer>
    </main>
  );
}
