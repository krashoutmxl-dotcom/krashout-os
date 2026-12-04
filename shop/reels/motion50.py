# 50 anuncios estilo motion (chiste -> remate -> producto) para Krashout
import json
C = 'cut2/'
B = {'camel': C + 'bolsa-camel.png', 'chocolate': C + 'bolsa-chocolate.png', 'marino': C + 'bolsa-marino.png', 'negra': C + 'bolsa-negra.png', 'negra-m': C + 'bolsa-negra-mano.png'}
G = {'heartbreaker': C + 'gorra-heartbreaker.png', 'bcross': C + 'gorra-bcross.png', 'ojoazul': C + 'gorra-ojoazul.png', 'borncrazy': C + 'gorra-borncrazy.png',
     'abz': C + 'gorra-abz.png', 'chucky': C + 'gorra-chucky.png', 'blackout': C + 'gorra-blackout.png', 'ftr': C + 'gorra-ftr.png'}
P = {**B, **G}
# (id, hook_lead, hook_big, tag, mid, punch, show_lead, show_mid, products)
# mid = ('chat', header_lead, header_red, [(side, text)]) | ('tags', header_lead, [tags])
S = [
 ('prima', 'Tu prima te pidió prestada la', 'bolsa.', 'en marzo', ('chat', 'Ya es', 'diciembre.', [('me', '¿Y mi bolsa?'), ('her', 'ya casi te la regreso')]), ('Ya no prestes.', 'Ten la', 'tuya.'), 'Elige', 'tu color', ['camel', 'marino']),
 ('mama-otra', 'Tu mamá dice que no necesitas otra', 'bolsa.', 'ya tienes ocho', ('tags', 'Pero ninguna:', ['le cabe la laptop', 'combina con todo', 'pesa casi nada']), ('Esta sí', 'la', 'necesitas.'), 'Elige', 'la tuya', ['negra', 'chocolate']),
 ('novio-navidad', 'Tu novio preguntó qué quieres de', 'Navidad.', 'dijiste: lo que sea', ('chat', 'Y él', 'entendió:', [('her', '¿unos calcetines?'), ('me', 'mejor te mando el link')]), ('Ahórrale', 'la', 'duda.'), 'Mándale', 'esto', ['camel', 'chocolate']),
 ('tres-anos', 'Llevas tres años con la misma', 'bolsa.', 'ya pide auxilio', ('tags', 'Ya tiene:', ['el cierre roto', 'una mancha de café', 'traumas']), ('Date', 'un', 'gusto.'), 'Hay', 'relevo', ['marino', 'negra']),
 ('uni-manos', 'Llegaste a la uni con todo en las', 'manos.', 'otra vez', ('tags', 'Cargando:', ['la laptop', 'tres libretas', 'el cargador', 'la botella']), ('Que lo', 'cargue la', 'bolsa.'), 'La', 'de la uni', ['negra', 'camel']),
 ('suegra', 'Tu suegra te vio con bolsa', 'nueva.', 'y se le antojó', ('chat', 'Y te', 'preguntó:', [('her', '¿dónde la compraste?'), ('me', 'es secreto')]), ('Bueno, ya no es', '', 'secreto.'), 'Pídela', 'aquí', ['chocolate', 'marino']),
 ('no-compro', 'Dijiste: este mes no compro', 'nada.', 'día cuatro', ('chat', 'Día cuatro,', 'a las 2am:', [('me', '¿tienen la camel?'), ('her', 'sí, ¿te la aparto?')]), ('Te', 'entendemos.', 'Pásale.'), 'La', 'camel', ['camel']),
 ('intercambio', 'El intercambio dice:', 'regalo bonito.', 'no calcetines', ('tags', 'Lo que nadie quiere:', ['otra taza', 'una vela', 'calcetines']), ('Llega', 'con', 'esto.'), 'Regalo', 'resuelto', ['marino', 'camel']),
 ('m-o-l', 'La eterna duda:', '¿M o L?', 'cada semana', ('tags', 'La L carga:', ['la laptop', 'la libreta', 'hasta el suéter']), ('La M para diario,', 'la L para', 'todo.'), 'Escoge', 'tu medida', ['negra-m', 'negra']),
 ('de-todo', 'Tu bolsa ya no cierra porque traes', 'de todo.', 'hasta un tupper', ('tags', 'Adentro hay:', ['un tupper', 'tres plumas', 'tickets de 2022']), ('Mereces', 'más', 'espacio.'), 'Más', 'espacio', ['chocolate']),
 ('color-fav', 'Te preguntan cuál es tu', 'color favorito.', 'difícil', ('chat', 'La', 'verdad:', [('her', '¿cuál te gusta más?'), ('me', 'todos')]), ('Entonces', 'llévate', 'dos.'), 'Elige', 'tus colores', ['camel', 'marino']),
 ('vuelo', 'Tu vuelo sale en', 'dos horas.', 'y no has empacado', ('tags', 'La bolsa que:', ['se dobla', 'cabe en la maleta', 'aguanta el viaje']), ('Viaja', 'más', 'ligero.'), 'Para', 'viajar', ['negra', 'chocolate']),
 ('amiga-igual', 'Tu amiga llegó con la bolsa que', 'tú querías.', 'en tu color', ('chat', 'Le', 'preguntaste:', [('me', '¿dónde la compraste?'), ('her', 'en Krashout')]), ('No te quedes', 'sin la', 'tuya.'), 'Aparta', 'la tuya', ['marino', 'camel']),
 ('lunes', 'Lunes, ocho de la mañana, y tu bolsa', 'no combina.', 'con nada', ('tags', 'Esta combina con:', ['la oficina', 'la uni', 'el domingo']), ('Una', 'para', 'todo.'), 'Combina', 'con todo', ['negra-m', 'camel']),
 ('hermana', 'Tu hermana te volvió a agarrar la', 'bolsa.', 'otra vez', ('chat', 'Y cuando', 'preguntas:', [('me', '¿y mi bolsa?'), ('her', '¿cuál bolsa?')]), ('Mejor', 'compra', 'dos.'), 'Una para', 'cada quien', ['chocolate', 'negra']),
 ('aniversario', 'Cumplen un año y él no sabe qué', 'regalarte.', 'tranquila', ('chat', 'Tú le', 'ayudas:', [('her', '¿qué quieres?'), ('me', 'ya te mandé el link')]), ('Pásale', 'este', 'video.'), 'Este', 'es el link', ['camel', 'marino']),
 ('ultima', 'Dijiste que la negra era', 'la última.', 'mentira', ('tags', 'Ahora quieres:', ['la camel', 'la marino', 'la chocolate']), ('Mejor', 'colecciónalas', 'todas.'), 'Toda la', 'colección', ['camel', 'marino', 'chocolate']),
 ('mama-nada', 'Diciembre y tu mamá dice que no quiere', 'nada.', 'sí quiere', ('chat', 'La', 'plática:', [('her', 'no me compres nada'), ('me', 'ya te la compré')]), ('Mamá siempre', 'quiere', 'algo.'), 'Para', 'mamá', ['negra-m', 'chocolate']),
 ('gym-cena', 'La bolsa que va del gym a la', 'cena.', 'sin cambiarla', ('tags', 'Le cabe:', ['los tenis', 'el termo', 'las llaves']), ('Una bolsa', 'para todo el', 'día.'), 'Todo', 'el día', ['negra']),
 ('outfit', 'Subiste tu outfit y la bolsa se', 'robó todo.', 'como debe ser', ('chat', 'Los', 'comentarios:', [('her', '¿y esa bolsa?'), ('me', 'nueva')]), ('Que', 'hablen de', 'ti.'), 'Se roba', 'las fotos', ['marino', 'camel']),
 ('suelto', 'Cartera, llaves y cel, todo', 'suelto.', 'en el carro', ('tags', 'Por fin juntos:', ['la cartera', 'las llaves', 'el cel']), ('Todo en', 'su', 'lugar.'), 'Orden', 'con estilo', ['chocolate', 'negra-m']),
 ('mayoreo-b', '¿Vendes en colectivos y te falta', 'producto?', 'te surtimos', ('tags', 'Tenemos:', ['mayoreo', 'menudeo', 'envíos']), ('Surte', 'tu', 'tienda.'), 'Pide', 'la lista', ['camel', 'marino', 'negra']),
 ('llaves', 'Saliste con prisa y olvidaste', 'las llaves.', 'otra vez', ('tags', 'Con esta bolsa:', ['todo tiene lugar', 'nada se pierde']), ('Cero', '', 'prisas.'), 'Todo', 'a la mano', ['negra']),
 ('21-dias', 'Faltan veinte días para Navidad y llevas', 'cero regalos.', 'sin pánico', ('chat', 'Tú', 'preguntas:', [('me', '¿llega antes de Navidad?'), ('her', 'sí, pide hoy')]), ('Pídelo', 'con', 'tiempo.'), 'Regalos', 'listos', ['camel', 'chocolate']),
 ('jubilada', 'Tu bolsa vieja después de', 'cinco años.', 'jubilada', ('tags', 'Ya merece:', ['descanso', 'reemplazo', 'respeto']), ('Dale', 'el', 'relevo.'), 'La', 'nueva', ['marino']),
 # gorras
 ('compa-media', 'Tu compa dijo que nomás se la', 'medía.', 'ajá', ('tags', 'Se la midió en:', ['la boda', 'el bautizo', 'la posada']), ('Que cada quien', 'traiga la', 'suya.'), 'Hay para', 'todos', ['ojoazul', 'ftr', 'heartbreaker']),
 ('papa-sol', 'Tu papá dice que las gorras son para el', 'sol.', 'no, señor', ('tags', 'También son para:', ['la fiesta', 'el antro', 'la foto']), ('Es', 'puro', 'estilo.'), 'Escoge', 'la tuya', ['ojoazul', 'ftr']),
 ('carne-asada', 'Llegaste a la carne asada con la gorra', 'nueva.', 'y todos voltearon', ('chat', 'Tu compa', 'preguntó:', [('her', '¿dónde la compraste?'), ('me', 'en Krashout')]), ('Que todos', 'te', 'pregunten.'), 'Las', 'más pedidas', ['heartbreaker', 'chucky']),
 ('prepa', 'Tu compa trae la misma gorra desde', 'la prepa.', 'ya es hora', ('tags', 'Esa gorra ya vio:', ['tres novias', 'dos trabajos', 'una boda']), ('Regálale', '', 'otra.'), 'Para', 'tu compa', ['bcross', 'abz']),
 ('morra', 'Tu morra dice que te ves mejor con', 'gorra.', 'es en serio', ('chat', 'Y te', 'dijo:', [('her', 'ponte la negra'), ('me', '¿cuál de todas?')]), ('Ten', 'más', 'opciones.'), 'Todas', 'negras', ['blackout', 'chucky']),
 ('corte', 'Te cortaron el pelo y quedó', 'mal.', 'pasa', ('tags', 'Solución:', ['una gorra', 'dos gorras', 'tres gorras']), ('Problema', '', 'resuelto.'), 'Tapa', 'el corte', ['ojoazul', 'borncrazy']),
 ('cuantas', 'Te preguntan cuántas gorras', 'tienes.', 'no las suficientes', ('chat', 'En tu', 'casa:', [('her', '¿otra gorra?'), ('me', 'esta es diferente')]), ('Siempre', 'hay', 'espacio.'), 'La', 'siguiente', ['abz', 'ftr', 'bcross']),
 ('faltaba', 'El outfit estaba bien, pero le faltaba', 'algo.', 'la gorra', ('tags', 'Combina con:', ['hoodie', 'playera blanca', 'todo negro']), ('Completa', 'el', 'fit.'), 'Toda', 'negra', ['blackout']),
 ('sobrino', 'Tu sobrino pidió de Navidad una', 'gorra.', 'y no cualquiera', ('chat', 'Te', 'aclaró:', [('her', 'la de los cuernitos'), ('me', '¿la Chucky?')]), ('Tío', '', 'favorito.'), 'La', 'Chucky', ['chucky']),
 ('concierto', 'Fuiste al concierto con la', 'Born Crazy.', 'foto obligada', ('tags', 'Te pidieron:', ['una foto', 'el link', 'que la prestes']), ('No la', '', 'prestes.'), 'Pide', 'la tuya', ['borncrazy', 'heartbreaker']),
 ('lunes-chamba', 'Lunes en la chamba y', 'cero ganas.', 'se nota', ('tags', 'Una gorra tapa:', ['las ojeras', 'el pelo', 'el lunes']), ('Tú', 'tranquilo,', 'jefe.'), 'Para', 'el lunes', ['blackout', 'bcross']),
 ('viernes', 'Tu jefe dijo: viernes', 'casual.', 'lo tomaste en serio', ('tags', 'El look:', ['gorra', 'tenis', 'actitud']), ('Viernes', 'de', 'gorra.'), 'Para', 'el viernes', ['ftr', 'ojoazul']),
 ('camo', 'Tu compa dice que el camo ya', 'pasó.', 'mentira', ('tags', 'Camo con:', ['negro', 'blanco', 'mezclilla']), ('El camo', 'nunca se', 'va.'), 'Puro', 'camo', ['ftr', 'bcross']),
 ('ojo-azul', 'Hay gorras que ves y ya, y luego está la', 'Ojo Azul.', 'brilla', ('tags', 'Trae:', ['cristales', 'bordado 3D', 'visera azul']), ('Mírala', 'de', 'cerca.'), 'La', 'Ojo Azul', ['ojoazul']),
 ('abz', 'No es una gorra, es una', 'firma.', 'AB', ('tags', 'Bordado en:', ['el frente', 'los costados', 'la visera']), ('Detalle', 'en', 'todo.'), 'La', 'AB', ['abz']),
 ('primo', 'Tu primo te dijo: préstamela', 'nomás hoy.', 'hace un mes', ('chat', 'Y cuando', 'preguntas:', [('me', '¿y mi gorra?'), ('her', '¿cuál gorra?')]), ('Nunca prestes', 'la', 'gorra.'), 'Mejor', 'regálale una', ['heartbreaker']),
 ('locion', 'Regalo para él que no sea', 'loción.', 'otra vez no', ('tags', 'Él quiere:', ['una gorra', 'pero chida', 'que nadie tenga']), ('Regálale', '', 'estilo.'), 'Para', 'él', ['chucky', 'ojoazul']),
 ('troca', 'La gorra que combina con tu', 'troca.', 'negro con negro', ('tags', 'Toda negra:', ['cruces', 'gamuza', 'cero brillo']), ('Puro', '', 'negro.'), 'La', 'Blackout', ['blackout']),
 ('flames', 'Llamas, corazones y', 'actitud.', 'Born Crazy', ('tags', 'Para:', ['el antro', 'la carne asada', 'el concierto']), ('Nacido', 'para', 'destacar.'), 'La', 'Born Crazy', ['borncrazy']),
 ('posada', 'Te dijeron que no llevaras gorra a la', 'posada.', 'no escuchaste', ('tags', 'Escoge:', ['roja', 'negra', 'camo']), ('Posada', 'con', 'estilo.'), 'Escoge', 'la tuya', ['borncrazy', 'blackout', 'ftr']),
 ('mayoreo-g', '¿Tienes tienda y buscas', 'gorras?', 'mayoreo', ('tags', 'Te surtimos:', ['Barbas', '31 Hats', 'Báez']), ('Surte', 'tu', 'tienda.'), 'Pide', 'la lista', ['bcross', 'ftr', 'abz']),
 ('ex', 'Tu ex vio tu foto con gorra', 'nueva.', 'y le dio like', ('chat', 'Te', 'escribió:', [('her', 'te ves bien'), ('me', 'lo sé')]), ('Que se', 'arrepienta', 'solito.'), 'Las de', 'la foto', ['heartbreaker', 'chucky']),
 ('esa-gorra', 'Siempre te preguntan:', '¿y esa gorra?', 'otra vez', ('chat', 'Y tú', 'contestas:', [('her', '¿dónde la compraste?'), ('me', 'pídela por WhatsApp')]), ('La pregunta', 'de', 'siempre.'), 'Las que', 'preguntan', ['ojoazul', 'abz']),
 ('bcross', 'Camo, cruz y', 'brillo.', 'B Cross', ('tags', 'Trae:', ['cristales', 'camo', 'logo 3D']), ('Se nota', 'desde', 'lejos.'), 'La', 'B Cross', ['bcross']),
 ('envios', 'Estés donde estés,', 'te llega.', 'a todo México', ('tags', 'Pide:', ['gorras', 'bolsas', 'mayoreo']), ('Pide por', '', 'WhatsApp.'), 'Gorras y', 'bolsas', ['camel', 'ojoazul', 'heartbreaker']),
]
assert len(S) == 50, len(S)
HB = '#longchamp #lepliage #bolsas #regalos #outfit #fyp'
HC = '#gorras #barbashats #31hats #baez #streetwear #fyp'
def lay(n):
    return {1: [(540, 900, 720, 0)], 2: [(300, 820, 470, -6), (790, 860, 470, 6)], 3: [(290, 700, 440, -6), (790, 720, 440, 6), (540, 1110, 470, 0)]}[n]
V = {}; POST = {}
for i, (sid, hl, hb, tag, mid, pun, sl, sm, prods) in enumerate(S):
    is_bag = prods[0] in B
    hero = P[prods[0]]
    s1 = {'bg': 'cream', 'vo': f'{hl} {hb} {tag.capitalize()}.', 'els': [
        ['text', [[hl, 'lead'], [hb, 'big']], {'y': 300}],
        ['sprite', hero, {'t': 0.9, 'y': 1260, 'w': 700 if is_bag else 760}],
        ['tag', tag, {'t': 1.9, 'x': 740, 'y': 860 if len(hb) < 12 else 960, 'rot': -6}]]}
    if mid[0] == 'chat':
        _, a, b_, msgs = mid
        s2 = {'bg': 'cream', 'vo': f'{a} {b_} ' + ' '.join(m[1].capitalize() + ('' if m[1].endswith('?') else '.') for m in msgs), 'els': [
            ['text', [[a, 'lead'], [b_, 'red']], {'y': 260}],
            ['chat', [[m[0], m[1], 0.9 + j * 1.4] for j, m in enumerate(msgs)], {'y': 720}],
            ['sprite', hero, {'t': 0.3, 'y': 1360, 'w': 440, 'rot': 6}]]}
    else:
        _, a, tags = mid
        els = [['text', [[a, 'lead']], {'y': 260}]]
        for j, tg in enumerate(tags):
            els.append(['tag', tg, {'t': 0.7 + j * 0.75, 'x': [330, 700, 400, 690][j % 4], 'y': 520 + j * 190, 'rot': [-6, 5, -4, 6][j % 4],
                                    'bg': [[210, 38, 26], [20, 18, 16]][j % 2]}])
        els.append(['sprite', hero, {'t': 0.2, 'y': 1380, 'w': 440, 'rot': 7}])
        s2 = {'bg': 'cream', 'vo': f'{a} ' + ', '.join(tags) + '.', 'els': els}
    pl = [[pun[0], 'wlead']] + ([[pun[1], 'white']] if pun[1] else []) + [[pun[2], 'ink' if i % 2 == 0 else 'hl']]
    s3 = {'bg': 'red' if i % 2 == 0 else 'ink', 'd': 2.0, 'vo': ' '.join(x for x in pun if x), 'els': [['text', pl, {'y': 600}]]}
    els = [['text', [[sl, 'lead'], [sm, 'mid']], {'y': 200, 'align': 'center'}]]
    for j, (x, y, w, r) in enumerate(lay(len(prods))):
        els.append(['sprite', P[prods[j]], {'t': 0.15 + j * 0.2, 'x': x, 'y': y, 'w': w, 'rot': r}])
    els.append(['button', 'Pedir por WhatsApp', {'t': 1.2, 'y': 1530, 'click': 2.6}])
    s4 = {'bg': 'cream', 'vo': f'{sl} {sm}. ' + ('Pídela' if True else '') + ' por WhatsApp.', 'els': els}
    name = f'm{i+1:02d}-{sid}'
    V[name] = {'music': 'house' if is_bag else 'phonk', 'bpm': 118 if is_bag else 128, 'key': 'DGAE'[i % 4], 'scenes': [s1, s2, s3, s4]}
    POST[name] = f"{hl} {hb} {' '.join(x for x in pun if x)} Pide por WhatsApp, envíos a todo México. {HB if is_bag else HC}"
json.dump(V, open('/home/claude/reels/motion50.json', 'w'), ensure_ascii=False, indent=1)
json.dump(POST, open('/home/claude/reels/motion50_posts.json', 'w'), ensure_ascii=False, indent=1)
print(len(V))
