# Genera specs50.json: 50 reels variados para Krashout
import json, random
R = random.Random(2026)
F = 'fotos/'; C = 'cut/'; S = '/home/claude/krashout-os/shop/'
RED = [210, 38, 26]; BLK = [12, 12, 12]

# fotos de bolsas (verticales, se ven bien a pantalla completa)
BAGS = {'Rojo': F + 'rojo-mar.jpg', 'Café': F + 'cafe-mar.jpg', 'Verde': F + 'verde-botas.jpg', 'Salvia': F + 'salvia-botas.jpg',
        'Marino': F + 'marino-pared.jpg', 'Chocolate': F + 'cafe-calle.jpg', 'Moka': F + 'cafe-blanco.jpg', 'Azul cielo': F + 'azul-tienda.jpg',
        'Rosa antiguo': F + 'rosa-manos.jpg', 'Ciruela': F + 'ciruela-bosque.jpg'}
BAGS_H = {'Camel': F + 'camel-negro.jpg', 'Chocolate L': F + 'blazer.jpg'}  # horizontales -> blurfit
MODELS = [S + 'bolsas/longchamp-ebano-hombro-l.jpg', S + 'bolsas/longchamp-fawn-hombro-m.jpg', S + 'bolsas/longchamp-granada-hombro-l.jpg',
          S + 'bolsas/longchamp-marino-hombro-m.jpg', S + 'bolsas/longchamp-negro-hombro-m.jpg', S + 'bolsas/longchamp-negro-mano-m.jpg',
          S + 'bolsas/longchamp-rosa-hombro-l.jpg']
LAND = [F + 'joshua-rojo.jpg', F + 'joshua-azul.jpg', F + 'desierto.jpg', F + 'saguaro.jpg', S + 'paisajes/arboles-rosa.jpg', S + 'paisajes/montana-rosa.jpg']
POSTERS = {'Heartbreaker': F + 'gorra-llamas.jpg', 'El Mago': F + 'gorra-mago.jpg', 'FTR Camo': F + 'gorra-camo.jpg'}
INTROS = [S + 'intro/intro-camo.jpg', S + 'intro/intro-diablo.jpg', S + 'intro/intro-llamas.jpg', S + 'intro/intro-mago.jpg', S + 'paisajes/hats-ojoazul-nubes.jpg']
CAPS = {'Heartbreaker': C + 'cap-heart.png', 'Ojo Azul': C + 'cap-ojoazul.png', 'Chucky': C + 'cap-chucky.png', 'Born Crazy': C + 'cap-borncrazy.png',
        'FTR Camo': C + 'cap-ftr.png', 'B Cross': C + 'cap-bcross.png', 'Blackout': C + 'cap-blackout.png', 'AB': C + 'cap-abz.png',
        'Son of God': C + 'cap-sonofgod.png', 'El Mago': C + 'cap-mago.png', 'Chucky Diablo': C + 'cap-chucky34.png'}
OFI = {'Heartbreaker': S + 'oficial/heartbreaker-frente.jpg', 'Ojo Azul': S + 'oficial/ojoazul-frente.jpg', 'Chucky': S + 'oficial/chucky-frente.jpg',
       'Born Crazy': S + 'oficial/borncrazy-frente.jpg', 'FTR Camo': S + 'oficial/ftr-frente.jpg', 'Blackout': S + 'oficial/blackout-frente.jpg',
       'AB': S + 'oficial/abz-frente.jpg', 'Son of God': S + 'oficial/sonofgod-frente.jpg', 'El Mago': S + 'oficial/elmago-frente.jpg'}
BAGCUT = [C + 'bag-rojo.png', C + 'bag-rojo-mar.png', C + 'bag-cafe-mar.png']
TRS = ['whip', 'slide', 'zoom', 'flash', 'glitch', 'spin', 'shake']
MOV = ['zin', 'zout', 'left', 'right', 'up', 'down']
HASH_B = '#longchamp #lepliage #bolsas #bolsasdemoda #outfit #fyp'
HASH_C = '#gorras #barbashats #31hats #baez #chuckyhats #streetwear #fyp'

def sc(img=None, beats=2, **k):
    d = {'beats': beats}
    if img: d['img'] = img
    d.update(k); return d
def bag_scene(name, beats=2, **k):
    if name in BAGS_H: return sc(BAGS_H[name], beats, mode='blurfit', **k)
    return sc(BAGS[name], beats, **k)
def poster(name, beats=4, **k):
    k.setdefault('ty', 0.075); k.setdefault('cy', 0.855); k.setdefault('tsize', 105)
    return sc(POSTERS[name], beats, mode='blurfit', notag=True, **k)
def capcut(name, bg=None, beats=4, **k):
    d = sc(None, beats, mode='cutout', fg=CAPS[name], fgw=k.pop('fgw', 0.84), **k)
    if bg: d['bg'] = bg
    else: d['color'] = k.get('color', [14, 13, 12])
    return d
def tr(): return R.choice(TRS)
def mv(): return R.choice(MOV)

V = {}; POST = {}
def add(name, spec, post):
    V[name] = spec; POST[name] = post

# 1) ¿Cuál es tu color? (4)
names = list(BAGS) + list(BAGS_H)
for n in range(4):
    pick = R.sample(names, 6)
    sc0 = bag_scene(pick[0], 4, title=['¿CUÁL ES\nTU COLOR?', 'ELIGE\nUNO', 'SOLO PUEDES\nQUEDARTE CON UNA', '¿CON CUÁL\nTE QUEDAS?'][n], box=RED, tr0='flash', move='zin')
    scs = [sc0] + [bag_scene(p, 2, tr=tr(), cap=p, move=mv()) for p in pick[1:]]
    scs[-1]['beats'] = 4; scs[-1]['cap'] = 'Comenta la tuya'
    add(f'color-{n+1}', {'bpm': R.choice([120, 124, 128]), 'music': 'house', 'key': R.choice('ADEG'), 'pulse': True, 'scenes': scs},
        f"¿Con cuál te quedas? Comenta tu color y te mandamos fotos y medidas por WhatsApp. {HASH_B}")

# 2) POV gorra (5)
pov = [('Heartbreaker', 'te llegó la gorra que nadie en tu ciudad tiene'), ('Ojo Azul', 'llegas a la carne asada con la gorra nueva'),
       ('Chucky', 'tu compa te pregunta dónde la compraste'), ('FTR Camo', 'por fin encontraste la que buscabas'), ('Born Crazy', 'abriste el paquete y era justo la que querías')]
for n, (cap, txt) in enumerate(pov):
    land = R.sample(LAND, 2)
    scs = [sc(R.choice(INTROS), 4, title='POV:', cap=txt, tr0='zoom', cy=0.6),
           capcut(cap, land[0], 4, tr='whip', cap=cap, grade=R.choice([None, 'neon'])),
           capcut(R.choice([c for c in CAPS if c != cap]), land[1], 2, tr='glitch'),
           sc(OFI.get(cap, OFI['Blackout']), 2, tr='flash', move='zin', cap='Pide la tuya')]
    add(f'pov-gorra-{n+1}', {'bpm': R.choice([128, 132, 136]), 'music': 'phonk', 'key': R.choice('EFG'), 'pulse': True, 'scenes': scs},
        f"POV: {txt}. Pide la tuya por WhatsApp, envíos a todo México. {HASH_C}")

# 3) Top 3 gorras (4)
for n in range(4):
    top = R.sample(list(CAPS), 3); bgc = R.choice([[14, 13, 12], [30, 8, 12], [8, 14, 30]])
    scs = [sc(R.choice(INTROS), 4, title=['TOP 3 GORRAS\nDE LA SEMANA', 'LAS 3 MÁS\nPEDIDAS', 'TOP 3 QUE\nSE AGOTAN', 'LAS 3 QUE\nTODOS QUIEREN'][n], box=RED, tr0='flash', ty=0.3)]
    for k, c in enumerate(top):
        scs.append(capcut(c, R.choice(LAND) if R.random() < 0.5 else None, 4, color=bgc, tr=R.choice(['zoom', 'shake', 'glitch']), title=f'#{3-k}', ty=0.17, tsize=220, cap=c))
    add(f'top3-gorras-{n+1}', {'bpm': 140, 'music': R.choice(['trap', 'phonk']), 'key': R.choice('ACE'), 'scenes': scs},
        f"Top 3 de la semana: {top[2]}, {top[1]} y {top[0]}. ¿Cuál te llevas? {HASH_C}")

# 4) ¿Qué tamaño es para ti? (3)
for n in range(3):
    a, b_, c = R.sample(names, 3)
    scs = [bag_scene(a, 4, title='¿QUÉ TAMAÑO\nES PARA TI?', box=BLK, tr0='zoom'),
           bag_scene(b_, 4, tr='whip', title='M', ty=0.18, tsize=260, cap='Para diario: cartera, cel, llaves y lo que salga'),
           bag_scene(c, 4, tr='whip', title='L', ty=0.18, tsize=260, cap='Para la uni o viaje: laptop, libreta y hasta el suéter'),
           sc(R.choice(MODELS), 2, tr='flash', cap='Te pasamos medidas por WhatsApp')]
    add(f'tamano-{n+1}', {'bpm': 122, 'music': 'house', 'key': R.choice('DG'), 'scenes': scs},
        f"¿M o L? Dinos para qué la quieres y te recomendamos la medida. Mándanos mensaje. {HASH_B}")

# 5) Desert / Vice City edition (5)
for n in range(5):
    items = R.sample(list(CAPS), 2) + [None]
    bag = R.choice(BAGCUT); lands = R.sample(LAND, 4)
    scs = [sc(lands[0], 4, title=['DESERT\nEDITION', 'NIGHT\nDROP', 'AFTER\nDARK', 'VICE\nNIGHTS', 'NEON\nCOLLECTION'][n], tr0='glitch', grade='neon', ty=0.3, tstyle='punch'),
           capcut(items[0], lands[1], 4, tr='glitch', grade='neon', cap=items[0]),
           sc(lands[2], 4, mode='cutout', bg=lands[2], fg=bag, fgw=0.78, tr='whip', grade='neon'),
           capcut(items[1], lands[3], 4, tr='zoom', grade='neon', cap=items[1])]
    add(f'neon-{n+1}', {'bpm': 104 if n % 2 else 96, 'music': 'trap', 'key': R.choice('ACDE'), 'grade': None, 'glow': [140, 20, 110], 'scenes': scs},
        f"Edición nocturna. Gorras y bolsas listas para salir. Pide por WhatsApp. {HASH_C} #longchamp")

# 6) Hay sabores: gorras al ritmo (3)
for n in range(3):
    picks = R.sample(list(CAPS), 8); cols = [[14, 13, 12], [210, 38, 26], [240, 235, 225], [20, 40, 90]]
    scs = [sc(R.choice(INTROS), 4, title=['HAY\nSABORES', 'ESCOGE\nLA TUYA', 'PARA TODOS\nLOS GUSTOS'][n], box=RED, tr0='zoom')]
    for k, c in enumerate(picks):
        scs.append(capcut(c, None, 1, color=cols[k % 4], tr='cut' if k % 2 else 'flash', fgw=0.9, move='still'))
    scs[-1]['beats'] = 3; scs[-1]['cap'] = '¿Cuál te llevas?'
    add(f'sabores-{n+1}', {'bpm': 130, 'music': 'phonk', 'key': R.choice('EG'), 'scenes': scs},
        f"Hay para todos los gustos. Comenta cuál te llevas. {HASH_C}")

# 7) 3 looks en 8 segundos (3)
for n in range(3):
    looks = R.sample(MODELS + [BAGS['Moka'], BAGS['Verde'], BAGS['Salvia'], BAGS['Chocolate']], 3)
    scs = [sc(looks[0], 3, title='3 LOOKS\n1 BOLSA FAVORITA', box=BLK, tr0='flash', ty=0.16),
           sc(looks[1], 3, tr='whip', cap='Look 2'), sc(looks[2], 3, tr='whip', cap='Look 3'),
           bag_scene(R.choice(names), 3, tr='spin', cap='¿Cuál va contigo?')]
    scs[0]['cap'] = 'Look 1'
    add(f'looks-{n+1}', {'bpm': 126, 'music': 'house', 'key': R.choice('AE'), 'pulse': True, 'scenes': scs},
        f"Tres looks, una bolsa que va con todo. ¿Cuál es tu estilo? {HASH_B}")

# 8) No compres sin saber esto (3)
tips = [['Mide lo que vas a cargar: laptop, libreta, cosmetiquera', 'Elige un color que combine con todo tu clóset', 'Pregunta por mayoreo si vendes'],
        ['La M es para diario y la L para la uni', 'Los tonos café y negro van con todo', 'Pide fotos reales antes de comprar'],
        ['Revisa que te manden fotos y video', 'Escoge color pensando en diario, no en una sola salida', 'Pregunta por envíos a tu ciudad']]
for n in range(3):
    imgs = R.sample(names, 4)
    scs = [bag_scene(imgs[0], 4, title='NO COMPRES\nUNA BOLSA SIN\nSABER ESTO', box=RED, tr0='zoom', ty=0.28, tsize=150)]
    for k in range(3):
        scs.append(bag_scene(imgs[k + 1], 4, tr=tr(), title=f'{k+1}', ty=0.17, tsize=220, cap=tips[n][k], cy=0.62))
    add(f'tips-{n+1}', {'bpm': 118, 'music': 'trap', 'key': R.choice('CD'), 'scenes': scs},
        f"Antes de comprar tu bolsa, guarda esto. ¿Dudas? Escríbenos. {HASH_B}")

# 9) Regalo de diciembre (4)
gtitles = ['EL REGALO\nQUE SÍ VA A USAR', 'REGALO\nRESUELTO', 'NAVIDAD\nSIN ESTRÉS', 'PARA ELLA\nPARA ÉL']
for n in range(4):
    if n == 3:
        scs = [bag_scene(R.choice(names), 4, title=gtitles[n], box=RED, tr0='flash'),
               bag_scene(R.choice(names), 4, tr='whip', cap='Para ella: una bolsa que use diario'),
               capcut(R.choice(list(CAPS)), R.choice(LAND), 4, tr='zoom', cap='Para él: la gorra que no tiene'),
               sc(R.choice(INTROS), 2, tr='flash', cap='Pídelo antes del 20')]
    else:
        im = R.sample(names, 3)
        scs = [bag_scene(im[0], 4, title=gtitles[n], box=RED, tr0='flash'),
               bag_scene(im[1], 3, tr=tr(), cap=['Lo va a usar diario', 'Cero riesgo de que no le guste', 'Una bolsa que dura años'][n]),
               bag_scene(im[2], 3, tr=tr(), cap='Pídelo con tiempo por WhatsApp')]
    add(f'regalo-{n+1}', {'bpm': 124, 'music': 'house', 'key': 'G', 'glow': [150, 20, 20], 'scenes': scs},
        f"Regalo de diciembre resuelto. Pídelo con tiempo y llega antes de Navidad. {HASH_B} #regalosnavidad")

# 10) Mira el detalle (4)
dets = [('Heartbreaker', 'Heartbreaker'), ('El Mago', 'El Mago'), ('FTR Camo', 'FTR Camo')]
for n in range(4):
    if n < 3:
        nm = dets[n][0]
        scs = [poster(nm, 4, title='MIRA EL\nDETALLE', box=BLK, tr0='zoom', move='zin'),
               sc(OFI[nm], 3, tr='zoom', move='zin', cap='Bordado y acabados de cerca'),
               capcut(nm, R.choice(LAND), 3, tr='whip', cap=nm),
               poster(nm, 2, tr='flash', move='zout', cap='Pide la tuya')]
    else:
        scs = [sc(S + 'oficial/ojoazul-lado.jpg', 3, title='MIRA EL\nDETALLE', box=BLK, tr0='zoom'),
               sc(S + 'oficial/ojoazul-34.jpg', 3, tr='zoom', move='zin', cap='Cada ángulo cuenta'),
               sc(S + 'oficial/ojoazul-lado2.jpg', 3, tr='whip', move='left'),
               sc(S + 'paisajes/hats-ojoazul-nubes.jpg', 3, tr='flash', cap='Ojo Azul')]
    add(f'detalle-{n+1}', {'bpm': 132, 'music': 'phonk', 'key': R.choice('EF'), 'scenes': scs},
        f"Mírala de cerca. Pide fotos y video por WhatsApp. {HASH_C}")

# 11) Mayoreo (3)
for n in range(3):
    scs = [sc(F + 'rosa-manos.jpg', 4, title='¿VENDES\nROPA?', box=RED, tr0='zoom'),
           bag_scene(R.choice(names), 2, tr='whip', cap='Surtimos gorras y bolsas'),
           capcut(R.choice(list(CAPS)), None, 2, color=[210, 38, 26], tr='flash', cap='Mayoreo y menudeo'),
           bag_scene(R.choice(names), 2, tr='whip', cap='Envíos a todo México'),
           sc(R.choice(INTROS), 2, tr='zoom', cap='Pide la lista por WhatsApp')]
    add(f'mayoreo-{n+1}', {'bpm': 128, 'music': R.choice(['house', 'phonk']), 'key': 'D', 'scenes': scs},
        f"¿Tienes tienda o vendes en colectivos? Surtimos gorras y bolsas al mayoreo. Pide la lista por WhatsApp. #mayoreo #emprendedores #gorras #bolsas")

# 12) Lo que cabe en mi bolsa (3)
for n in range(3):
    im = R.sample(names, 5); items = ['Laptop', 'Libreta', 'Cosmetiquera', 'Botella de agua', 'Y todavía sobra espacio']
    scs = [bag_scene(im[0], 4, title='LO QUE CABE\nEN MI BOLSA', box=BLK, tr0='flash')]
    capsx = ['Laptop', 'Libreta', 'Cosmetiquera', 'Y todavía sobra espacio']
    for k in range(4): scs.append(bag_scene(im[k + 1], 2 if k < 3 else 4, tr=R.choice(['whip', 'slide', 'zoom']), cap=capsx[k]))
    add(f'cabe-{n+1}', {'bpm': 120, 'music': 'house', 'key': R.choice('AD'), 'pulse': True, 'scenes': scs},
        f"Le cabe todo y sigue viéndose bien. Pregunta por la L. {HASH_B}")

# 13) Nuevo drop / restock (3)
for n in range(3):
    ims = R.sample(INTROS, 3)
    scs = [sc(ims[0], 2, title=['NUEVO\nDROP', 'RESTOCK', 'YA\nLLEGARON'][n], box=RED, tr0='glitch', ty=0.3)]
    for k, c in enumerate(R.sample(list(CAPS), 4)): scs.append(capcut(c, None, 1, color=[14, 13, 12] if k % 2 else [210, 38, 26], tr='flash', fgw=0.9, move='still'))
    scs += [sc(ims[1], 2, tr='glitch'), sc(ims[2], 3, tr='zoom', cap='Piezas contadas. Pide la tuya')]
    add(f'drop-{n+1}', {'bpm': 140, 'music': 'phonk', 'key': 'E', 'scenes': scs},
        f"Llegó mercancía nueva. Piezas contadas, aparta la tuya por WhatsApp. {HASH_C}")

# 14) Regreso a clases (2)
for n in range(2):
    im = R.sample(names, 3)
    scs = [bag_scene(im[0], 4, title='REGRESO A\nCLASES EN ENERO', box=BLK, tr0='zoom', tsize=150),
           bag_scene(im[1], 4, tr='slide', cap='La bolsa que aguanta todo el semestre'),
           bag_scene(im[2], 3, tr='whip', cap='Apártala antes de enero')]
    add(f'clases-{n+1}', {'bpm': 122, 'music': 'house', 'key': 'A', 'scenes': scs},
        f"Prepárate para enero. La bolsa que aguanta todo el semestre. {HASH_B} #regresoaclases")

# 15) Envíos a todo México (1)
scs = [sc(R.choice(INTROS), 3, title='ENVÍOS A\nTODO MÉXICO', box=RED, tr0='zoom'),
       bag_scene('Rojo', 2, tr='whip'), capcut('Ojo Azul', LAND[1], 2, tr='whip'), bag_scene('Verde', 2, tr='whip'),
       capcut('Heartbreaker', LAND[3], 2, tr='whip'), sc(MODELS[0], 3, tr='flash', cap='Pide por WhatsApp y te lo mandamos')]
add('envios-1', {'bpm': 128, 'music': 'house', 'key': 'E', 'scenes': scs}, f"Estés donde estés, te lo mandamos. Pide por WhatsApp. {HASH_B} {HASH_C}")

for v in V.values():
    for x in v['scenes']:
        if len(x.get('cap', '')) > 28: x['beats'] = max(x['beats'], 6)
        elif len(x.get('cap', '')) > 16: x['beats'] = max(x['beats'], 4)
print(len(V))
json.dump(V, open('/home/claude/reels/specs50.json', 'w'), ensure_ascii=False, indent=1)
json.dump(POST, open('/home/claude/reels/posts50.json', 'w'), ensure_ascii=False, indent=1)
