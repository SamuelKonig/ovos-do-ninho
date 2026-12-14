"""Build the English edition of Ovos do Ninho from the Portuguese master.
Usage: python3 build_en.py <src.html> <out.html>"""
import re, sys, json
sys.path.insert(0, __import__('os').path.dirname(__file__))
from scan import scan_js

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

def R(a, b, cnt=None):
    global s
    n = s.count(a)
    assert n >= 1 and (cnt is None or n == cnt), (n, a[:80])
    s = s.replace(a, b)

# ---------- 1. code-level rewrites (grammar, number format, word order) ----------
R("function fmtR(v){return 'R$ '+v.toFixed(2).replace('.',',').replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');}",
  "function fmtR(v){return 'R$ '+v.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});}", 1)
s = s.replace(".replace('.',',')", "")
R("${VS.name} carregad${fem()?'a':'o'} com ${VS.cap} dz. Bora pros varejões!", "${VS.name} loaded with ${VS.cap} doz. Off to the markets!", 1)
R("toast(`${VS.name} carregad${fem()?'a':'o'}: ${VS.cap} dz`,'good')", "toast(`${VS.name} loaded: ${VS.cap} doz`,'good')", 1)
R("msg=`${VS.name} pront${fem()?'a':'o'} para o próximo turno.`", "msg=`${VS.name} ready for the next shift.`", 1)
R("<h3>Pintura ${fem()?'da':'do'} ${VS.name} · ${fmtR(PAINT)}</h3>", "<h3>${VS.name} paint job · ${fmtR(PAINT)}</h3>", 1)
R("`${label} −${n} ovo${n>1?'s':''}`", "`${label} −${n} egg${n>1?'s':''}`", 1)
R("`${best} −${n} ovo${n>1?'s':''}`", "`${best} −${n} egg${n>1?'s':''}`", 1)
R("label:`Entregue ${best.dz} dz no ${v.custom?'':'Varejão '}${v.name}`", "label:`Deliver ${best.dz} doz to ${v.name}${v.custom?'':' market'}`", 1)
R("toast(`${d} dz no ${v.name} · +${fmtR(pay)}${o.dz>0?` (faltam ${o.dz} dz)`:''}`,'good')",
  "toast(`${d} doz to ${v.name} · +${fmtR(pay)}${o.dz>0?` (${o.dz} doz to go)`:''}`,'good')", 1)
R("toast(`Onda ${G.wave}! ${G.toSpawn} zumbis vindo`,'bad')", "toast(`Wave ${G.wave}! ${G.toSpawn} zombies coming`,'bad')", 1)
R("toast(`Onda ${G.wave} vencida! +${fmtR(bonus)}`,'good')", "toast(`Wave ${G.wave} cleared! +${fmtR(bonus)}`,'good')", 1)
R("`${u.name} melhorado.`", "`${u.name} upgraded.`", 1)
R("`${u.name} melhorada.`", "`${u.name} upgraded.`", 1)
R("`${v.name} comprado! Ele já está na garagem.`", "`${v.name} bought! It is in the garage.`", 1)
R("`Motor ${nx.name} instalado na Perua!`", "`${nx.name} engine installed in the Wagon!`", 1)
R("<h3>Motor da Perua</h3>", "<h3>Wagon engine</h3>", 1)
R("`Novo pedido: ${VAR[G.orders[G.orders.length-1].v].name}`", "`New order: ${VAR[G.orders[G.orders.length-1].v].name}`", 1)
R("`Radar: ${Math.round(spd*3.6)} km/h na via de 40!`", "`Speed camera: ${Math.round(spd*3.6)} km/h in a 40 zone!`", 1)
R("toast(`${msg} Multa ${fmtR(v)}`,'bad')", "toast(`${msg} Fine ${fmtR(v)}`,'bad')", 1)
R("`Subiu para o nível ${b}!`", "`Level up! You are now level ${b}`", 1)

# ---------- 2. string literal translations (substring, longest first) ----------
T = {
# menu / hud / general
"Não foi possível carregar o motor 3D. Recarregue a página.": "Could not load the 3D engine. Please reload the page.",
"Cheat: +R$ 10.000!": "Cheat: +R$ 10,000!", "Cheat: +5 níveis!": "Cheat: +5 levels!", "Turno do dia": "Day shift", "Noite com chuva": "Rainy night", "Noite dos Zumbis": "Zombie Night",
"Noite dos Zumbis · libera no nível ": "Zombie Night · unlocks at level ",
"Noite dos Zumbis! Segure F (ou o botão Ovo) para atirar. Sobreviva até o amanhecer.": "Zombie Night! Hold F (or the Egg button) to shoot. Survive until dawn.",
"Noite de chuva: pista lisa e ovo mais frágil": "Rainy night: slippery roads and fragile eggs",
"Gráficos: ": "Graphics: ", "Gráficos no alto": "Graphics on high", "Gráficos leves: mais fluido": "Light graphics: smoother",
"'alto'": "'high'", "'leve'": "'light'",
"Câmera baixa": "Low camera", "Câmera alta": "High camera", "Câmera do motorista": "Driver camera",
"Farol ligado": "Headlights on", "Farol desligado": "Headlights off",
"Nível ": "Level ", " · Caixa ": " · Cash ", " · Ração ": " · Feed ",
"Seu melhor turno: ": "Your best shift: ", " dz entregues": " doz delivered",
"<h4>Pedidos</h4><li class=\"none\">Nenhum pedido agora</li>": "<h4>Orders</h4><li class=\"none\">No orders right now</li>",
"<h4>Pedidos</h4>": "<h4>Orders</h4>",
"Quebrados hoje: ": "Broken today: ", " ovos": " eggs",
"Aguarde o próximo pedido": "Wait for the next order", "Sem pedidos: aproveite e complete a carga": "No orders: top up your load",
"Vá até a granja e carregue a ": "Drive to the farm and load the ",
"Carregando… ": "Loading… ", "Abastecendo… ": "Refueling… ", "Reserva! Abasteça: ": "Low fuel! Refuel at: ",
"Abasteceu ": "Refueled ", "bomba da granja": "farm pump", " · farol": " · lights",
"Você chegou: pare no círculo": "You’re here: stop inside the circle",
"Sem dúzia inteira: volte à granja": "Not a full dozen left: go back to the farm",
"Gasolina na reserva! Procure um posto": "Fuel is low! Find a gas station",
"Pane seca! O guincho levou você ao posto: −R$ 80,00": "Out of fuel! The tow truck took you to a gas station: −R$ 80.00",
"Diesel": "Diesel", "Gasolina": "Gasoline",
"Prepare-se…": "Get ready…", "Onda ": "Wave ", "Próxima onda em ": "Next wave in ", " derrubados": " knocked down", " zumbis · ": " zombies · ",
"Zumbis atravessando! Eles só querem passar.": "Zombies crossing! They just want to get by.",
"Sem ovos para o canhão! Recarregue na granja.": "No eggs for the cannon! Reload at the farm.",
"Zumbi batendo na lataria! Acelera ou atira!": "A zombie is pounding the bodywork! Speed up or shoot!",
"A lataria não aguentou!": "The bodywork gave out!",
"Estrada para o Assentamento Bela Vista liberada!": "Road to the Bela Vista settlement is open!",
"Estrada para Américo Brasiliense liberada!": "Road to Américo Brasiliense is open!",
"Estrada para São Carlos liberada!": "Road to São Carlos is open!",
"O Jipinho 4x4 e a Picape 4x4 estão à venda na garagem!": "The Mini Jeep 4x4 and the Pickup 4x4 are for sale in the garage!",
"O Furgão está à venda na garagem!": "The Van is for sale in the garage!",
"Nível 3 libera o Assentamento Bela Vista": "Level 3 unlocks the Bela Vista settlement",
"Nível 5 libera a estrada para Américo Brasiliense": "Level 5 unlocks the road to Américo Brasiliense",
"Nível 10 libera a estrada para São Carlos": "Level 10 unlocks the road to São Carlos",
"Nível 15 libera a compra do Furgão": "Level 15 lets you buy the Van",
"Tudo liberado. Agora é faturar!": "Everything unlocked. Time to cash in!",
"Ração acabando: ": "Chicken feed running low: ",
"Ração acabou: comprou 100 kg (−": "Out of feed: bought 100 kg (−",
"Sem ração e sem caixa! As galinhas não botaram. Faça entregas para juntar dinheiro.": "No feed and no cash! The hens didn’t lay. Make deliveries to earn money.",
"A ração das galinhas acabou! Compre mais na garagem ou ao carregar na granja.": "The chicken feed ran out! Buy more in the garage or when loading at the farm.",
# breakage / driving
"Paralelepípedo rápido demais!": "Too fast on cobblestones!",
"Paralelepípedo: acima de 45 km/h quebra ovo": "Cobblestones: over 45 km/h breaks eggs",
"Costela de vaca!": "Washboard road!", "Costela de vaca na estrada: segura o pé": "Washboard road ahead: ease off",
"Fora da estrada!": "Off the road!", "Terra batida a mil!": "Way too fast on dirt!", "Curva fechada!": "Sharp turn!",
"Freada brusca!": "Hard braking!", "Buraco!": "Pothole!", "Lombada!": "Speed bump!", "Batida!": "Crash!",
"Avançou o sinal vermelho!": "Ran a red light!",
# end screen
"FIM DO TURNO · 12:00": "END OF SHIFT · 12:00", "AMANHECEU · 05:30": "DAWN · 05:30", "A LATARIA NÃO AGUENTOU": "THE BODYWORK GAVE OUT",
"Sobreviveu no sufoco!": "Survived by a hair!", "Belo serviço com o canhão de ovos!": "Nice work with the egg cannon!",
"Noite perfeita: Araraquara agradece!": "Perfect night: Araraquara thanks you!",
"Os zumbis levaram a melhor desta vez.": "The zombies won this time.",
"Dia difícil na estrada. Amanhã tem mais.": "Tough day on the road. Tomorrow is another day.",
"Deu pra pagar a ração das galinhas.": "Enough to pay for the chicken feed.",
"Bom turno! Os varejões gostaram.": "Good shift! The markets are happy.",
"Turno perfeito: ovo inteiro e dinheiro no bolso!": "Perfect shift: whole eggs and money in your pocket!",
"Ondas vencidas": "Waves cleared", "Zumbis derrubados": "Zombies knocked down", "Ovos atirados": "Eggs fired", "Lataria": "Bodywork",
"Faturamento": "Revenue", "Dúzias entregues": "Dozens delivered", "Pedidos no prazo": "Orders on time", "Pedidos atrasados": "Late orders",
"Multas e guincho": "Fines and towing", "Ração usada": "Feed used", " · comprou ": " · bought ", "Ração no estoque": "Feed in stock",
"Experiência": "Experience", " XP · nível ": " XP · level ", "Caixa da granja": "Farm cash", "Ovos quebrados": "Broken eggs", "Aproveitamento": "Eggs delivered whole",
# garage
"Capacidade de carga": "Cargo capacity", "Suspensão reforçada": "Heavy-duty suspension", "Tanque de gasolina": "Bigger fuel tank", "Canhão de ovos": "Egg cannon",
", no máximo": ", maxed out", " L, no máximo": " L, maxed out", " dz, no máximo": " doz, maxed out", " tiros/s, no máximo": " shots/s, maxed out", " tiros/s": " shots/s",
"Quebra ": "Breaks ", "% menos ovo": "% fewer eggs", "Quebra 20% menos ovo nos buracos e batidas": "Breaks 20% fewer eggs on potholes and crashes",
"Quebra 50% menos ovo, no máximo": "Breaks 50% fewer eggs, maxed out", "Dano ": "Damage ",
"Shift ou botão Nitro: +30% de velocidade por 3 s. Vale em todos os modos.": "Shift or the Nitro button: +30% speed for 3 s. Works in every mode.",
"% de velocidade · ": "% speed · ", "+55% de velocidade por 5,5 s, no máximo": "+55% speed for 5.5 s, maxed out",
" · vale para todos os veículos": " · applies to every vehicle", " · vale só para a Perua": " · Wagon only", " · vale só para a Picape": " · Pickup only",
"O silo está vazio!": "The silo is empty!", "Dá para mais ": "Enough for ",
" kg no silo</b><small>Cada 300 ovos entregues gastam 100 kg. Sem ração, as galinhas não botam e não dá para carregar. ": " kg in the silo</b><small>Every 300 eggs delivered use 100 kg. Without feed the hens don’t lay and you can’t load. ",
"Instalado: +14% de velocidade, +30% de arranque e 15% menos consumo.": "Installed: +14% top speed, +30% acceleration and 15% better mileage.",
"O 3.0 Turbo Diesel dá +14% de velocidade, +30% de arranque e gasta 15% menos.": "The 3.0 Turbo Diesel gives +14% top speed, +30% acceleration and uses 15% less fuel.",
"2.8 Diesel original": "Stock 2.8 Diesel", "1.6 original": "Stock 1.6", "1.8 envenenado": "Tuned 1.8",
"</span><small>Velocidade máxima ": "</span><small>Top speed ", " km/h com o ": " km/h with the ",
"<button class=\"gbtn alt\" disabled>Em uso</button>": "<button class=\"gbtn alt\" disabled>In use</button>",
"<button class=\"gbtn alt\" disabled>Instalado</button>": "<button class=\"gbtn alt\" disabled>Installed</button>",
"<button class=\"gbtn alt\" disabled>Máximo</button>": "<button class=\"gbtn alt\" disabled>Maxed</button>",
"\">Usar</button>": "\">Use</button>", "<button class=\"gbtn\" disabled>Libera no nível ": "<button class=\"gbtn\" disabled>Unlocks at level ",
">Comprar ": ">Buy ", "'Comprar '": "'Buy '",
"<small style=\"display:block\">Libera no nível ": "<small style=\"display:block\">Unlocks at level ",
": canhão de ovos no teto e nitro.</small>": ": roof egg cannon and nitro.</small>",
"</b><small>caixa da granja</small></div></div>\n  <div class=\"gsec\"><h3>Veículo</h3>": "</b><small>farm cash</small></div></div>\n  <div class=\"gsec\"><h3>Vehicle</h3>",
"<h3>Melhorias</h3>": "<h3>Upgrades</h3>", "<h3>Ração das galinhas</h3>": "<h3>Chicken feed</h3>", "<h3>Noite dos Zumbis</h3>": "<h3>Zombie Night</h3>",
"<h3>Motor da Picape</h3>": "<h3>Pickup engine</h3>",
"<h3>Progresso salvo neste aparelho</h3>": "<h3>Progress saved on this device</h3>",
">Copiar código<": ">Copy code<", ">Colar código<": ">Paste code<", "Toque de novo para zerar": "Tap again to reset", "Zerar progresso": "Reset progress",
">Voltar<": ">Back<", "Cole aqui o código NINHO1...": "Paste your NINHO1... code here", ">Carregar progresso<": ">Load progress<",
"Ágil e econômica. Começa com 40 dz e 40 L.": "Nimble and thrifty. Starts with 40 doz and 40 L.",
"Jipinho 4x4 com quebra-mato, snorkel e bagageiro. Leva menos (30 dz), mas quebra 35% menos ovo, anda bem fora do asfalto, aguenta o dobro dos zumbis e passa por cima deles a partir de 15 km/h.":
  "4x4 mini jeep with bull bar, snorkel and roof rack. Carries less (30 doz), but breaks 35% fewer eggs, handles dirt well, takes twice the zombie hits and runs them over above 15 km/h.",
"Lenta e balança nas curvas, mas leva muito mais. Começa com 100 dz e 45 L.": "Slow and sways in corners, but carries much more. Starts with 100 doz and 45 L.",
"Picape 4x4 cabine dupla, quadrada, com quebra-mato, snorkel, santo antônio e barra de luz. Leva 34 dz, tanque de 70 L, quebra 40% menos ovo, anda bem na terra e aguenta zumbi. Aceita motor 3.0 Turbo Diesel.":
  "Boxy double-cab 4x4 pickup with bull bar, snorkel, roll bar and light bar. Carries 34 doz, 70 L tank, breaks 40% fewer eggs, handles dirt well and can take zombies. Accepts the 3.0 Turbo Diesel engine.",
"Jipinho 4x4 comprado! Ele já está na garagem.": "Mini Jeep 4x4 bought! It is in the garage.",
"Picape 4x4 comprada! Ela já está na garagem.": "Pickup 4x4 bought! It is in the garage.",
"Motor 3.0 Turbo Diesel instalado na Picape!": "3.0 Turbo Diesel engine installed in the Pickup!",
"Caixa insuficiente para a pintura.": "Not enough cash for the paint job.", "Pintura nova!": "Fresh paint!", "Nitro instalado!": "Nitro installed!",
"Código copiado. Cole no outro aparelho em Garagem > Colar código.": "Code copied. Paste it on the other device under Garage > Paste code.",
"Copiando o código…": "Copying the code…", "Progresso carregado!": "Progress loaded!", "Código inválido. Confira se copiou ele inteiro.": "Invalid code. Make sure you copied all of it.",
"Isso apaga nível, caixa, melhorias, o Jipinho, a Picape e o Furgão. Toque de novo para confirmar.": "This erases your level, cash, upgrades, the Mini Jeep, the Pickup and the Van. Tap again to confirm.",
"Progresso zerado. Começando do nível 1.": "Progress reset. Starting from level 1.",
" kg de ração no silo.": " kg of feed in the silo.",
# vehicles & colours
"Perua 94": "Wagon 94", "Jipinho 4x4": "Mini Jeep 4x4", "Picape 4x4": "Pickup 4x4", "Furgão": "Van",
"Verde original": "Original green", "Vermelho": "Red", "Azul claro": "Light blue", "Azul": "Blue", "Branco": "White", "Prata": "Silver",
"Preto": "Black", "Amarelo": "Yellow", "Bege": "Beige", "Vinho": "Wine", "Verde oliva": "Olive green", "Areia": "Sand",
# places
"Centro de Américo": "Américo Downtown", "Américo Norte": "Américo North", "Centro de São Carlos": "São Carlos Downtown",
"Bela Vista Sul": "Bela Vista South", "Assentamento Bela Vista": "Bela Vista Settlement",
"Posto Araraquara": "Araraquara Gas", "Posto Américo": "Américo Gas", "Posto São Carlos": "São Carlos Gas",
# signs & textures
"VAREJÃO": "MARKET", "PARE": "STOP", "AUTO": "GAS", "POSTO": "STATION", "GASOLINA": "GASOLINE", "ETANOL": "ETHANOL", "DIESEL": "DIESEL",
"CONVENIÊNCIA 24H": "24H CONVENIENCE", "PREFEITURA MUNICIPAL": "CITY HALL", "LOMBADA": "SPEED BUMP",
"CUIDADO|GALINHAS": "CAUTION|CHICKENS", "ESTRADA|IRREGULAR": "ROUGH|ROAD",
"INTERDITADO|NÍVEL 3": "CLOSED|LEVEL 3", "INTERDITADO|NÍVEL 5": "CLOSED|LEVEL 5", "INTERDITADO|NÍVEL 10": "CLOSED|LEVEL 10",
"FISCALIZAÇÃO": "SPEED", "ELETRÔNICA": "CAMERA", "Máx. 40 km/h": "Max 40 km/h", "EXPEDIÇÃO": "SHIPPING",
"GALINHAS CAIPIRAS": "FREE-RANGE HENS", "INDÚSTRIA DE SUCO DE LARANJA": "ORANGE JUICE FACTORY", "Sucos Morada do Sol": "Morada do Sol Juices",
"ATACADO E VAREJO": "WHOLESALE & RETAIL", "ASSENTAMENTO BELA VISTA": "BELA VISTA SETTLEMENT", "ASSENTAMENTO|BELA VISTA": "BELA VISTA|SETTLEMENT",
"ARARAQUARA|Morada do Sol": "ARARAQUARA|Home of the Sun", "AMÉRICO BRASILIENSE|Bem-vindo": "AMÉRICO BRASILIENSE|Welcome",
"SÃO CARLOS|Capital da Tecnologia": "SÃO CARLOS|Tech Capital", "Granja · Araraquara-SP": "Egg farm · Araraquara, Brazil",
"12 OVOS CAIPIRAS": "12 FREE-RANGE EGGS",
# ADM (stripped from public builds anyway)
"Atalhos de teste. Este botão só aparece no claude.ai, nunca no site do Netlify. Nível ": "Test shortcuts. Level ",
"+R$ 5.000 no caixa.": "+R$ 5,000 cash.", "Subiu um nível.": "Up one level.", "Nível 8 ou mais.": "Level 8 or higher.", "Nível 15 ou mais.": "Level 15 or higher.",
"Todas as melhorias no máximo.": "All upgrades maxed.", "Tanque cheio no próximo turno.": "Full tank next shift.", "+500 kg de ração no silo.": "+500 kg of feed in the silo.",
">Jogar Noite dos Zumbis agora<": ">Play Zombie Night now<", ">Ir para nível 8<": ">Go to level 8<", ">Ir para nível 15<": ">Go to level 15<",
">+ 1 nível<": ">+ 1 level<", ">Melhorias no máximo<": ">Max upgrades<", ">Encher tanque<": ">Fill tank<", ">+500 kg de ração<": ">+500 kg feed<",
}
EXACT = {"Centro": "Downtown", "Varejão ": "Market ", "Lataria": "Bodywork"}

keys = sorted(T, key=len, reverse=True)
a = s.rindex('<script>') + 8; b = s.rindex('</script>')
js = s[a:b]
parts = scan_js(js)
outjs = []; last = 0
for st, en, t, q in parts:
    nt = t
    if t in EXACT: nt = EXACT[t]
    else:
        for k in keys:
            if k.startswith("'") and k.endswith("'"):
                continue
            if k in nt: nt = nt.replace(k, T[k])
    # quoted single-word keys like 'alto'
    if q == "'" and ("'" + t + "'") in T: nt = T["'" + t + "'"][1:-1]
    if nt != t: nt = re.sub(r'(?<=[\s\d}])dz\b', 'doz', nt)
    elif re.search(r'(?<=[\s\d])dz\b', t) and not t.startswith('#'): nt = re.sub(r'(?<=[\s\d])dz\b', 'doz', t)
    outjs.append(js[last:st]); outjs.append(nt); last = en
outjs.append(js[last:])
js2 = ''.join(outjs)
head, tail = s[:a], s[b:]

# ---------- 3. HTML / head ----------
H = [
('<html lang="pt-BR">', '<html lang="en">'),
('<title>Ovos do Ninho: Entregas</title>', '<title>Ovos do Ninho: Egg Delivery</title>'),
('12 OVOS CAIPIRAS · ENTREGAS', '12 FREE-RANGE EGGS · DELIVERIES'),
('Leve os ovos da granja até os varejões de Araraquara na Perua 94. Buraco, lombada, paralelepípedo, curva fechada e batida quebram ovo. Só recebe quem entrega inteiro.',
 'Haul eggs from the farm to the markets of Araraquara, Brazil, in a 1994 station wagon. Potholes, speed bumps, cobblestones, sharp turns and crashes break eggs. You only get paid for whole ones.'),
('>Turno do dia<', '>Day shift<'), ('>Noite com chuva<', '>Rainy night<'), ('>Noite dos Zumbis<', '>Zombie Night<'), ('>Garagem<', '>Garage<'),
('>Gráficos: alto<', '>Graphics: high<'),
('ou setas para dirigir (<kbd>S</kbd> freia e dá ré)', 'or arrow keys to drive (<kbd>S</kbd> brakes and reverses)'),
('<kbd>Espaço</kbd> freio de mão · <kbd>L</kbd> farol · <kbd>H</kbd> buzina · <kbd>C</kbd> câmera', '<kbd>Space</kbd> handbrake · <kbd>L</kbd> headlights · <kbd>H</kbd> horn · <kbd>C</kbd> camera'),
('<kbd>G</kbd> gráficos alto/leve · <kbd>Esc</kbd> pausa', '<kbd>G</kbd> graphics high/light · <kbd>Esc</kbd> pause'),
('Zumbis: o <b>mouse</b> mira e o clique segurado atira · <kbd>F</kbd> atira com mira automática · <kbd>Shift</kbd> nitro',
 'Zombies: aim with the <b>mouse</b> and hold click to shoot · <kbd>F</kbd> auto-aim fire · <kbd>Shift</kbd> nitro'),
('Pare dentro do círculo para carregar na granja ou entregar no varejão.', 'Stop inside the circle to load at the farm or deliver at a market.'),
('Carregando o motor 3D…', 'Loading the 3D engine…'),
('06:00 · Turno do dia', '06:00 · Day shift'), ('>Nível 1<', '>Level 1<'), ('Carregue a Perua na granja', 'Load the Wagon at the farm'),
('aria-label="Minimapa"', 'aria-label="Minimap"'), ('<span>Carga</span><span id="dz">0 dz</span>', '<span>Cargo</span><span id="dz">0 doz</span>'),
('>Quebrados hoje: 0<', '>Broken today: 0<'), ('<span id="fuelTxt">Gasolina</span>', '<span id="fuelTxt">Gasoline</span>'),
('>Onda 1<', '>Wave 1<'), ('<span class="hpl">Lataria</span>', '<span class="hpl">Bodywork</span>'),
('aria-label="Virar à esquerda"', 'aria-label="Turn left"'), ('aria-label="Virar à direita"', 'aria-label="Turn right"'),
('>Acelera<', '>Gas<'), ('>Freio<br>Ré<', '>Brake<br>Rev<'), ('>Bi-bi<', '>Honk<'), ('>Farol<', '>Lights<'), ('>Ovo<', '>Egg<'),
('aria-label="Trocar câmera">Câm<', 'aria-label="Switch camera">Cam<'),
('>FIM DO TURNO · 12:00<', '>END OF SHIFT · 12:00<'), ('>Jogar de novo<', '>Play again<'),
('>GARAGEM DA GRANJA<', '>FARM GARAGE<'), ('>PAINEL ADM<', '>ADMIN PANEL<'), ('>PAUSA<', '>PAUSED<'),
('A Perua está estacionada e os ovos estão seguros.', 'Your vehicle is parked and the eggs are safe.'),
('>Continuar<', '>Resume<'), ('>Encerrar turno<', '>End shift<'),
('content:" · atrasado"', 'content:" · late"'),
]
for x, y in H:
    assert x in head, x[:60]
    head = head.replace(x, y)
head = re.sub(r'<meta name="claude:search" content="[^"]*">',
  '<meta name="claude:search" content="3D browser driving game: haul free-range eggs in a green 90s station wagon from a Brazilian egg farm to town markets without breaking them. Potholes, speed bumps, cobblestones, sharp turns and crashes break eggs. Day shift, rainy night, Zombie Night with a roof egg cannon, garage upgrades, three towns, minimap, keyboard or touch controls.">', head)
s2 = head + js2 + tail
open(out, 'w', encoding='utf-8').write(s2)

# leftover report
left = []
for st, en, t, q in scan_js(js2):
    if re.search(r'[ãõçéêáíóúâÃÕÇÉÊÁÍÓÚÂ]', t) or re.search(r'\b(de|da|do|para|com|não|você|ovo|ovos|nível|pedido|turno|caixa|ração|garagem|comprar|usar|voltar|entregue|quebra)\b', t, re.I):
        left.append(t[:140])
json.dump(sorted(set(left)), open('left.json', 'w'), ensure_ascii=False, indent=0)
print('leftovers:', len(set(left)))
