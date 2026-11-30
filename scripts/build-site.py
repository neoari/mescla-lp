#!/usr/bin/env python3
"""Build static segment pages and a reproducible deployment bundle. No dependencies."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import gzip, io, json, re, tarfile, hashlib, subprocess
import sys
sys.dont_write_bytecode = True
from segment_visuals import hero_surface, value_section, tools_section, ai_section, pilot_section
from experience import ui_icon, motion_surface
from home_v3 import render_home
from public_bundle import PUBLIC_FILES
ROOT=Path(__file__).resolve().parents[1]
subprocess.run(['npm','run','build:web'],cwd=ROOT/'motion',check=True)
segments=json.loads((ROOT/'content/segments.json').read_text())
details=json.loads((ROOT/'content/segment-details.json').read_text())
for segment in segments: segment.update(details[segment['slug']])
e=lambda s:escape(str(s),quote=True)
version='2026-09-v7'
style_href='/assets/segments.css?v='+hashlib.sha256((ROOT/'assets/segments.css').read_bytes()).hexdigest()[:12]
experience_href='/assets/experience.css?v='+hashlib.sha256((ROOT/'assets/experience.css').read_bytes()).hexdigest()[:12]
motion_path=ROOT/'assets/experience.js'
player_version=hashlib.sha256((ROOT/'assets/infographics.js').read_bytes()).hexdigest()[:12]
motion_path.write_text(re.sub(r"import\('./infographics\.js(?:\?[^']*)?'\)",f"import('./infographics.js?v={player_version}')",motion_path.read_text()))
motion_href='/assets/experience.js?v='+hashlib.sha256(motion_path.read_bytes()).hexdigest()[:12]
phone='5511978221510'
# Porta de entrada das páginas /para (nov/2026): mensagem de entrada pede o diagnóstico; gratuidade permanece no conteúdo público.
contact_message='Quero o diagnóstico da Mescla.'
start_text='Pelo diagnóstico gratuito, pelo WhatsApp. Você recebe a lista das suas rotinas, a matriz de prioridades e o primeiro trabalho recomendado. Só depois, se fizer sentido, vem a proposta de implantação.'
logo='/assets/mescla-logo.svg?v='+hashlib.sha256((ROOT/'assets/mescla-logo.svg').read_bytes()).hexdigest()[:12]
favicon='/assets/mescla-favicon.svg?v='+hashlib.sha256((ROOT/'assets/mescla-favicon.svg').read_bytes()).hexdigest()[:12]
# Tema das páginas /para e /privacidade (era o primeiro <style> da Home antiga; a Home nova usa assets/home.css).
css=(ROOT/'content/theme.css').read_text()
font='<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,700;1,9..144,400&amp;family=Instrument+Sans:wght@400;500;600;700&amp;family=JetBrains+Mono:wght@400;500&amp;family=Plus+Jakarta+Sans:wght@650&amp;display=swap" rel="stylesheet">'
brand=lambda href: f'<a class="brand" href="{href}" aria-label="Mescla, página principal"><img class="brand-mark" src="{logo}" width="44" height="44" alt="" decoding="async"><span class="brand-word">mescla</span></a>'
footer=f'''<footer class="footer"><div class="wrap footer-grid"><div>{brand('/')}<small>Mescla · Brasília</small><div class="footer-links"><a href="/#aplicacoes" data-attribution-link>Outras aplicações</a><a href="/privacidade/" data-attribution-link>Privacidade</a></div></div><p class="definition"><em>mescla</em>, s.f.<br>Tecido feito de fios diferentes.</p></div><div class="wrap"><p class="footer-legal">NEOARI EDTECH, IA E CONSULTORIA EM TI LTDA · CNPJ 67.831.478/0001-34</p></div></footer>'''
# Seletor de idioma e hreflang (30/11/2026): as versões em inglês e chinês ficam em /en/ e /zh/ (páginas estáticas da prévia aprovada).
locale_slug={'empreendedores':'entrepreneurs','creators':'creators','consultorias':'consultancies','agencias':'agencies','advocacia':'law-firms'}
locale_css='<link rel="stylesheet" href="/assets/locale.css">'
def locales_nav(pt,en,zh): return f'<nav aria-label="Idioma" class="locales"><a aria-current="page" aria-label="Português (Brasil)" href="{pt}" hreflang="pt-BR" lang="pt-BR">PT</a><a aria-label="English" href="{en}" hreflang="en" lang="en">EN</a><a aria-label="简体中文" href="{zh}" hreflang="zh-Hans" lang="zh-Hans">简中</a></nav>'
def locales_head(pt,en,zh): return locale_css+''.join(f'<link rel="alternate" hreflang="{l}" href="https://mescla.ai{u}">' for l,u in (('pt-BR',pt),('en',en),('zh-Hans',zh),('x-default',pt)))
# Home (nov/2026): template versionado em content/home.html, gerado por scripts/home_v3.py.
(ROOT/'index.html').write_text(render_home())
for d in segments:
    slug=d['slug'];url=f'https://mescla.ai/para/{slug}/';title=f"Mescla · Funcionários digitais para {d['label'].lower()}"
    page_version=slug+'-2026-11-08'
    workflow_attr=' data-workflow="sector"' if d.get('tasks') else ''
    # Sem JavaScript, o link leva esta mensagem; com JavaScript, measurement.js parte de data-contact-message.
    mine=d['short'].replace('seu ','o meu ',1).replace('sua ','a minha ',1)
    message=f"{contact_message}\nSegmento: {d['label']}\nSobre {mine}:\nO trabalho que mais pesa hoje:"
    wa='https://wa.me/'+phone+'?text='+quote(message)
    rows=''.join(f'<article class="routine"><span class="section-no" aria-hidden="true">0{i+1}</span><h3>{e(t)}</h3><p>{e(p)}</p></article>' for i,(t,p) in enumerate(d['outcomes']))
    actor=lambda role: ('Agente' if role=='agent' else 'Pessoa') if slug=='creators' or d.get('tasks') else ('Agentes de IA e ferramentas' if role=='agent' else 'Você e sua equipe')
    steps=''.join(f'<li><span class="process-emblem {role}">{ui_icon("bot" if role=="agent" else "user-round")}</span><div><p class="process-meta {"agent" if role=="agent" else ""}">{actor(role)}</p><h3>{e(t)}</h3><p>{e(p)}</p></div></li>' for role,t,p in d['steps'])
    options=''.join(f'<option value="{e(key)}">{e(label)}</option>' for key,label in d['interests'])
    faq=d['faq']+ [('O que entra na memória compartilhada?', 'As referências, os processos e as decisões que sua empresa escolhe registrar para esse trabalho. Definimos fontes, responsáveis pela atualização e acessos por equipe ou projeto. Conversas pessoais e materiais de outros clientes não entram automaticamente nessa base.'), ('Preciso entender os termos técnicos da IA?', 'Não. RAG, MCP, APIs, tokens e configurações ficam com a Mescla. Você traz o conhecimento do trabalho e participa da revisão das entregas. Orientamos sua equipe a usar o ambiente, sem precisar programar.')]+[(d['question'],d['answer']),('Como começamos?',start_text)]
    faq_html=''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in faq)
    contact_note=f'<p class="sector-contact-note">{e(d["contact_note"])}</p>' if d.get('contact_note') else ''
    example_section=f'''<section class="section example" id="aplicacao" aria-labelledby="example-title"><div class="wrap example-layout"><div class="example-copy"><p class="eyebrow">Uma aplicação possível</p><h2 id="example-title">{e(d['example'])}</h2><p class="lead">{e(d['example_intro'])}</p><p class="example-label">Exemplo ilustrativo · escopo definido por projeto</p></div><ol class="process-list">{steps}</ol></div></section>'''
    if d.get('tasks'):
        example_section=example_section.replace('</div><ol class="process-list">', '<a class="text-link sector-flow-contact" href="#conversar">Conversar sobre esse fluxo '+ui_icon('arrow-up-right')+'</a></div><ol class="process-list">')
    middle=(example_section+'\n'+tools_section(d)) if d.get('tasks') else (tools_section(d)+'\n'+example_section)
    content=f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#FBFAFD"><title>{e(title)}</title><meta name="description" content="{e(d['description'])}"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(d['description'])}"><meta property="og:url" content="{url}"><link rel="icon" type="image/svg+xml" href="{favicon}"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{font}<style>{css}</style><link rel="stylesheet" href="{style_href}"><link rel="stylesheet" href="{experience_href}">{locales_head(f"/para/{slug}/",f"/en/for/{locale_slug[slug]}/",f"/zh/for/{locale_slug[slug]}/")}</head>
<body data-segment="{slug}" data-segment-label="{e(d['label'])}" data-page-version="{page_version}"{workflow_attr}>
<a class="skip" href="#principal">Pular para o conteúdo</a>
<header class="nav lp-nav"><div class="wrap nav-inner">{brand('/')}<a class="back-home" href="/#aplicacoes" data-attribution-link>Conhecer a Mescla</a><a class="nav-contact" href="#conversar">Diagnóstico gratuito <span aria-hidden="true">↗</span></a>{locales_nav(f"/para/{slug}/",f"/en/for/{locale_slug[slug]}/",f"/zh/for/{locale_slug[slug]}/")}</div></header>
<main id="principal">
<section class="hero lp-hero" aria-labelledby="hero-title"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">{e(d['intro'])}</p><h1 id="hero-title"><span>{e(d['headline'][0])}</span> <em>{e(d['headline'][1])}</em></h1><p class="lead">{e(d['lead'])}</p><div class="hero-actions"><a class="btn" href="#conversar" data-intent>Fazer o diagnóstico gratuito <span class="arrow" aria-hidden="true">↗</span></a><a class="text-link" href="#aplicacao">{e(d.get("secondary_cta", "Ver uma aplicação"))} <span aria-hidden="true">↓</span></a></div>{contact_note}<p class="audience">{e(d['context'])}</p><p class="technical-promise">{ui_icon("check")}A parte técnica fica com a Mescla.</p></div>{motion_surface(slug,hero_surface(d))}</div></section>
{value_section(d)}
{middle}
{ai_section(d)}
{pilot_section(d)}
<section class="section lp-faq" aria-labelledby="faq-title"><div class="wrap faq-grid"><div><p class="eyebrow">Antes de começar</p><h2 id="faq-title">O que vale<br>esclarecer primeiro.</h2></div><div class="faq-list">{faq_html}</div></div></section>
<section class="contact lp-cta" id="conversar" aria-labelledby="contact-title"><div class="wrap contact-grid"><div><p class="eyebrow">Diagnóstico gratuito</p><h2 id="contact-title">{e(d['contact_title'])}</h2><p>{e(d['contact_text'])}</p><span class="contact-note">Envie seu pedido por aqui. Você só contrata se fizer sentido.</span></div><div><div class="contact-fallback"><a class="btn" href="{wa}" target="_blank" rel="noopener noreferrer" data-contact data-contact-message="{e(contact_message)}" data-placement="landing">Fazer o diagnóstico gratuito <span class="arrow" aria-hidden="true">↗</span></a></div>
<form class="qualifier" action="/api/lead" method="post" data-contact-message="{e(contact_message)}" aria-describedby="lead-privacy" hidden>
<fieldset data-lead-fields><legend class="sr-only">Seu pedido para a Mescla</legend>
<div class="field"><label for="lead-name">Seu nome</label><input id="lead-name" name="nome" type="text" autocomplete="name" maxlength="120" required></div>
<div class="field"><label for="lead-phone">Seu WhatsApp com DDD</label><input id="lead-phone" name="telefone" type="tel" inputmode="tel" autocomplete="tel" maxlength="32" required placeholder="Ex.: +55 11 99999-9999"></div>
<div class="field"><label for="team-size">Quantas pessoas participam do trabalho?</label><select id="team-size" name="equipe" required><option value="">Selecione</option><option value="solo">Só eu</option><option value="2-5">2 a 5 pessoas</option><option value="6-15">6 a 15 pessoas</option><option value="16+">16 pessoas ou mais</option></select></div>
<div class="field"><label for="interest">Onde você mais precisa de apoio?</label><select id="interest" name="interesse" required><option value="">Selecione</option>{options}<option value="outra_rotina">Em outra parte do trabalho</option></select></div>
<div class="field"><label for="goal">O que você quer conseguir? <span class="muted">(opcional)</span></label><textarea id="goal" name="trabalho" maxlength="500" placeholder="Conte o resultado que faria diferença para você."></textarea></div>
<button class="btn" type="submit" data-lead-submit>Salvar meu pedido <span class="arrow" aria-hidden="true">→</span></button>
</fieldset>
<p class="form-note" id="lead-privacy">Ao salvar, você envia seu nome, WhatsApp e as informações do pedido para a Mescla responder ao seu contato. Isso não inscreve você em mensagens de marketing. <a href="/privacidade/">Como usamos essas informações</a>.</p>
<p class="lead-status" data-lead-status role="status" aria-live="polite" aria-atomic="true" tabindex="-1"></p>
<div class="lead-success" data-lead-success hidden><p>Se quiser, continue a conversa no WhatsApp com a referência do seu pedido.</p><a class="btn" data-lead-whatsapp href="https://wa.me/{phone}" target="_blank" rel="noopener noreferrer">Continuar no WhatsApp <span class="arrow" aria-hidden="true">↗</span></a><button class="lead-new" type="button" data-lead-new>Fazer uma nova solicitação</button></div>
</form></div></div></section>
</main>{footer}<script src="/assets/measurement-config.js"></script><script src="/assets/measurement.js" defer></script><script type="module" src="{motion_href}"></script></body></html>'''
    out=ROOT/'para'/slug/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(content)
# Public data-use notice describes the actual contact behavior; no legal or compliance claims.
privacy=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mescla · Uso das informações</title><meta name="description" content="Como a Mescla usa as informações de contato e a origem das campanhas."><link rel="canonical" href="https://mescla.ai/privacidade/"><link rel="icon" type="image/svg+xml" href="{favicon}">{font}<style>{css}</style><link rel="stylesheet" href="{style_href}"><link rel="stylesheet" href="{experience_href}">{locales_head("/privacidade/","/en/privacy/","/zh/privacy/")}</head><body data-segment="privacidade" data-page-version="{version}"><header class="nav"><div class="wrap nav-inner">{brand('/')}<a class="back-home" href="/">Página principal</a>{locales_nav("/privacidade/","/en/privacy/","/zh/privacy/")}</div></header><main class="section" id="principal"><div class="wrap" style="max-width:800px"><p class="eyebrow">Uso das informações · atualizado em 18 de novembro de 2026</p><h1 style="font-size:54px;margin:24px 0">Uma conversa começa com transparência.</h1><p class="lead">A Mescla usa as informações que você compartilha para entender sua rotina, responder ao contato e avaliar um projeto com você. Você também pode entrar em contato sobre aprendizagem; esse contato não realiza uma inscrição automática.</p><h2 style="font-size:32px;margin:36px 0 15px">O que você informa</h2><p>Nas páginas de aplicações, o formulário pede seu nome e WhatsApp, além do tamanho da equipe, da área de interesse e, se você quiser, do trabalho que deseja melhorar. Ao salvar o pedido, essas informações são enviadas ao atendimento da Mescla para registrar e responder ao seu contato. Só mostramos que o pedido foi recebido após a confirmação do sistema. Esse contato não inscreve você em campanhas ou mensagens de marketing. Depois, você pode abrir o WhatsApp com a referência do pedido e revisar a mensagem antes de enviar. Sem JavaScript, o contato continua disponível pelo link direto do WhatsApp.</p><h2 style="font-size:32px;margin:36px 0 15px">De onde veio o contato</h2><p>O endereço que trouxe você ao site pode conter identificadores de campanha, como origem, anúncio e público. As referências de origem, meio, campanha, conteúdo e termo podem acompanhar seu pedido para ajudar a Mescla a entender quais aplicações despertam interesse. O navegador pode manter essas referências durante a sessão para preservar a origem entre as páginas. Também guarda um identificador aleatório da solicitação durante a sessão para reconhecer retentativas; o formulário não salva seu nome, telefone ou texto livre no armazenamento do navegador.</p><h2 style="font-size:32px;margin:36px 0 15px">Medição opcional de visitas</h2><p>Se você permitir, carregamos o Google Tag Manager e o Google Analytics para medir visitas, páginas e cliques, origem das campanhas e interesse nas aplicações da Mescla. O Analytics usa cookies, como _ga, para distinguir navegadores e sessões, e recebe dados técnicos sobre dispositivo e navegação. Os dados são processados pelo Google e podem ser tratados fora do Brasil, conforme a <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">política de privacidade do Google</a>.</p><p>Não enviamos ao Analytics o texto livre do resultado desejado, o conteúdo da mensagem do WhatsApp, nomes, e-mails ou telefones preenchidos no formulário. Os eventos de qualificação usam apenas opções de tamanho da equipe e área de interesse. O evento de pedido recebido só é emitido após confirmação do sistema. Abertura do WhatsApp indica intenção de contato, não confirma uma mensagem enviada ou uma venda. Não ativamos publicidade personalizada, Meta Pixel ou gravações de sessões nesta integração.</p><p>Você pode continuar sem medição. A escolha fica salva neste navegador e pode ser alterada no botão “Preferências de medição”, no rodapé das páginas de apresentação. Ao recusar ou retirar a permissão, o Analytics deixa de carregar e os cookies de Analytics deste site são removidos; isso não apaga automaticamente dados já recebidos pelo Google. O formulário e o contato pelo WhatsApp funcionam independentemente dessa escolha.</p><h2 style="font-size:32px;margin:36px 0 15px">Serviços envolvidos</h2><p>O site é servido com apoio de serviços de hospedagem e distribuição de conteúdo, que podem registrar dados técnicos de acesso. Os links de conversa abrem o WhatsApp, sujeito às condições e políticas do próprio serviço. Não compartilhe senhas, documentos de clientes ou informações confidenciais no primeiro contato.</p><h2 style="font-size:32px;margin:36px 0 15px">Suas informações</h2><p>Para conversar sobre o uso das suas informações, pedir correção ou solicitar exclusão dos dados que compartilhou com a Mescla, entre em contato pelo <a href="https://wa.me/{phone}?text=Quero%20conversar%20sobre%20o%20uso%20das%20minhas%20informa%C3%A7%C3%B5es." target="_blank" rel="noopener noreferrer">WhatsApp da Mescla</a>.</p><p style="margin-top:30px"><a href="/">Voltar para a página principal</a></p></div></main>{footer}</body></html>'''
(ROOT/'privacidade').mkdir(exist_ok=True);(ROOT/'privacidade/index.html').write_text(privacy)
# /prisma/ (nov/2026): o nome Prisma saiu da marca. A rota fica no pacote e leva ao diagnóstico na Home, mantendo os parâmetros de campanha.
prisma_redirect='''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mescla · Diagnóstico gratuito</title><meta name="robots" content="noindex"><link rel="canonical" href="https://mescla.ai/prisma/"><meta http-equiv="refresh" content="0; url=/#diagnostico"><script>location.replace('/'+location.search+'#diagnostico')</script><style>body{font-family:system-ui,sans-serif;margin:0;padding:48px 24px;color:#1B1930;background:#FBFAFD}a{color:#116C60}</style></head><body><main><h1>O diagnóstico gratuito da Mescla fica na página principal.</h1><p><a href="/#diagnostico">Ir para o diagnóstico</a></p></main></body></html>'''
(ROOT/'prisma').mkdir(exist_ok=True)
(ROOT/'prisma/index.html').write_text(prisma_redirect)
# Version the contact script so cached prior releases recognize new page segments.
config_href='/assets/measurement-config.js?v='+hashlib.sha256((ROOT/'assets/measurement-config.js').read_bytes()).hexdigest()[:12]
measurement_href='/assets/measurement.js?v='+hashlib.sha256((ROOT/'assets/measurement.js').read_bytes()).hexdigest()[:12]
for public_path in PUBLIC_FILES:
    if public_path.endswith('.html'):
        page=ROOT/public_path
        source=re.sub(r'src="/assets/measurement-config\.js(?:\?[^\"]*)?"',lambda _:f'src="{config_href}"',page.read_text())
        page.write_text(re.sub(r'src="/assets/measurement\.js(?:\?[^\"]*)?"',lambda _:f'src="{measurement_href}"',source))
# This explicit list prevents docs, raw leads, local configuration or repository files entering the web root.
files=PUBLIC_FILES
if all((ROOT/f).is_file() for f in files):
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as tar:
        for f in sorted(files):
            b=(ROOT/f).read_bytes();info=tarfile.TarInfo(f);info.size=len(b);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(b))
    (ROOT/'site.tar.gz').write_bytes(gzip.compress(stream.getvalue(),mtime=0))
    print(f'Built Home + 5 segment pages + /prisma redirect + privacy; deployment bundle: {(ROOT/"site.tar.gz").stat().st_size} bytes.')
else:print('Pages built. Bundle waits for measurement assets.')
