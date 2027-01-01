"""Generate the Medicinas Ancestrales pages for the Conscientia site.
Run from the repository root: python3 genmed.py
Header, footer, icons and favicons are copied from index.html so every page matches."""
import re, random, html, json, os

src = open('index.html', encoding='utf-8').read()
FAV = '\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', src))
BODY_TOP = src[src.index('<body>') + len('<body>'):src.index('<header class="fhero"')]
CSS_HREF = re.search(r'href="(assets/site\.css[^"]*)"', src).group(1)  # same cache-busting version as the home page
FOOT = src[src.index('<footer class="band">'):src.index('</footer>') + len('</footer>')]
# links in the shared header/footer point back to the home page
def homeify(block):
    block = re.sub(r'href="#(about|meaning|library|circles|ethics|share|join)"', r'href="index.html#\1"', block)
    return block.replace('href="#top"', 'href="index.html"')
BODY_TOP = homeify(BODY_TOP)
FOOT = homeify(FOOT)

E = html.escape

# ---------- illustrations (logo palette: midnight, platinum blue) ----------
def sky(seed, subject, vb="0 0 1200 520"):
    par = "xMidYMax slice" if vb == "0 0 1200 520" else "xMidYMid slice"
    rnd = random.Random(seed)
    stars = ''.join(f'<circle cx="{rnd.random()*1200:.0f}" cy="{rnd.random()*300:.0f}" r="{0.5+rnd.random()*1.2:.1f}" fill="{"#D9D5CB" if rnd.random()<.4 else "#FAF8F3"}" opacity="{.35+rnd.random()*.6:.2f}"/>' for _ in range(170))
    return (f'<svg viewBox="{vb}" preserveAspectRatio="{par}" aria-hidden="true">'
            '<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#393D35"/><stop offset=".65" stop-color="#555948"/><stop offset="1" stop-color="#AAA99A"/></linearGradient>'
            '<radialGradient id="gl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#D9D5CB" stop-opacity=".55"/><stop offset="1" stop-color="#D9D5CB" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="1200" height="520" fill="url(#sk)"/>{stars}'
            '<path d="M0 300C200 262 400 312 600 292S960 270 1200 296V520H0Z" fill="#62665A"/>'
            '<path d="M0 360C260 344 480 374 760 360S1100 346 1200 360V520H0Z" fill="#43473D"/>'
            '<path d="M0 420C300 408 600 432 900 418S1150 412 1200 420V520H0Z" fill="#393D35"/>'
            f'{subject}</svg>')

def mushrooms():
    out = '<ellipse cx="640" cy="330" rx="240" ry="150" fill="url(#gl)"/>'
    for x, h, w, tilt in [(560, 150, 70, -8), (650, 210, 92, 4), (742, 130, 62, 10)]:
        base = 372
        top = base - h
        out += (f'<g transform="rotate({tilt} {x} {base})">'
                f'<path d="M{x-9} {base}C{x-12} {base-h*.5} {x-5} {top+30} {x-4} {top+14}L{x+4} {top+14}C{x+5} {top+30} {x+12} {base-h*.5} {x+9} {base}Z" fill="#EDEAE2"/>'
                f'<path d="M{x+1} {base}C{x+4} {base-h*.5} {x+5} {top+30} {x+4} {top+14}L{x+4} {top+14}C{x+5} {top+30} {x+12} {base-h*.5} {x+9} {base}Z" fill="#C4C1B5"/>'
                f'<path d="M{x-w/2} {top+22}C{x-w/2+4} {top-14} {x-10} {top-36} {x} {top-40}C{x+10} {top-36} {x+w/2-4} {top-14} {x+w/2} {top+22}C{x+w/4} {top+30} {x-w/4} {top+30} {x-w/2} {top+22}Z" fill="#D9D5CB"/>'
                f'<path d="M{x+4} {top-38}C{x+16} {top-30} {x+w/2-4} {top-12} {x+w/2} {top+22}C{x+w/4} {top+28} {x+10} {top+28} {x+6} {top+27}C{x+12} {top+6} {x+10} {top-20} {x+4} {top-38}Z" fill="#AAA99A"/>'
                f'<circle cx="{x-w/6}" cy="{top-8}" r="3" fill="#FAF8F3" opacity=".8"/></g>')
    blades = ''.join(f'<path d="M{x} 380q{(-1)**i*6} -18 {(-1)**i*3} -34" stroke="#777B68" stroke-width="3" fill="none" stroke-linecap="round"/>' for i, x in enumerate(range(500, 820, 22)))
    return out + blades

def vine():
    out = '<ellipse cx="640" cy="260" rx="260" ry="200" fill="url(#gl)"/>'
    a = 'M640 400C560 340 720 300 640 240S560 140 640 80S720 0 660 -20'
    b = 'M640 400C720 340 560 300 640 240S720 140 640 80S560 0 620 -20'
    out += f'<path d="{a}" stroke="#777B68" stroke-width="22" fill="none" stroke-linecap="round"/><path d="{b}" stroke="#AAA99A" stroke-width="18" fill="none" stroke-linecap="round"/>'
    out += f'<path d="{a}" stroke="#D9D5CB" stroke-width="3" fill="none" opacity=".5"/>'
    leaves = [(600, 330, -40), (690, 300, 35), (595, 210, -30), (690, 180, 40), (600, 110, -35), (685, 60, 30), (560, 270, -60), (720, 250, 55)]
    for x, y, r in leaves:
        out += (f'<g transform="rotate({r} {x} {y})"><ellipse cx="{x}" cy="{y}" rx="16" ry="38" fill="#D9D5CB" opacity=".9"/>'
                f'<path d="M{x} {y-34}V{y+34}" stroke="#777B68" stroke-width="2"/></g>')
    return out

def kuripe():
    out = '<ellipse cx="640" cy="300" rx="260" ry="170" fill="url(#gl)"/>'
    for x, y, r, s in [(520, 250, -25, 1.0), (760, 240, 28, 1.1), (640, 200, 0, 1.25)]:
        out += (f'<g transform="rotate({r} {x} {y}) scale({s})" transform-origin="{x} {y}"><path d="M{x} {y-110}C{x+60} {y-60} {x+60} {y+60} {x} {y+110}C{x-60} {y+60} {x-60} {y-60} {x} {y-110}Z" fill="#474B41"/>'
                f'<path d="M{x} {y-104}V{y+104}M{x} {y-50}l30 -26M{x} {y}l34 -24M{x} {y+50}l30 -22M{x} {y-50}l-30 -26M{x} {y}l-34 -24M{x} {y+50}l-30 -22" stroke="#62665A" stroke-width="3" fill="none"/></g>')
    # kuripe: V-shaped pipe
    out += ('<path d="M560 330L640 380L740 300" stroke="#D9D5CB" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M560 330L640 380L740 300" stroke="#FAF8F3" stroke-width="3" fill="none" opacity=".5" stroke-linecap="round" stroke-linejoin="round"/>')
    # small bowl with fine powder
    out += '<path d="M470 392C470 420 560 420 560 392Z" fill="#AAA99A"/><ellipse cx="515" cy="392" rx="45" ry="9" fill="#D9D5CB"/>'
    rnd = random.Random(7)
    out += ''.join(f'<circle cx="{490+rnd.random()*50:.1f}" cy="{388+rnd.random()*6:.1f}" r="1.6" fill="#777B68"/>' for _ in range(26))
    return out

def frog():
    out = '<ellipse cx="640" cy="300" rx="270" ry="170" fill="url(#gl)"/>'
    out += '<path d="M380 360C520 330 760 340 920 300" stroke="#43473D" stroke-width="24" fill="none" stroke-linecap="round"/>'
    out += '<g transform="rotate(-18 900 300)"><ellipse cx="920" cy="270" rx="22" ry="54" fill="#62665A"/></g><g transform="rotate(25 420 350)"><ellipse cx="410" cy="320" rx="20" ry="50" fill="#62665A"/></g>'
    # frog body (side view, sitting on the branch)
    out += ('<path d="M560 330C548 280 590 238 650 236C700 234 740 262 752 300C760 326 742 344 712 346L600 348C578 348 564 342 560 330Z" fill="#AAA99A"/>'
            '<path d="M600 300C630 318 690 322 744 306C750 326 736 342 712 346L600 348C580 348 566 340 562 328C574 314 586 306 600 300Z" fill="#D9D5CB"/>'
            '<path d="M690 330C716 312 752 316 760 340C744 350 718 350 690 346Z" fill="#777B68"/>'
            '<path d="M604 344C590 360 574 364 560 362" stroke="#777B68" stroke-width="9" fill="none" stroke-linecap="round"/>'
            '<path d="M736 344C752 358 770 360 786 356" stroke="#777B68" stroke-width="9" fill="none" stroke-linecap="round"/>'
            '<circle cx="556" cy="362" r="7" fill="#D9D5CB"/><circle cx="790" cy="355" r="7" fill="#D9D5CB"/>'
            '<circle cx="600" cy="262" r="20" fill="#AAA99A"/><circle cx="600" cy="262" r="14" fill="#FAF8F3"/><ellipse cx="602" cy="263" rx="5" ry="9" fill="#393D35"/>'
            '<path d="M566 296C580 304 596 304 610 298" stroke="#777B68" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    return out

ART = {'ninos-santos': mushrooms, 'ayahuasca': vine, 'rape': kuripe, 'kambo': frog}

# ---------- content ----------
COMMON_EN = dict(
    home='Home', med='Ancestral medicines',
    hOrigins='Where it comes from', hHonour='How it is honoured', hMeaning='What it means',
    hCare='Care and safety', hRespect='Respect for its peoples', hOthers='Other ancestral medicines',
    careIntro='Always talk to a doctor first, and take part only with experienced traditional guides from the lineage. This page does not explain how to prepare or dose it.',
    ctaShare='Share a teaching', ctaAll='See all ancestral medicines', readMore='Read more',
    sample='This page is an introduction written as an example. Before it is published, it should be reviewed with keepers of the tradition.')
COMMON_ES = dict(
    home='Inicio', med='Medicinas Ancestrales',
    hOrigins='De dónde viene', hHonour='Cómo se honra', hMeaning='Qué significa',
    hCare='Cuidado y seguridad', hRespect='Respeto a sus pueblos', hOthers='Otras medicinas ancestrales',
    careIntro='Consulta siempre primero a un médico y participa solo con guías tradicionales experimentados del linaje. Esta página no explica cómo prepararla ni dosificarla.',
    ctaShare='Comparte una enseñanza', ctaAll='Ver todas las medicinas ancestrales', readMore='Leer más',
    sample='Esta página es una introducción escrita como ejemplo. Antes de publicarla, debe revisarse con guardianes de la tradición.')

MEDS = [
 dict(slug='ninos-santos', name=('Niños Santos', 'Niños Santos'),
  sub=('The sacred mushrooms of the Mazatec people · Sierra Mazateca, Oaxaca, Mexico', 'Los hongos sagrados del pueblo mazateco · Sierra Mazateca, Oaxaca, México'),
  short=('Sacred mushrooms honoured in night ceremonies by Mazatec healers.', 'Hongos sagrados honrados en ceremonias nocturnas por sabias y sabios mazatecos.'),
  people=('Mazatec people · Oaxaca, Mexico', 'Pueblo mazateco · Oaxaca, México'),
  intro=('In the mountains of Oaxaca, the Mazatec people call the sacred mushrooms Niños Santos, the holy children. For generations, wise women and men have sat with them through the night to heal, to listen and to find the causes of illness.',
         'En las montañas de Oaxaca, el pueblo mazateco llama a los hongos sagrados Niños Santos. Por generaciones, mujeres y hombres sabios se han sentado con ellos durante la noche para sanar, escuchar y encontrar el origen de la enfermedad.'),
  origins=('The mushrooms grow in the rainy season in the Sierra Mazateca. Mazatec healers, known as the wise ones, inherited their use from their elders, together with the songs, prayers and language that go with them. Other peoples of Mexico also keep mushroom traditions of their own.',
           'Los hongos crecen en temporada de lluvias en la Sierra Mazateca. Las sabias y los sabios mazatecos heredaron su uso de sus mayores, junto con los cantos, los rezos y la lengua que los acompañan. Otros pueblos de México también guardan sus propias tradiciones con hongos.'),
  honour=('The ceremony, called velada, takes place at night, in darkness and silence, inside the home. The healer leads with chants in the Mazatec language and prayers that weave together Indigenous and Catholic devotion, with candles, copal and flowers. Those who take part come with a clear question or a need for healing.',
          'La ceremonia, llamada velada, se realiza de noche, en oscuridad y silencio, dentro de la casa. Quien guía canta en lengua mazateca y reza oraciones que unen la devoción indígena y la católica, con velas, copal y flores. Quienes participan llegan con una pregunta clara o una necesidad de sanación.'),
  meaning=('The Niños Santos are understood as beings who speak, not as a substance. They are asked to show what is hidden: the cause of an illness, the way through a difficulty, the state of the family and the community.',
           'Los Niños Santos se viven como seres que hablan, no como una sustancia. Se les pide que muestren lo oculto: la causa de una enfermedad, el camino ante una dificultad, el estado de la familia y de la comunidad.'),
  care=(['The experience can be very intense, emotionally and mentally.',
         'It is not suitable for people with a personal or family history of psychosis, schizophrenia or bipolar disorder.',
         'It can interact with psychiatric medicines; combined with lithium it has been linked to seizures.',
         'Psilocybin, its active compound, is illegal in many countries.'],
        ['La experiencia puede ser muy intensa a nivel emocional y mental.',
         'No es adecuada para personas con antecedentes personales o familiares de psicosis, esquizofrenia o trastorno bipolar.',
         'Puede interactuar con medicamentos psiquiátricos; combinada con litio se ha asociado a convulsiones.',
         'La psilocibina, su compuesto activo, es ilegal en muchos países.']),
  respect=('Since the 1960s, visitors from around the world have come to Huautla de Jiménez in search of the mushrooms, often with little respect for the community. Honour the tradition by learning from Mazatec voices, supporting the community and never treating the ceremony as tourism.',
           'Desde los años sesenta, visitantes de todo el mundo han llegado a Huautla de Jiménez buscando los hongos, muchas veces con poco respeto por la comunidad. Honra la tradición aprendiendo de voces mazatecas, apoyando a la comunidad y sin tratar nunca la ceremonia como turismo.')),
 dict(slug='ayahuasca', name=('Ayahuasca', 'Ayahuasca'),
  sub=('The vine of the soul · Amazon rainforest: Peru, Brazil, Colombia and Ecuador', 'La liana del alma · Selva amazónica: Perú, Brasil, Colombia y Ecuador'),
  short=('A sacred brew of the Amazon, shared in night ceremonies with healing songs.', 'Una bebida sagrada de la Amazonía, compartida en ceremonias nocturnas con cantos de sanación.'),
  people=('Shipibo-Konibo, Asháninka, Huni Kuin and other Amazonian peoples', 'Shipibo-konibo, asháninka, huni kuin y otros pueblos amazónicos'),
  intro=('Ayahuasca, a Quechua word often translated as vine of the soul, is a sacred brew of the Amazon. Many peoples of the rainforest drink it in ceremony to heal, to see and to keep their relationship with the forest and its spirits.',
         'Ayahuasca, palabra quechua que suele traducirse como liana del alma, es una bebida sagrada de la Amazonía. Muchos pueblos de la selva la beben en ceremonia para sanar, para ver y para cuidar su relación con el bosque y sus espíritus.'),
  origins=('It is made from the ayahuasca vine together with the leaves of other plants, most often chacruna. Peoples such as the Shipibo-Konibo, Asháninka, Huni Kuin, Secoya and Cofán each hold their own ways and names for it. In Brazil, churches such as Santo Daime and the União do Vegetal also use it as a sacrament.',
           'Se elabora con la liana de ayahuasca junto con hojas de otras plantas, casi siempre chacruna. Pueblos como los shipibo-konibo, asháninka, huni kuin, secoya y cofán tienen cada uno sus propias formas y nombres para ella. En Brasil, iglesias como el Santo Daime y la União do Vegetal también la usan como sacramento.'),
  honour=('Ceremonies are held at night and guided by an experienced healer, who sings icaros, healing songs learned from the plants. Participants usually follow a dieta before and after: a time of simple food, rest and quiet that prepares body and mind.',
          'Las ceremonias se hacen de noche y las guía un sanador o una sanadora con experiencia, que canta ícaros, cantos de sanación aprendidos de las plantas. Quienes participan suelen seguir una dieta antes y después: un tiempo de comida sencilla, descanso y silencio que prepara el cuerpo y la mente.'),
  meaning=('Ayahuasca is known as a teacher plant and as la purga, the purge, because cleansing body and emotions is part of the work. For the Shipibo-Konibo, the songs carry kené, the sacred designs that bring harmony back to the person.',
           'La ayahuasca se conoce como planta maestra y como la purga, porque limpiar el cuerpo y las emociones es parte del trabajo. Para los shipibo-konibo, los cantos llevan el kené, los diseños sagrados que devuelven la armonía a la persona.'),
  care=(['It can interact dangerously with antidepressants and some other medicines, stimulants and foods; serotonin syndrome can be life-threatening.',
         'It raises heart rate and blood pressure, so it is not suitable for people with heart conditions or high blood pressure.',
         'It is not suitable for people with a history of psychosis or bipolar disorder.',
         'Vomiting and strong emotions are common.',
         'There have been abuses and accidents in unregulated retreats: go only with guides trusted by their own community.'],
        ['Puede interactuar de forma peligrosa con antidepresivos y con algunos otros medicamentos, estimulantes y alimentos; el síndrome serotoninérgico puede poner en riesgo la vida.',
         'Eleva el ritmo cardíaco y la presión arterial, por lo que no es adecuada para personas con problemas cardíacos o hipertensión.',
         'No es adecuada para personas con antecedentes de psicosis o trastorno bipolar.',
         'Es habitual vomitar y sentir emociones fuertes.',
         'Ha habido abusos y accidentes en retiros sin regulación: acude solo con guías en quienes confíe su propia comunidad.']),
  respect=('In 2008 Peru declared the traditional knowledge and use of ayahuasca by native Amazonian communities part of its national cultural heritage. Its legal status differs by country. Growing demand puts pressure on the vine and on communities: support Indigenous-led projects and ask how your participation gives back.',
           'En 2008, Perú declaró patrimonio cultural de la nación los conocimientos y usos tradicionales de la ayahuasca de las comunidades nativas amazónicas. Su situación legal cambia según el país. La demanda creciente presiona a la liana y a las comunidades: apoya proyectos liderados por pueblos indígenas y pregunta cómo tu participación devuelve algo.')),
 dict(slug='rape', name=('Rapé', 'Rapé'),
  sub=('Sacred tobacco snuff · Acre, Brazil, and the western Amazon', 'Tabaco sagrado en polvo · Acre, Brasil, y la Amazonía occidental'),
  short=('A sacred tobacco snuff, received with the breath for prayer and focus.', 'Un tabaco sagrado en polvo, recibido con el soplo para rezar y centrarse.'),
  people=('Huni Kuin, Yawanawá and Noke Koî peoples · Acre, Brazil', 'Pueblos huni kuin, yawanawá y noke koî · Acre, Brasil'),
  intro=('Rapé is a sacred snuff made from tobacco and the ashes of medicinal trees. For peoples of the western Amazon it is a prayer carried by the breath: it clears the mind, grounds the body and opens the moment for ceremony, work or the hunt.',
         'El rapé es un polvo sagrado hecho de tabaco y de cenizas de árboles medicinales. Para los pueblos de la Amazonía occidental es un rezo que viaja con el soplo: aclara la mente, asienta el cuerpo y abre el momento para la ceremonia, el trabajo o la caza.'),
  origins=('Peoples such as the Huni Kuin, Yawanawá and Noke Koî make their own rapé, each with its tobacco, its sacred ashes and its recipes. These are passed down within families and remain theirs.',
           'Pueblos como los huni kuin, yawanawá y noke koî elaboran su propio rapé, cada uno con su tabaco, sus cenizas sagradas y sus recetas. Se transmiten dentro de las familias y siguen siendo suyas.'),
  honour=('Rapé is shared in pairs with a tepi, a long pipe through which one person blows it gently into the other’s nose, or taken alone with a kuripe, a small V-shaped pipe. It is received with intention and in silence, often before ceremonies or important tasks.',
          'El rapé se comparte en pareja con un tepi, una pipa larga con la que una persona lo sopla suavemente en la nariz de la otra, o se toma a solas con un kuripe, una pequeña pipa en forma de V. Se recibe con intención y en silencio, muchas veces antes de ceremonias o tareas importantes.'),
  meaning=('Tobacco is a sacred plant across the Americas, a messenger between people and the spirit world. Sharing rapé is an act of trust and care between the one who blows and the one who receives.',
           'El tabaco es una planta sagrada en toda América, mensajera entre las personas y el mundo espiritual. Compartir rapé es un acto de confianza y cuidado entre quien sopla y quien recibe.'),
  care=(['Rapé contains a strong dose of nicotine: dizziness, nausea, vomiting and a racing heart are common.',
         'Nicotine is addictive, and regular use can create dependence.',
         'It is not suitable during pregnancy or for people with heart conditions or high blood pressure.',
         'Products sold online vary widely and may be adulterated.'],
        ['El rapé contiene una dosis fuerte de nicotina: es habitual sentir mareo, náuseas, vómito y el corazón acelerado.',
         'La nicotina es adictiva y el uso frecuente puede crear dependencia.',
         'No es adecuado durante el embarazo ni para personas con problemas cardíacos o hipertensión.',
         'Los productos que se venden por internet varían mucho y pueden estar adulterados.']),
  respect=('Rapé has become a product sold around the world, often without the consent of the peoples who make it. Learn from Indigenous makers and buy directly from them when they choose to share it. Tobacco and snuff are regulated differently in each country.',
           'El rapé se ha convertido en un producto que se vende en todo el mundo, muchas veces sin el consentimiento de los pueblos que lo elaboran. Aprende de quienes lo hacen y compra directamente a ellos cuando decidan compartirlo. El tabaco y el rapé se regulan de forma distinta en cada país.')),
 dict(slug='kambo', name=('Kambo', 'Kambo'),
  sub=('The medicine of the giant leaf frog · Western Amazon, Peru and Brazil', 'La medicina de la rana mono gigante · Amazonía occidental, Perú y Brasil'),
  short=('A strong purge from the giant leaf frog, kept by hunting peoples of the Amazon.', 'Una purga fuerte de la rana mono gigante, guardada por pueblos cazadores de la Amazonía.'),
  people=('Matsés, Noke Koî, Yawanawá and Huni Kuin peoples', 'Pueblos matsés, noke koî, yawanawá y huni kuin'),
  intro=('Kambo is the secretion of the giant leaf frog, a tree frog of the Amazon. Peoples of the western Amazon have used it for generations as a strong purge, to restore strength and sharpen the senses, especially for hunting.',
         'El kambo es la secreción de la rana mono gigante, una rana arborícola de la Amazonía. Los pueblos de la Amazonía occidental la usan desde hace generaciones como una purga fuerte, para recuperar fuerza y agudizar los sentidos, sobre todo para la caza.'),
  origins=('The Matsés, Noke Koî, Yawanawá and Huni Kuin are among the peoples who keep this tradition. The frog is gathered gently at dawn, the secretion is collected from its skin, and the frog is returned unharmed to the forest.',
           'Los matsés, noke koî, yawanawá y huni kuin están entre los pueblos que guardan esta tradición. La rana se recoge con cuidado al amanecer, se toma la secreción de su piel y se devuelve sin daño al bosque.'),
  honour=('A traditional healer makes a few tiny burns on the skin and applies the secretion to them. The effect is fast and intense, with heat, swelling and purging, and it usually passes within the hour. It is done in a calm place, with the healer present throughout.',
          'Un sanador tradicional hace unas pocas quemaduras diminutas en la piel y aplica allí la secreción. El efecto es rápido e intenso, con calor, hinchazón y purga, y suele pasar en menos de una hora. Se hace en un lugar tranquilo, con quien guía presente todo el tiempo.'),
  meaning=('Among the Matsés, kambo removes panema, a heaviness or bad luck that keeps a hunter from finding game. It is a medicine of strength, endurance and alertness, given within the life of the community.',
           'Entre los matsés, el kambo quita la panema, un peso o mala suerte que impide al cazador encontrar presas. Es una medicina de fuerza, resistencia y atención, que se da dentro de la vida de la comunidad.'),
  care=(['Kambo has caused serious harm, including deaths, especially outside traditional settings.',
         'Dangerous effects include very low blood sodium from drinking large amounts of water, heart rhythm problems, liver damage and psychosis.',
         'It is not suitable for people with heart conditions, low blood pressure, a history of stroke or seizures, or during pregnancy and breastfeeding.',
         'Brazil’s health authority has banned advertising kambo as a medicine, because its benefits are not proven.'],
        ['El kambo ha causado daños graves, incluso muertes, sobre todo fuera de contextos tradicionales.',
         'Entre sus efectos peligrosos están el sodio muy bajo en sangre por beber mucha agua, alteraciones del ritmo cardíaco, daño hepático y psicosis.',
         'No es adecuado para personas con problemas cardíacos, presión baja, antecedentes de derrame cerebral o convulsiones, ni durante el embarazo y la lactancia.',
         'La autoridad sanitaria de Brasil prohibió anunciar el kambo como medicamento, porque sus beneficios no están demostrados.']),
  respect=('Growing demand outside the Amazon puts pressure on the frogs and on the communities that care for them. Support Indigenous-led use, never buy the secretion online, and remember that the frog is a living relative, not a product.',
           'La demanda creciente fuera de la Amazonía presiona a las ranas y a las comunidades que las cuidan. Apoya el uso liderado por pueblos indígenas, no compres nunca la secreción por internet y recuerda que la rana es un pariente vivo, no un producto.')),
]

OVERVIEW = dict(
  title=('Ancestral medicines', 'Medicinas Ancestrales'),
  sub=('Sacred medicines kept by Indigenous peoples of the Americas for generations', 'Medicinas sagradas que los pueblos indígenas de América guardan desde hace generaciones'),
  intro=('These medicines are not substances to try: they are relationships, kept by peoples with their own languages, songs and rules. Here we share their cultural and spiritual context, with respect for those who keep them.',
         'Estas medicinas no son sustancias para probar: son relaciones, guardadas por pueblos con sus propias lenguas, cantos y normas. Aquí compartimos su contexto cultural y espiritual, con respeto por quienes las cuidan.'),
  warnH=('Ancestral medicines deserve deep respect and care.', 'Las medicinas ancestrales merecen profundo respeto y cuidado.'),
  warnP=('This section shares their cultural and spiritual context, not how to prepare or dose them. They can carry real health risks, and their legal status differs from country to country. Talk to a doctor first, and take part only with experienced traditional guides from the lineage.',
         'Esta sección comparte su contexto cultural y espiritual, no cómo prepararlas ni dosificarlas. Pueden conllevar riesgos reales para la salud y su situación legal cambia de un país a otro. Consulta primero a un médico y participa solo con guías tradicionales experimentados del linaje.'),
  hList=('Four medicines, four peoples', 'Cuatro medicinas, cuatro pueblos'))

PAGE_CSS = '''<style>
/* medicine pages: same system as the home page, plus reading layout */
.crumbs{position:static;z-index:auto;background:none;backdrop-filter:none;-webkit-backdrop-filter:none;padding:0;border:0;font-size:14px;color:var(--soft);margin:0 0 18px;display:flex;flex-wrap:wrap;gap:6px}
.crumbs a{color:var(--soft)}
.crumbs a:hover{color:var(--ink)}
.mhero .top{align-items:end}
.mhero h1{font-size:clamp(40px,7vw,76px)}
.mhero .sub{font-weight:600;color:var(--ink);font-size:17px;margin:0 0 12px}
.scene.med{height:clamp(240px,34vw,420px)}
.rows{display:grid;gap:clamp(28px,4vw,48px)}
.mrow{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:24px 56px;align-items:start}
.mrow h2{font-size:clamp(26px,3vw,34px);margin:0}
.mrow p{margin:0;font-size:18px;line-height:1.65}
.care{border:1px solid var(--line);border-left:4px solid var(--brand);border-radius:28px;background:var(--sage);padding:clamp(22px,3.4vw,40px)}
.care ul{margin:14px 0 0;padding:0;list-style:none;display:grid;gap:10px}
.care li{display:grid;grid-template-columns:22px minmax(0,1fr);gap:10px;font-size:17px}
.care li svg{width:20px;height:20px;margin-top:4px}
.care .intro{margin:0;font-weight:600;color:var(--ink);max-width:none}
.mcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:18px}
.mcard{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:32px 32px 32px 10px;overflow:hidden;text-decoration:none;color:var(--ink);background:var(--card);transition:transform .25s}
.mcard:hover{transform:translateY(-3px)}
.mcard:focus-visible{outline:3px solid var(--sun);outline-offset:3px}
.mcard .art{position:relative;height:170px;background:#393D35}
.mcard .art svg{position:absolute;inset:0;width:100%;height:100%}
.mcard .txt{padding:18px 22px 22px;display:flex;flex-direction:column;gap:6px;flex:1}
.mcard h3{margin:0;font-size:22px}
.mcard p{margin:0;font-size:15.5px;color:var(--soft);flex:1}
.mcard .ppl{font-size:14px;font-weight:700;color:var(--sun)}
.mcard .more{font-weight:700;font-size:15px;margin-top:6px}
.endcta{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
@media(prefers-reduced-motion:reduce){.mcard{transition:none}}
@media(max-width:900px){.mrow{grid-template-columns:minmax(0,1fr);gap:10px}.mrow p{font-size:17px}}
</style>'''

ICON_DOT = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 5.5v5.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><circle cx="10" cy="14.3" r="1.2" fill="currentColor"/></svg>'

def t(key, en):  # element text with an i18n key
    return f'<span data-i18n="{key}">{E(en)}</span>'

def card(m, es, keybase):
    return (f'<a class="mcard" href="{m["slug"]}.html"><div class="art">{sky(hash(m["slug"])%999, ART[m["slug"]](), "360 10 560 420")}</div>'
            f'<div class="txt"><span class="ppl" data-i18n="{keybase}p">{E(m["people"][0])}</span><h3>{E(m["name"][0])}</h3><p data-i18n="{keybase}s">{E(m["short"][0])}</p><span class="more"><span data-i18n="readMore">{E(COMMON_EN["readMore"])}</span> <span aria-hidden="true">→</span></span></div></a>'), {
            f'{keybase}p': m['people'][1], f'{keybase}s': m['short'][1]}

RIS = 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
REL_IC = {
 'med': f'<path d="M24 42V22M24 22c0-8 5-13 13-14 0 9-5 14-13 14zM24 28c0-7-4-11-11-12 0 8 4 12 11 12z" {RIS}/>',
 'prac': f'<path d="M24 38c-6-4-9-10-9-16 4 1 7 4 9 8 2-4 5-7 9-8 0 6-3 12-9 16z" {RIS}/><path d="M24 30c-2-6-2-13 0-20 2 7 2 14 0 20zM6 30c5-2 10-1 13 3M42 30c-5-2-10-1-13 3" {RIS}/>',
 'res': f'<path d="M8 10c6-2 11-1 16 3 5-4 10-5 16-3v28c-6-2-11-1-16 3-5-4-10-5-16-3z" {RIS}/><path d="M24 13v28" {RIS}/>',
 'dz': f'<path d="M10 8h22l6 6v26H10z" {RIS}/><path d="M16 20h16M16 27h16M16 34h9" {RIS}/>',
 'ps': f'<path d="M24 5l15 6v11c0 10-6 17-15 21C15 39 9 32 9 22V11z" {RIS}/><path d="M17 24l5 5 9-10" {RIS}/>',
 'bitter2': f'<path d="M10 38C10 20 22 9 40 8c0 18-11 30-29 30z" {RIS}/><path d="M10 38l17-17M19 29h-6M24 24v-6" {RIS}/>',
 'bath': f'<path d="M24 6c6 8 11 14 11 21a11 11 0 0 1-22 0c0-7 5-13 11-21z" {RIS}/><path d="M18.5 28a5.5 5.5 0 0 0 5.5 5.5" {RIS}/>',
 'mush': f'<path d="M6 24a18 14 0 0 1 36 0z" {RIS}/><path d="M19 24v12a5 5 0 0 0 10 0V24" {RIS}/>',
 'vine': f'<path d="M24 44c0-10 8-12 8-22S24 6 24 4M24 44c0-10-8-12-8-22" {RIS}/><path d="M32 22c5 0 8-3 9-8-5 0-8 3-9 8zM16 22c-5 0-8-3-9-8 5 0 8 3 9 8z" {RIS}/>',
 'maloka': f'<path d="M6 40h36M10 40V24L24 8l14 16v16" {RIS}/><path d="M20 40v-9h8v9" {RIS}/>',
 'moon': f'<path d="M34 30A13 13 0 1 1 22 10a10 10 0 0 0 12 20z" {RIS}/>',
 'games': f'<circle cx="24" cy="24" r="7" {RIS}/><circle cx="24" cy="13" r="7" {RIS}/><circle cx="24" cy="35" r="7" {RIS}/><circle cx="14.5" cy="18.5" r="7" {RIS}/><circle cx="33.5" cy="18.5" r="7" {RIS}/><circle cx="14.5" cy="29.5" r="7" {RIS}/><circle cx="33.5" cy="29.5" r="7" {RIS}/>',
}
REL_INFO = {
 'medicinas-ancestrales': ('med', 'Ancestral medicines', 'Medicinas Ancestrales', 'Niños Santos, Ayahuasca, Rapé and Kambo', 'Niños Santos, Ayahuasca, Rapé y Kambo', False),
 'practicas': ('prac', 'Practices', 'Prácticas', 'Reiki, sound healing, meditation and breathwork', 'Reiki, sanación con sonido, meditación y respiración', False),
 'recursos': ('res', 'Resources', 'Recursos', 'Books, medicine music, podcasts and handouts', 'Libros, música medicina, podcasts y material descargable', False),
 'dieta-del-perdon': ('dz', 'La Dieta del Perdón', 'La Dieta del Perdón', 'Seven days of written affirmations before your ceremony', 'Siete días de afirmaciones escritas antes de tu ceremonia', True),
 'bano-de-limpieza': ('bath', 'Ancestral Cleansing Bath', 'Baño de Limpieza Ancestral', 'A ritual bath in three waters', 'Un baño ritual en tres aguas', True),
 'banos-de-plantas': ('bitter2', 'Energy Cleansing Plant Baths', 'Baños de Plantas de Limpieza Energética', 'Plant baths and basil tea before the ceremony', 'Baños de plantas y té de albahaca antes de la ceremonia', True),
 'preparacion-psilocibina': ('ps', 'Physical, Mental and Spiritual Preparation', 'Preparación Física, Mental y Espiritual', 'A guide on Niños Santos', 'Una guía sobre los Niños Santos', True),
 'ninos-santos': ('mush', 'Niños Santos', 'Niños Santos', 'The sacred mushrooms of Mesoamerica', 'Los hongos sagrados de Mesoamérica', False),
 'ayahuasca': ('vine', 'Ayahuasca', 'Ayahuasca', 'The sacred brew of the Amazon', 'La bebida sagrada de la Amazonía', False),
 'portal': ('maloka', 'La Maloka', 'La Maloka', 'The space for Traveling Souls', 'El espacio de las Almas viajeras', True),
 'juegos': ('games', 'Game Center', 'Centro de Juegos', 'Gentle games on reciprocity and breath', 'Juegos suaves sobre la reciprocidad y la respiración', False),
 'index.html#circles': ('moon', 'Events', 'Eventos', 'Circles and gatherings of the network', 'Círculos y encuentros de la red', False),
}
RELATED = {
 'medicinas-ancestrales': ['preparacion-psilocibina', 'practicas', 'recursos'],
 'ninos-santos': ['preparacion-psilocibina', 'dieta-del-perdon', 'recursos'],
 'ayahuasca': ['dieta-del-perdon', 'practicas', 'recursos'],
 'rape': ['medicinas-ancestrales', 'practicas', 'recursos'],
 'kambo': ['medicinas-ancestrales', 'dieta-del-perdon', 'recursos'],
 'practicas': ['medicinas-ancestrales', 'juegos', 'recursos'],
 'juegos': ['practicas', 'recursos', 'index.html#circles'],
 'resources': ['practicas', 'juegos', 'portal'],
 'dieta-del-perdon': ['preparacion-psilocibina', 'bano-de-limpieza', 'recursos'],
 'preparacion-psilocibina': ['dieta-del-perdon', 'ninos-santos', 'practicas'],
 'portal': ['dieta-del-perdon', 'preparacion-psilocibina', 'bano-de-limpieza'],
 'bano-de-limpieza': ['banos-de-plantas', 'dieta-del-perdon', 'preparacion-psilocibina'],
 'banos-de-plantas': ['bano-de-limpieza', 'dieta-del-perdon', 'preparacion-psilocibina'],
}


def related(slug):
    if slug not in RELATED:
        return '', {}
    es = {'relH': 'Sigue explorando', 'relLock': 'En La Maloka'}
    lock = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>'
    cards = ''
    for n, tgt in enumerate(RELATED[slug]):
        ic, te, ts, de, ds, locked = REL_INFO[tgt]
        k = f'rel{n}'
        es[k + 't'] = ts; es[k + 'd'] = ds
        href = tgt if '.html' in tgt else tgt + '.html'
        badge = f'<span class="rel-lock">{lock}<span data-i18n="relLock">In La Maloka</span></span>' if locked else ''
        cards += (f'<li><a class="rel-card" href="{href}"><span class="rel-ic"><svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">{REL_IC[ic]}</svg></span>'
                  f'<span class="rel-tx"><span class="rel-t" data-i18n="{k}t">{E(te)}</span><span class="rel-d" data-i18n="{k}d">{E(de)}</span>{badge}</span>'
                  f'<span class="rel-go" aria-hidden="true">→</span></a></li>')
    html_ = f'\n<section class="band rel" aria-labelledby="relH"><div class="wrap"><h2 id="relH" data-i18n="relH">Keep exploring</h2><ul class="rel-grid">{cards}</ul></div></section>'
    return html_, es

def page(slug, title, desc, body, es, search):
    es_all = dict(COMMON_ES); es_all.update(es)
    rel_html, rel_es = related(slug)
    es_all.update(rel_es)
    body = body + rel_html
    return f'''<!DOCTYPE html>
<html lang="en" data-title-en="{E(title[0])} · Conscientia" data-title-es="{E(title[1])} · Conscientia">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(d){{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;d.classList.add('mo');setTimeout(function(){{if(!window.csMotion)d.classList.remove('mo')}},2500)}})(document.documentElement)</script>
<meta name="robots" content="noindex, nofollow">
<title>{E(title[0])} · Conscientia</title>
<meta name="claude:search" content="{E(search)}">
<meta name="description" content="{E(desc)}">
{FAV}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{CSS_HREF}">
{PAGE_CSS}
</head>
<body>{BODY_TOP}{body}
</main>

{FOOT}

<script>window.PAGE_ES={json.dumps(es_all, ensure_ascii=False)};</script>
<script src="assets/i18n.js"></script>
<script src="assets/nav.js"></script>
<script src="assets/search.js"></script>
<script src="assets/motion.js"></script>
<script src="assets/egg.js"></script>
<script src="assets/breath.js"></script>
<script src="assets/titles.js"></script>
</body>
</html>
'''

def crumbs(extra=None):
    out = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span>'
    if extra:
        out += f'<a href="medicinas-ancestrales.html">{t("med", "Ancestral medicines")}</a><span aria-hidden="true">›</span><span aria-current="page">{E(extra)}</span>'
    else:
        out += f'<span aria-current="page">{t("med", "Ancestral medicines")}</span>'
    return out + '</nav>'

MI = {
 'origins': '<path d="M6 38l12-18 8 11 5-7 11 14z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><circle cx="34" cy="12" r="4.5" fill="none" stroke="currentColor" stroke-width="2.4"/>',
 'honour': '<path d="M24 6c5 6 8 10 8 15a8 8 0 0 1-16 0c0-5 3-9 8-15z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 17c2 3 3 4.5 3 6.5a3 3 0 0 1-6 0c0-2 1-3.5 3-6.5z" fill="currentColor"/><path d="M15 34h18v8H15z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>',
 'meaning': '<path d="M4 24s7-12 20-12 20 12 20 12-7 12-20 12S4 24 4 24z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><circle cx="24" cy="24" r="6" fill="none" stroke="currentColor" stroke-width="2.4"/><circle cx="24" cy="24" r="2" fill="currentColor"/>',
 'pulse': '<path d="M4 26h9l4-10 6 20 5-14 3 4h13" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
 'shield': '<path d="M24 5l15 6v11c0 10-6.5 17-15 21-8.5-4-15-11-15-21V11z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 15v11M24 31v1" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
 'pill': '<rect x="8" y="17" width="32" height="14" rx="7" transform="rotate(-35 24 24)" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M19 17l10 14" stroke="currentColor" stroke-width="2.4" transform="rotate(-2 24 24)"/>',
 'scale': '<path d="M24 8v32M14 40h20M10 14h28" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M10 14l-5 11a5 5 0 0 0 10 0zM38 14l-5 11a5 5 0 0 0 10 0z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>',
 'heart': '<path d="M24 39S8 30 8 19a8 8 0 0 1 16-3 8 8 0 0 1 16 3c0 11-16 20-16 20z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>',
 'people': '<circle cx="17" cy="16" r="5" fill="none" stroke="currentColor" stroke-width="2.4"/><circle cx="32" cy="18" r="4" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M7 38v-3a10 10 0 0 1 20 0v3M27 30a8 8 0 0 1 14 5v3" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
 'pin': '<path d="M24 43s13-12 13-23a13 13 0 0 0-26 0c0 11 13 23 13 23z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><circle cx="24" cy="20" r="4.5" fill="none" stroke="currentColor" stroke-width="2.4"/>',
 'leaf': '<path d="M10 38C10 20 22 9 40 8c0 18-11 30-29 30z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M10 38l18-18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
 'quote': '<path d="M8 30c0-9 4-15 12-18l1 3c-4 2-6 5-6 8h5v11H8zM27 30c0-9 4-15 12-18l1 3c-4 2-6 5-6 8h5v11H27z" fill="currentColor"/>',
 'keyboard': '<rect x="5" y="13" width="38" height="23" rx="5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 21h2M19 21h2M26 21h2M33 21h2M12 28h2M17 28h14M34 28h2" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'contrast': '<circle cx="24" cy="24" r="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M24 8a16 16 0 0 1 0 32z" fill="currentColor"/>',
 'outline': '<path d="M8 11h6M19 11h21M8 24h6M19 24h21M8 37h6M19 37h14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'phone': '<rect x="14" y="5" width="20" height="38" rx="4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M21 37h6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'touch': '<path d="M20 26V11a3 3 0 0 1 6 0v12l8 2a4 4 0 0 1 3 5l-2 9H20l-6-9a3 3 0 0 1 5-3z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'image': '<rect x="6" y="9" width="36" height="30" rx="5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="17" cy="19" r="3.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M7 35l11-10 8 7 5-4 10 8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'search': '<circle cx="21" cy="21" r="12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M30 30l11 11" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'mail': '<rect x="5" y="11" width="38" height="27" rx="4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M7 14l17 13 17-13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'access': '<circle cx="24" cy="9" r="4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M9 16c5 2 10 3 15 3s10-1 15-3M24 19v9l-6 14M24 28l6 14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'tool': '<path d="M29 7a9 9 0 0 0-8 12L7 33a4 4 0 0 0 6 6l14-14a9 9 0 0 0 12-8l-6 3-5-5z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',

}
CARE_ICONS = ['pulse', 'shield', 'pill', 'scale', 'heart']

def svg48(k, cls=''):
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">{MI[k]}</svg>'

def sentences(t):
    s = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡])', t, maxsplit=1)
    return (s[0], s[1] if len(s) > 1 else '')

def med_page(m):
    es = {}
    def x(key, pair):
        es[key] = pair[1]
        return E(pair[0])
    def two(key, pair):
        a_en, b_en = sentences(pair[0]); a_es, b_es = sentences(pair[1])
        es[key + 'A'] = a_es; es[key + 'B'] = b_es
        return (f'<p class="mlead" data-i18n="{key}A">{E(a_en)}</p>' + (f'<p data-i18n="{key}B">{E(b_en)}</p>' if b_en else ''))
    sub_en = m['sub'][0].split(' · '); sub_es = m['sub'][1].split(' · ')
    chips = f'<li>{svg48("leaf")}<span data-i18n="subA">{E(sub_en[0])}</span></li>'
    es['subA'] = sub_es[0]
    if len(sub_en) > 1:
        chips += f'<li>{svg48("pin")}<span data-i18n="subB">{E(" · ".join(sub_en[1:]))}</span></li>'
        es['subB'] = ' · '.join(sub_es[1:])
    chips += f'<li>{svg48("people")}<span data-i18n="ppl">{E(m["people"][0])}</span></li>'
    es['ppl'] = m['people'][1]
    journey = ''
    for n, (k, hk) in enumerate([('origins', 'hOrigins'), ('honour', 'hHonour'), ('meaning', 'hMeaning')]):
        journey += (f'<li class="mstep"><div class="mmed"><span class="mblob" aria-hidden="true"></span>{svg48(k, "mic")}<span class="mnum" aria-hidden="true">0{n + 1}</span></div>'
                    f'<div class="mtext"><h2 data-i18n="{hk}">{E(COMMON_EN[hk])}</h2>{two(k, m[k])}</div></li>')
    care = ''
    for i, en in enumerate(m['care'][0]):
        es[f'c{i}'] = m['care'][1][i]
        care += f'<li><span class="cic">{svg48(CARE_ICONS[i % len(CARE_ICONS)])}</span><span data-i18n="c{i}">{E(en)}</span></li>'
    others, more = '', {}
    for o in MEDS:
        if o is m: continue
        c, k = card(o, None, 'o_' + o['slug'].replace('-', '_')); others += c; more.update(k)
    es.update(more)
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    {crumbs(m['name'][0])}
    <div class="top">
      <h1>{E(m['name'][0])}</h1>
      <div>
        <ul class="mchips">{chips}</ul>
        {two('intro', m['intro'])}
      </div>
    </div>
  </div>
  <div class="wrap scene med">{sky(len(m['slug'])*31, ART[m['slug']]())}</div>
</header>

<section class="band mjourney">
  <div class="wrap"><ol class="msteps">{journey}</ol></div>
</section>

<section class="band mcare">
  <div class="wrap">
    <div class="mcarehead"><span class="mcareic">{svg48('shield')}</span><div><h2 data-i18n="hCare">{E(COMMON_EN['hCare'])}</h2><p class="intro" data-i18n="careIntro">{E(COMMON_EN['careIntro'])}</p></div></div>
    <ul class="mcarelist" role="list">{care}</ul>
  </div>
</section>

<section class="mrespect">
  <div class="wrap">
    {svg48('quote', 'mq')}
    <h2 data-i18n="hRespect">{E(COMMON_EN['hRespect'])}</h2>
    {two('respect', m['respect'])}
    <div class="endcta"><a class="btn" href="index.html#share" data-i18n="ctaShare">{E(COMMON_EN['ctaShare'])}</a><a class="btn ghost" href="medicinas-ancestrales.html" data-i18n="ctaAll">{E(COMMON_EN['ctaAll'])}</a></div>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <h2 data-i18n="hOthers">{E(COMMON_EN['hOthers'])}</h2>
    <div class="mcards" style="margin-top:22px">{others}</div>
    <p class="note" style="margin-top:22px" data-i18n="sample">{E(COMMON_EN['sample'])}</p>
  </div>
</section>'''
    search = (f'A page of the Conscientia website about {m["name"][0]}, {m["short"][0][0].lower()}{m["short"][0][1:]} '
              'It explains where it comes from, how it is honoured, what it means, care and safety, and respect for its peoples, in English and Spanish.')
    out = page(m['slug'], m['name'], m['short'][0], body, es, search)
    return out.replace('</head>', MED_VIS_CSS + '\n</head>', 1)

MED_VIS_CSS = """<style>
.mchips{list-style:none;margin:0 0 20px;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.mchips li{display:inline-flex;align-items:center;gap:10px;padding:9px 16px 9px 10px;border-radius:999px;background:var(--card);box-shadow:var(--shadow-sm);font-size:15px;font-weight:600;line-height:1.35;color:var(--ink)}
.mchips svg{flex:none;width:28px;height:28px;padding:5px;border-radius:50%;background:var(--moss);color:#FAF8F3}
.mhero p.mlead,.mlead{font:500 clamp(19px,1.9vw,23px)/1.45 Outfit,sans-serif;color:var(--ink);margin:0 0 10px}
.mjourney{background:var(--sage)}
.msteps{list-style:none;margin:0;padding:0;display:grid;gap:clamp(36px,6vw,72px);position:relative}
.msteps::before{content:"";position:absolute;left:calc(clamp(110px,14vw,170px)/2);top:40px;bottom:40px;border-left:2px dashed #AAA99A}
.mstep{position:relative;display:grid;grid-template-columns:clamp(110px,14vw,170px) minmax(0,1fr);gap:clamp(22px,4vw,56px);align-items:center}
.mstep:nth-child(even) .mmed{order:0}
.mmed{position:relative;display:grid;place-items:center;aspect-ratio:1}
.mblob{position:absolute;inset:0;background:#A5AA8C;border-radius:58% 42% 52% 48% / 46% 56% 44% 54%;box-shadow:var(--shadow-md)}
.mstep:nth-child(2) .mblob{background:#777B68;border-radius:44% 56% 47% 53% / 55% 43% 57% 45%}
.mstep:nth-child(3) .mblob{background:#393D35;border-radius:52% 48% 60% 40% / 42% 58% 42% 58%}
.mic{position:relative;width:46%;height:46%;color:#FAF8F3}
.mnum{position:absolute;right:-4px;top:-4px;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:var(--card);color:var(--ink);font:600 14px "DM Sans",sans-serif;box-shadow:var(--shadow-sm)}
.mtext{background:var(--card);border-radius:28px;padding:clamp(22px,3vw,36px);box-shadow:var(--shadow-md);max-width:820px}
.mtext h2{font-size:clamp(26px,3vw,36px);margin:0 0 12px}
.mtext p{font-size:17px;line-height:1.7;color:var(--soft);margin:0}
.mtext p.mlead{font:500 clamp(19px,1.8vw,22px)/1.45 Outfit,sans-serif;color:var(--ink);margin-bottom:10px}
.mcarehead{display:flex;gap:20px;align-items:center;margin-bottom:26px}
.mcareic{flex:none;display:grid;place-items:center;width:72px;height:72px;border-radius:50%;background:var(--moss);color:#FAF8F3;box-shadow:var(--shadow-md)}
.mcareic svg{width:36px;height:36px}
.mcarehead h2{margin:0 0 6px}
.mcarehead .intro{margin:0;font-size:18px;color:var(--soft)}
.mcarelist{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:16px}
.mcarelist li{display:flex;flex-direction:column;gap:14px;background:var(--card);border-radius:24px;padding:22px;box-shadow:var(--shadow-md);font-size:16.5px;line-height:1.55;border-top:4px solid #A5AA8C}
.cic{display:grid;place-items:center;width:52px;height:52px;border-radius:16px;background:#E9EAE0;color:var(--ink)}
.cic svg{width:28px;height:28px}
.mrespect{background:#393D35;color:#E6E2D9;padding:clamp(64px,9vw,110px) max(5vw,16px)}
.mrespect .wrap{max-width:900px}
.mrespect .mq{width:56px;height:56px;color:#A5AA8C;margin-bottom:10px}
.mrespect h2{color:#FAF8F3}
.mrespect .t2{color:#C9CDB0}
.mrespect p{font-size:18px;line-height:1.7;color:#E6E2D9;margin:0}
.mrespect p.mlead{font:italic 400 clamp(22px,2.6vw,30px)/1.45 Georgia,"DejaVu Serif",serif;color:#FAF8F3;margin:6px 0 16px}
.mrespect .btn{background:#FAF8F3;color:#393D35}
.mrespect .btn.ghost{background:transparent;color:#FAF8F3;box-shadow:inset 0 0 0 2px rgb(250 248 243 / .85)}
.mrespect .btn:focus-visible{outline:3px solid #FAF8F3;outline-offset:3px}
@media(max-width:700px){.mstep{grid-template-columns:minmax(0,1fr);gap:16px}.mmed{width:110px}.msteps::before{display:none}}
</style>"""

def overview():
    es = {k: v[1] for k, v in OVERVIEW.items() if k != 'title'}
    cards = ''
    for m in MEDS:
        c, k = card(m, None, 'm_' + m['slug'].replace('-', '_')); cards += c; es.update(k)
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    {crumbs()}
    <div class="top">
      <h1 data-i18n="med">{E(OVERVIEW['title'][0])}</h1>
      <div>
        <p class="sub" data-i18n="sub">{E(OVERVIEW['sub'][0])}</p>
        <p data-i18n="intro">{E(OVERVIEW['intro'][0])}</p>
      </div>
    </div>
  </div>
</header>

<section class="band">
  <div class="wrap">
    <div class="care owarn" role="note" style="margin-bottom:clamp(28px,4vw,44px)">{svg48('shield', 'owico')}<div><p class="intro"><span data-i18n="warnH">{E(OVERVIEW['warnH'][0])}</span></p><p style="margin:8px 0 0;max-width:none" data-i18n="warnP">{E(OVERVIEW['warnP'][0])}</p></div></div>
    <h2 data-i18n="hList">{E(OVERVIEW['hList'][0])}</h2>
    <div class="mcards" style="margin-top:22px">{cards}</div>
    <div class="endcta"><a class="btn" href="index.html#share" data-i18n="ctaShare">{E(COMMON_EN['ctaShare'])}</a><a class="btn ghost" href="index.html#ethics" data-i18n="fEthics">Our ethics</a></div>
    <p class="note" style="margin-top:22px" data-i18n="sample">{E(COMMON_EN['sample'])}</p>
  </div>
</section>'''
    search = ('The ancestral medicines section of the Conscientia website: an overview of Niños Santos, ayahuasca, rapé and kambo, with a safety note and a card linking to each medicine’s own page, in English and Spanish. '
              'White page with midnight-blue night illustrations in rounded cards.')
    return page('medicinas-ancestrales', OVERVIEW['title'], OVERVIEW['intro'][0], body, es, search)

for m in MEDS:
    open(m['slug'] + '.html', 'w', encoding='utf-8').write(med_page(m))
open('medicinas-ancestrales.html', 'w', encoding='utf-8').write(overview())
print('written', [m['slug'] for m in MEDS] + ['medicinas-ancestrales'])

# ---------- Resources page ----------
# Each entry: (title, original title or None, by, year, description EN, description ES, tags EN, tags ES)
# Add new entries to a list, or a new category to RES_CATS, and run this script again.
RES_CATS = [
 dict(id='books', name=('Books', 'Libros'), icon='book', items=[
  ('Braiding Sweetgrass', 'Una trenza de hierba sagrada', 'Robin Wall Kimmerer', '2013',
   'A Potawatomi botanist weaves Indigenous teachings and plant science into a call for reciprocity with the living world.',
   'Una botánica potawatomi entrelaza enseñanzas indígenas y ciencia de las plantas en una invitación a la reciprocidad con el mundo vivo.',
   ['Reciprocity', 'Plants'], ['Reciprocidad', 'Plantas']),
  ('Sand Talk', None, 'Tyson Yunkaporta', '2019',
   'An Aboriginal scholar shows how Indigenous ways of thinking, in patterns and relationships, can help us live well together.',
   'Un académico aborigen muestra cómo las formas indígenas de pensar, en patrones y relaciones, pueden ayudarnos a vivir bien juntos.',
   ['Indigenous thought'], ['Pensamiento indígena']),
  ('The Cosmic Serpent', 'La serpiente cósmica', 'Jeremy Narby', '1995',
   'An anthropologist’s account of his time with the Asháninka in the Peruvian Amazon and their knowledge of plants and ayahuasca.',
   'El relato de un antropólogo sobre su tiempo con los asháninka en la Amazonía peruana y su conocimiento de las plantas y la ayahuasca.',
   ['Ayahuasca', 'Amazon'], ['Ayahuasca', 'Amazonía']),
  ('María Sabina: Her Life and Chants', 'Vida de María Sabina: la sabia de los hongos', 'Álvaro Estrada', '1977',
   'The life of the Mazatec healer María Sabina, told in her own words, with the chants of her veladas.',
   'La vida de la sabia mazateca María Sabina, contada con sus propias palabras, con los cantos de sus veladas.',
   ['Niños Santos', 'Mazatec'], ['Niños Santos', 'Mazateco']),
  ('Decolonizing Methodologies', 'A descolonizar las metodologías', 'Linda Tuhiwai Smith', '1999',
   'A Māori scholar on how research has treated Indigenous peoples, and how to work with communities on their own terms.',
   'Una académica maorí sobre cómo la investigación ha tratado a los pueblos indígenas, y cómo trabajar con las comunidades en sus propios términos.',
   ['Ethics'], ['Ética']),
 ]),
 dict(id='music', name=('Medicine Music', 'Música Medicina'), icon='music', items=[
  ('Lila Downs', None, 'Singer, Mexico', None,
   'A singer from Oaxaca who sings in Spanish, English and Indigenous languages such as Mixtec and Zapotec.',
   'Cantante de Oaxaca que canta en español, inglés y lenguas indígenas como el mixteco y el zapoteco.',
   ['Oaxaca'], ['Oaxaca']),
  ('Susana Baca', None, 'Singer, Peru', None,
   'A singer and researcher who keeps alive the songs and rhythms of Afro-Peruvian communities.',
   'Cantante e investigadora que mantiene vivos los cantos y ritmos de las comunidades afroperuanas.',
   ['Peru'], ['Perú']),
  ('Renata Flores', None, 'Singer, Peru', None,
   'A young singer from Ayacucho who sings rap and pop in Quechua, bringing her language to new generations.',
   'Una joven cantante de Ayacucho que canta rap y pop en quechua y acerca su lengua a nuevas generaciones.',
   ['Quechua'], ['Quechua']),
 ]),
 dict(id='podcasts', name=('Podcasts', 'Pódcasts'), icon='mic', items=[
  ('La Buena Plática', None, 'Rodrigo Macías · in Spanish', None,
   'A podcast exploring astrology, numerology, dreams, past lives and more. With expert guests, it talks about birth charts, family trees, the Akashic records and emotional healing.',
   'La Buena Plática es un podcast donde exploramos astrología, numerología, sueños, vidas pasadas y más. Con invitados expertos, hablamos de cartas astrales, árbol genealógico, registros akáshicos y sanación emocional.',
   ['Astrology', 'Healing'], ['Astrología', 'Sanación']),
 ]),
 dict(id='films', name=('Films', 'Películas'), icon='film', items=[
  ('Embrace of the Serpent', 'El abrazo de la serpiente', 'Ciro Guerra', '2015',
   'An Amazonian shaman, the last of his people, guides two scientists decades apart in search of a sacred plant.',
   'Un chamán amazónico, el último de su pueblo, guía a dos científicos, con décadas de diferencia, en busca de una planta sagrada.',
   ['Amazon', 'Colombia'], ['Amazonía', 'Colombia']),
  ('Ixcanul', None, 'Jayro Bustamante', '2015',
   'A young Kaqchikel Maya woman on the slopes of a volcano in Guatemala, told in her own language.',
   'Una joven maya kaqchikel en las faldas de un volcán en Guatemala, contada en su propia lengua.',
   ['Maya', 'Guatemala'], ['Maya', 'Guatemala']),
  ('Birds of Passage', 'Pájaros de verano', 'Cristina Gallego and Ciro Guerra', '2018',
   'A Wayuu family in Colombia and what happens to its traditions when the drug trade arrives.',
   'Una familia wayuu en Colombia y lo que les pasa a sus tradiciones cuando llega el narcotráfico.',
   ['Wayuu', 'Colombia'], ['Wayuu', 'Colombia']),
 ]),
 dict(id='handouts', name=('Handouts', 'Material descargable'), icon='doc', soon=True, items=[
  ('La Dieta del Perdón', 'La Dieta del Perdón', 'Conscientia · in Spanish', None,
   'Seven days of written affirmations to let go of the past and open to love, as preparation for your ceremony.',
   'Siete días de afirmaciones escritas para liberar el pasado y abrirte al amor, como preparación para tu ceremonia.',
   ['Ceremony', 'Forgiveness'], ['Ceremonia', 'Perdón']),
  ('Physical, mental and spiritual preparation', 'Preparación física, mental y espiritual', 'Conscientia · in Spanish', None,
   'An information guide on Niños Santos (psilocybin mushrooms): food, rest, emotional and spiritual preparation, safety and integration.',
   'Guía informativa sobre los Niños Santos (hongos con psilocibina): alimentación, descanso, preparación emocional y espiritual, seguridad e integración.',
   ['Niños Santos', 'Safety'], ['Niños Santos', 'Seguridad']),
  ('Ancestral cleansing bath', 'Baño de limpieza ancestral', 'Conscientia · from an ASEDUPAZ video', None,
   'A ritual bath in three waters, cleansing, bitter and sweet, with its ingredients, steps and safety notes.',
   'Un baño ritual en tres aguas, limpieza, amargo y dulce, con sus ingredientes, pasos y notas de seguridad.',
   ['Cleansing', 'Plants'], ['Limpieza', 'Plantas']),
  ('Energy cleansing plant baths', 'Baños de plantas de limpieza energética', 'Conscientia · in Spanish', None,
   'Rue, pirul and rosemary baths, morning and night, before the ceremony, plus basil tea to release trauma and susto.',
   'Baños de ruda, pirul y romero, en la mañana y en la noche, antes de la ceremonia, y té de albahaca para liberar traumas y susto.',
   ['Ceremony', 'Plants'], ['Ceremonia', 'Plantas']),
  ('Caring for ancestral knowledge', 'Cuidar el conocimiento ancestral', 'Conscientia', None,
   'Our six agreements on one page: consent, attribution, reciprocity, meaningful connections, elders lead, care for each other.',
   'Nuestros seis acuerdos en una página: consentimiento, atribución, reciprocidad, conexiones significativas, guían los mayores, cuidarnos mutuamente.',
   ['Ethics'], ['Ética']),
  ('Preparing for an online circle', 'Prepararte para un círculo en línea', 'Conscientia', None,
   'What to expect, how to take part, and how to care for what is shared in the circle.',
   'Qué esperar, cómo participar y cómo cuidar lo que se comparte en el círculo.',
   ['Circles'], ['Círculos']),
  ('Ancestral medicines: questions to ask first', 'Medicinas ancestrales: preguntas antes de participar', 'Conscientia', None,
   'Questions to ask yourself, your doctor and a guide before taking part in any ceremony.',
   'Preguntas para hacerte a ti, a tu médico y a quien guía antes de participar en cualquier ceremonia.',
   ['Safety'], ['Seguridad']),
 ]),
]

RES_ICONS = {
 'book': '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
 'music': '<path d="M9 18V5l11-2v13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17" cy="16" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/>',
 'mic': '<rect x="9" y="3" width="6" height="11" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
 'film': '<rect x="3" y="4" width="18" height="16" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4" stroke="currentColor" stroke-width="1.8"/>',
 'doc': '<path d="M6 2h8l5 5v15H6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M14 2v5h5M9 13h7M9 17h7" fill="none" stroke="currentColor" stroke-width="1.8"/>',
}

RES_JS = r'''<script>
(function(){
var f=document.querySelector('.rfilter');if(!f)return;
var jump=document.querySelector('nav.jump'),secs=[].slice.call(document.querySelectorAll('.rsec')),empty=document.querySelector('.fempty'),num=f.querySelector('.fnum');
var cat='all',med='all';
f.hidden=false;if(jump)jump.hidden=true;
function apply(){
var total=0;
secs.forEach(function(s){
var n=0;
[].forEach.call(s.querySelectorAll('.res'),function(r){var ok=med==='all'||r.getAttribute('data-med')===med;r.hidden=!ok;if(ok)n++});
var show=(cat==='all'||s.getAttribute('data-cat')===cat)&&n>0;s.hidden=!show;if(show)total+=n;
});
num.textContent=total;empty.hidden=total>0;
f.querySelectorAll('[data-cat]').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-cat')===cat?'true':'false')});
f.querySelectorAll('[data-med]').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-med')===med?'true':'false')});
}
f.addEventListener('click',function(e){var b=e.target.closest('.fchip');if(!b)return;if(b.hasAttribute('data-cat'))cat=b.getAttribute('data-cat');else med=b.getAttribute('data-med');apply()});
empty.querySelector('.fclear').addEventListener('click',function(){cat='all';med='all';apply();f.querySelector('[data-cat="all"]').focus()});
var h=location.hash.slice(1);if(h&&secs.some(function(s){return s.id===h}))cat=h;
apply();
})();
</script>'''

RES_CSS = '''<style>
.rfilter{margin-top:28px;background:var(--card);border-radius:30px 30px 30px 10px;padding:20px 22px;box-shadow:var(--shadow-md);display:grid;gap:16px}
.rfilter[hidden],.fempty[hidden],.rsec[hidden],.res[hidden],nav.jump[hidden]{display:none}
.rfilter p.flabel{margin:0 0 8px;font:600 13px "DM Sans",sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
.fchips{display:flex;flex-wrap:wrap;gap:8px}
.fchip{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:500 15px "DM Sans",sans-serif;cursor:pointer;transition:background-color .25s,color .25s,border-color .25s}
.fchip svg{width:18px;height:18px}
.fchip:hover{border-color:var(--moss)}
.fchip[aria-pressed=true]{background:#393D35;border-color:#393D35;color:#FAF8F3}
.fchip:focus-visible{outline:3px solid #393D35;outline-offset:3px}
.fcount{display:inline-grid;place-items:center;min-width:22px;height:22px;padding:0 6px;border-radius:999px;background:var(--sage);color:var(--ink);font-size:12.5px;font-weight:700}
.fchip[aria-pressed=true] .fcount{background:#FAF8F3;color:#393D35}
.rfilter p.fstatus{margin:0;font-size:15px;color:var(--soft)}
.fstatus b{color:var(--ink)}
.fempty-in{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;background:var(--sage);border-radius:28px;padding:22px 26px}
.fempty-in p{margin:0;font-size:18px}
nav.jump{position:static;z-index:auto;background:none;backdrop-filter:none;-webkit-backdrop-filter:none;padding:0;border:0}
.jump{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.jump a{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);text-decoration:none;font-weight:500;font-size:15px}
.jump a:hover{border-color:var(--brand)}
.jump svg,.rhead svg{width:18px;height:18px}
.rhead{display:flex;align-items:center;gap:12px;margin-bottom:22px}
.rhead .ic{display:grid;place-items:center;width:44px;height:44px;border-radius:14px;background:var(--sage);color:var(--brand)}
.rhead h2{margin:0}
.rgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));gap:18px}
.res{display:flex;flex-direction:column;gap:8px;padding:22px 24px;border:1px solid var(--line);border-radius:28px 28px 28px 10px;background:var(--card)}
.res .meta{font-size:13.5px;font-weight:700;color:var(--sun)}
.res h3{margin:0;font-size:21px;line-height:1.25}
.res .orig{margin:0;font-size:14.5px;color:var(--soft);font-style:italic}
.res p.d{margin:0;font-size:15.5px;color:var(--ink);flex:1}
.res .tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}
.res .tags span{font-size:13px;padding:3px 10px;border-radius:999px;background:var(--sage);color:var(--ink)}
.soon{align-self:flex-start;display:inline-flex;align-items:center;gap:6px;min-height:44px;font-size:14px;font-weight:700;padding:0 14px;border-radius:999px;border:1px solid var(--brand);color:var(--brand);text-decoration:none}
.soon:hover{background:var(--sage)}
.soon svg{width:15px;height:15px}
section.rsec{scroll-margin-top:90px}
</style>'''

READ_ONLINE = {'La Dieta del Perdón': 'dieta-del-perdon.html', 'Ancestral cleansing bath': 'bano-de-limpieza.html', 'Energy cleansing plant baths': 'banos-de-plantas.html', 'Physical, mental and spiritual preparation': 'preparacion-psilocibina.html'}
MED_OF = {'The Cosmic Serpent': 'ayahuasca', 'María Sabina: Her Life and Chants': 'ninos-santos', 'Physical, mental and spiritual preparation': 'ninos-santos'}
LISTEN = {'La Buena Plática': 'https://open.spotify.com/show/048nMXlfLoBewmcckhDoFn'}

def resources():
    es = dict(
        resH='Resources', resSub='Books, medicine music, podcasts, films and handouts recommended by the network',
        resIntro='Una selección para seguir aprendiendo sobre el conocimiento ancestral, con respeto por los pueblos que lo guardan. Cada recomendación viene de la red y se revisa antes de añadirla.',
        resJump='Ir a una sección', soon='Para Almas viajeras, en La Maloka', suggestH='¿Conoces algo que deberíamos compartir?',
        suggestP='Recomienda un libro, una canción, una película o un material, sobre todo si viene de un pueblo indígena o lo cuenta en su propia voz.',
        suggestBtn='Recomienda un recurso',
        resNote='Las recomendaciones de esta primera versión son un punto de partida y la red las revisará.')
    es['resH'] = 'Recursos'; es['resSub'] = 'Libros, música medicina, pódcasts, películas y material descargable recomendados por la red'
    jump = ''
    secs = ''
    for c in RES_CATS:
        ic = f'<svg viewBox="0 0 24 24" aria-hidden="true">{RES_ICONS[c["icon"]]}</svg>'
        k = 'cat_' + c['id']
        es[k] = c['name'][1]
        jump += f'<a href="#{c["id"]}">{ic}<span data-i18n="{k}">{E(c["name"][0])}</span></a>'
        cards = ''
        for n, (title, orig, by, year, den, des, ten, tes) in enumerate(c['items']):
            kk = f'{c["id"]}{n}'
            es[kk + 'd'] = des
            meta = E(by) + (f' · {year}' if year else '')
            if by.endswith(' · in Spanish'):
                es[kk + 'b'] = by.replace(' · in Spanish', ' · en español')
                meta = f'<span data-i18n="{kk}b">{E(by)}</span>'
            if by == 'Conscientia · from an ASEDUPAZ video':
                es[kk + 'b'] = 'Conscientia · de un video de ASEDUPAZ'
                meta = f'<span data-i18n="{kk}b">{E(by)}</span>'
            if by.startswith(('Singer', 'Cantante')):
                es[kk + 'b'] = {'Singer, Mexico': 'Cantante, México', 'Singer, Peru': 'Cantante, Perú'}[by]
                meta = f'<span data-i18n="{kk}b">{E(by)}</span>'
            tags = ''
            for t_i, (a, b_) in enumerate(zip(ten, tes)):
                es[f'{kk}t{t_i}'] = b_
                tags += f'<span data-i18n="{kk}t{t_i}">{E(a)}</span>'
            o = f'<p class="orig" lang="es">{E(orig)}</p>' if orig else ''
            if c.get('soon'):
                # our own handouts: the title is translated, there is no original title
                es[kk + 'h'] = orig
                h3 = f'<h3 data-i18n="{kk}h">{E(title)}</h3>'
                o = ''
            else:
                h3 = f'<h3>{E(title)}</h3>'
            soon = f'<a class="soon" href="portal.html"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg><span data-i18n="soon">For Traveling Souls, in La Maloka</span></a>' if c.get('soon') else ''
            read = ''
            if title in READ_ONLINE:
                es['readOnline'] = 'Leer en línea'
                read = f'<a class="soon readon" href="{READ_ONLINE[title]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5c3-1 5.5-.6 8 1.2 2.5-1.8 5-2.2 8-1.2V19c-3-1-5.5-.6-8 1.2-2.5-1.8-5-2.2-8-1.2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 6.7V20" stroke="currentColor" stroke-width="2"/></svg><span data-i18n="readOnline">Read online</span></a>'
            if title in LISTEN:
                es['listenSp'] = 'Escuchar en Spotify'
                es['newTab'] = '(se abre en una pestaña nueva)'
                read = (f'<a class="soon readon listen" href="{LISTEN[title]}" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7.5 9.5c3-1 6.5-.7 9 .8M8 12.6c2.5-.7 5.3-.4 7.4.8M8.6 15.4c2-.5 4-.3 5.7.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
                        f'<span data-i18n="listenSp">Listen on Spotify</span><span class="sr" data-i18n="newTab">(opens in a new tab)</span></a>')
            med_attr = f' data-med="{MED_OF[title]}"' if title in MED_OF else ''
            cards += f'<article class="res"{med_attr}><span class="meta">{meta}</span>{h3}{o}<p class="d" data-i18n="{kk}d">{E(den)}</p><div class="tags">{tags}</div>{read}{soon}</article>'
        secs += f'''
<section class="band rsec" id="{c["id"]}" data-cat="{c["id"]}">
  <div class="wrap">
    <div class="rhead"><span class="ic">{ic}</span><h2 data-i18n="{k}">{E(c["name"][0])}</h2></div>
    <div class="rgrid">{cards}</div>
  </div>
</section>'''
    es.update(fCat='Categoría', fMed='Tipo de medicina', fAll='Todo', fAllMed='Todas', fEmpty='Todavía no hay recursos para esta selección.', fClear='Ver todo', fShow='Mostrando', fRes='recursos')
    catb = f'<button type="button" class="fchip" data-cat="all" aria-pressed="true"><span data-i18n="fAll">All</span></button>'
    for c in RES_CATS:
        ic = f'<svg viewBox="0 0 24 24" aria-hidden="true">{RES_ICONS[c["icon"]]}</svg>'
        catb += f'<button type="button" class="fchip" data-cat="{c["id"]}" aria-pressed="false">{ic}<span data-i18n="cat_{c["id"]}">{E(c["name"][0])}</span></button>'
    medb = f'<button type="button" class="fchip" data-med="all" aria-pressed="true"><span data-i18n="fAllMed">All</span></button>'
    for m in MEDS:
        n_m = sum(1 for c in RES_CATS for it in c['items'] if MED_OF.get(it[0]) == m['slug'])
        medb += f'<button type="button" class="fchip" data-med="{m["slug"]}" aria-pressed="false"><span>{E(m["name"][0])}</span><span class="fcount" aria-hidden="true">{n_m}</span></button>'
    rfilter = f'''<div class="rfilter" hidden>
      <div class="fgroup" role="group" aria-labelledby="fCatL"><p class="flabel" id="fCatL" data-i18n="fCat">Category</p><div class="fchips">{catb}</div></div>
      <div class="fgroup" role="group" aria-labelledby="fMedL"><p class="flabel" id="fMedL" data-i18n="fMed">Type of medicine</p><div class="fchips">{medb}</div></div>
      <p class="fstatus" aria-live="polite"><span data-i18n="fShow">Showing</span> <b class="fnum"></b> <span data-i18n="fRes">resources</span></p>
    </div>'''
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="resH">Resources</span></nav>
    <div class="top">
      <h1 data-i18n="resH">Resources</h1>
      <div>
        <p class="sub" data-i18n="resSub">Books, medicine music, podcasts, films and handouts recommended by the network</p>
        <p data-i18n="resIntro">A selection to keep learning about ancestral knowledge, with respect for the peoples who keep it. Every recommendation comes from the network and is reviewed before it is added.</p>
      </div>
    </div>
    <nav class="jump" aria-label="Sections" data-i18n-aria="resJump">{jump}</nav>
    {rfilter}
  </div>
</header>
{secs}
<section class="band fempty" hidden><div class="wrap"><div class="fempty-in"><p data-i18n="fEmpty">There are no resources for this selection yet.</p><button type="button" class="btn ghost fclear" data-i18n="fClear">Show all</button></div></div></section>

<section class="band">
  <div class="wrap mrow">
    <h2 data-i18n="suggestH">Know something we should share?</h2>
    <div><p data-i18n="suggestP">Recommend a book, a song, a film or a handout, especially one made by an Indigenous people or told in their own voice.</p>
    <div class="endcta"><a class="btn" href="index.html#share" data-i18n="suggestBtn">Recommend a resource</a></div>
    <p class="note" style="margin-top:22px" data-i18n="resNote">The recommendations in this first version are a starting point, to be reviewed by the network.</p></div>
  </div>
</section>'''
    search = ('The resources page of the Conscientia website: recommended books, music, films and handouts about ancestral knowledge, in sections with cards, in English and Spanish. '
              'White page with midnight-blue accents.')
    out = page('resources', ('Resources', 'Recursos'), 'Books, medicine music, podcasts, films and handouts recommended by the Conscientia network.', body, es, search)
    out = out.replace('</body>', RES_JS + '\n</body>', 1)
    return out.replace('</head>', RES_CSS + '\n</head>', 1)

open('recursos.html', 'w', encoding='utf-8').write(resources())
print('written recursos')


# ---------- Accessibility statement ----------
A11Y = [
 ('aH1', 'Our commitment', 'Nuestro compromiso', 'h2'),
 ('aP1', 'Conscientia wants everyone to be able to take part in the network, including people who use screen readers, keyboards, magnification, voice control or other assistive technology. We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA, the standard used for the Americans with Disabilities Act (ADA) and many other accessibility laws.',
  'Conscientia quiere que todas las personas puedan participar en la red, también quienes usan lectores de pantalla, teclado, ampliación, control por voz u otras tecnologías de apoyo. Buscamos cumplir las Pautas de Accesibilidad para el Contenido Web (WCAG) 2.2 en el nivel AA, el estándar que se usa para la Ley de Estadounidenses con Discapacidades (ADA) y muchas otras leyes de accesibilidad.', 'p'),
 ('aH2', 'What we do', 'Qué hacemos', 'h2'),
 ('aL', ['Every page works with a keyboard, with a visible focus outline and a "Skip to content" link.',
         'Text and buttons meet the contrast levels of WCAG AA, in light and dark mode.',
         'Pages have clear headings, landmarks and labels for screen readers, and announce the language in use (Spanish or English).',
         'The site adapts to phones, tablets and zoom up to 400% without scrolling sideways.',
         'Touch targets on phones are at least 44 pixels, and animations stop when your device asks for reduced motion.',
         'Illustrations are decorative or have a text description.'],
        ['Todas las páginas funcionan con teclado, con un contorno de foco visible y un enlace para saltar al contenido.',
         'Los textos y botones cumplen los niveles de contraste de WCAG AA, en modo claro y oscuro.',
         'Las páginas tienen encabezados, regiones y etiquetas claras para lectores de pantalla, e indican el idioma en uso (español o inglés).',
         'El sitio se adapta a teléfonos, tabletas y ampliación de hasta 400 % sin desplazamiento horizontal.',
         'En teléfonos, las zonas táctiles miden al menos 44 píxeles, y las animaciones se detienen cuando tu dispositivo pide reducir el movimiento.',
         'Las ilustraciones son decorativas o tienen una descripción en texto.'], 'ul'),
 ('aH3', 'How we check', 'Cómo lo comprobamos', 'h2'),
 ('aP3', 'We test each page with automated tools (axe-core) and by hand: with the keyboard only, at small screen sizes, with larger text spacing and in both languages. Automated tests cannot find every problem, so we also welcome your feedback.',
  'Revisamos cada página con herramientas automáticas (axe-core) y a mano: solo con teclado, en pantallas pequeñas, con mayor espaciado de texto y en los dos idiomas. Las pruebas automáticas no encuentran todos los problemas, así que también agradecemos tus comentarios.', 'p'),
 ('aH4', 'Tell us about a barrier', 'Avísanos de una barrera', 'h2'),
 ('aP4', 'If something on this site is hard to use, or you need information in another format, write to hola@conscientia.example. Tell us the page and what happened, and we will reply within five working days.',
  'Si algo en este sitio es difícil de usar, o necesitas la información en otro formato, escribe a hola@conscientia.example. Cuéntanos la página y qué ocurrió, y te responderemos en un plazo de cinco días hábiles.', 'p'),
 ('aP5', 'Last reviewed: December 2026.', 'Última revisión: diciembre de 2026.', 'note'),
]

def accessibility():
    es = {'aTitle': 'Accesibilidad', 'aSub': 'Un sitio que todas las personas puedan usar'}
    groups = []
    for k, en, esv, kind in A11Y:
        if kind == 'h2':
            groups.append({'h': (k, en, esv), 'items': []})
        else:
            groups[-1]['items'].append((k, en, esv, kind))
    LI = ['keyboard', 'contrast', 'outline', 'phone', 'touch', 'image']
    def ptag(k, en, esv, cls=''):
        es[k] = esv
        c = f' class="{cls}"' if cls else ''
        return f'<p{c} data-i18n="{k}">{E(en)}</p>'
    g1, g2, g3, g4 = groups
    es[g1['h'][0]] = g1['h'][2]; es[g2['h'][0]] = g2['h'][2]; es[g3['h'][0]] = g3['h'][2]; es[g4['h'][0]] = g4['h'][2]
    c1 = ''.join(ptag(k, en, esv, 'alead') for k, en, esv, kind in g1['items'])
    tiles = ''
    for k, en, esv, kind in g2['items']:
        for n, (a, b_) in enumerate(zip(en, esv)):
            es[f'{k}{n}'] = b_
            tiles += f'<li>{svg48(LI[n % len(LI)], "atico")}<span data-i18n="{k}{n}">{E(a)}</span></li>'
    c3 = ''.join(ptag(k, en, esv) for k, en, esv, kind in g3['items'])
    c4 = ''.join(ptag(k, en, esv, 'note' if kind == 'note' else '') for k, en, esv, kind in g4['items'])
    def h2(g):
        return f'<h2 data-i18n="{g["h"][0]}">{E(g["h"][1])}</h2>'
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="aTitle">Accessibility</span></nav>
    <div class="top"><h1 data-i18n="aTitle">Accessibility</h1><div><p class="sub" data-i18n="aSub">A site everyone can use</p></div></div>
  </div>
</header>

<section class="band">
  <div class="wrap">
    <div class="acommit">
      <div class="abadge" aria-hidden="true">{svg48('access')}<b>WCAG 2.2</b><span>AA</span></div>
      <div>{h2(g1)}{c1}</div>
    </div>
    <div class="ado">{h2(g2)}<ul class="atiles">{tiles}</ul></div>
    <div class="apair">
      <div class="acard">{svg48('search', 'amed')}{h2(g3)}{c3}</div>
      <div class="acard dark">{svg48('mail', 'amed')}{h2(g4)}{c4}</div>
    </div>
  </div>
</section>'''
    css = '''<style>
.acommit{display:grid;grid-template-columns:auto minmax(0,1fr);gap:clamp(22px,4vw,48px);align-items:center;background:var(--card);border-radius:44px 44px 44px 14px;padding:clamp(24px,4vw,44px);box-shadow:var(--shadow-md)}
.abadge{width:clamp(130px,16vw,170px);aspect-ratio:1;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3;display:grid;place-items:center;align-content:center;gap:2px;text-align:center}
.abadge svg{width:44px;height:44px;margin-bottom:4px}
.abadge b{font:600 20px/1.1 Outfit,sans-serif}
.abadge span{font:600 15px/1 "DM Sans",sans-serif;letter-spacing:.12em;color:#C9CDB0}
.acommit h2,.ado h2,.acard h2{font-size:clamp(24px,3vw,32px);margin:0 0 12px}
.acommit p.alead{font:500 clamp(18px,1.7vw,21px)/1.55 Outfit,sans-serif;color:var(--ink);margin:0;max-width:62ch}
.ado{margin:clamp(40px,6vw,64px) 0}
.atiles{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px}
.atiles li{background:var(--card);border-radius:28px 28px 28px 10px;padding:22px 22px 20px;box-shadow:var(--shadow-md);font-size:16.5px;line-height:1.55;color:var(--ink)}
.atiles .atico{display:block;width:52px;height:52px;padding:11px;border-radius:50%;background:var(--sage);color:var(--moss);margin-bottom:12px}
.apair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:18px}
.acard{background:var(--sage);border-radius:36px 36px 36px 12px;padding:clamp(24px,3.5vw,36px);box-shadow:var(--shadow-md)}
.acard p{font-size:17px;line-height:1.65;margin:0 0 12px}
.acard .amed{display:block;width:56px;height:56px;padding:12px;border-radius:50%;background:var(--card);color:var(--moss);margin-bottom:14px}
.acard.dark{background:#393D35;color:#F1EEE7}
.acard.dark h2{color:#FAF8F3}
.acard.dark .t2{color:#C9CDB0}
.acard.dark p{color:#F1EEE7}
.acard.dark p.note{color:#D6D3C9}
.acard.dark .amed{background:#4F5347;color:#FAF8F3}
@media(max-width:640px){.acommit{grid-template-columns:minmax(0,1fr);justify-items:start}}
</style>'''
    search = 'The accessibility statement of the Conscientia website: its WCAG 2.2 AA commitment, what the site does, how it is tested and how to report a barrier, in English and Spanish.'
    out = page('accesibilidad', ('Accessibility', 'Accesibilidad'), 'How the Conscientia website works for everyone, and how to report an accessibility barrier.', body, es, search)
    return out.replace('</head>', css + '\n</head>', 1)

open('accesibilidad.html', 'w', encoding='utf-8').write(accessibility())

# ---------- Practices page ----------
PS = 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
PI = {
 'hands': f'<path d="M14 30c-3-3-5-7-5-11a5 5 0 0 1 9-3M34 30c3-3 5-7 5-11a5 5 0 0 0-9-3" {PS}/><path d="M24 14v4M24 24v.5M18 38c2-3 4-4 6-4s4 1 6 4" {PS}/><circle cx="24" cy="21" r="3" {PS}/>',
 'sound': f'<path d="M8 20v8M14 14v20M20 9v30M26 16v16M32 12v24M38 19v10" {PS}/>',
 'chakra': f'<circle cx="24" cy="8" r="3" {PS}/><circle cx="24" cy="17" r="3" {PS}/><circle cx="24" cy="26" r="3" {PS}/><circle cx="24" cy="35" r="3" {PS}/><path d="M24 11v3M24 20v3M24 29v3M14 42c3-3 6-4 10-4s7 1 10 4" {PS}/>',
 'energy': f'<path d="M26 5L12 27h11l-3 16 16-23H25z" {PS}/>',
 'lotus': f'<path d="M24 38c-6-4-9-10-9-16 4 1 7 4 9 8 2-4 5-7 9-8 0 6-3 12-9 16z" {PS}/><path d="M24 30c-2-6-2-13 0-20 2 7 2 14 0 20zM6 30c5-2 10-1 13 3M42 30c-5-2-10-1-13 3" {PS}/>',
 'present': f'<circle cx="24" cy="24" r="16" {PS}/><circle cx="24" cy="24" r="8" {PS}/><circle cx="24" cy="24" r="1.5" fill="currentColor"/>',
 'breath': f'<path d="M6 18h22a5 5 0 1 0-5-5M6 26h30a5 5 0 1 1-5 5M6 34h14" {PS}/>',
 'candle': f'<path d="M24 6c3 4 4 6 4 8a4 4 0 0 1-8 0c0-2 1-4 4-8z" {PS}/><rect x="18" y="22" width="12" height="20" rx="2" {PS}/>',
 'spiral': f'<path d="M24 24a3 3 0 1 1 3 3 6 6 0 1 1 6-6 9 9 0 1 1-9-9 12 12 0 1 1-12 12" {PS}/>',
 'eye': f'<path d="M4 24s7-12 20-12 20 12 20 12-7 12-20 12S4 24 4 24z" {PS}/><circle cx="24" cy="24" r="6" {PS}/>',
 'root': f'<path d="M24 6v18M24 24c-6 0-10 4-12 10M24 24c6 0 10 4 12 10M24 24v18M16 40l-4 2M32 40l4 2" {PS}/><path d="M18 12c2-3 4-4 6-4s4 1 6 4" {PS}/>',
}
PRACTICES = [
 dict(id='holistica', icon='energy', name=('Holistic & Energy Practices', 'Prácticas Holísticas y Energéticas'),
      desc=('Practices focused on holistic well-being, energy and the mind-body connection.', 'Prácticas centradas en el bienestar holístico, la energía y la conexión mente-cuerpo.'),
      items=[('hands', ('Reiki', 'Reiki'), ('Japanese energy healing practice', 'Práctica japonesa de sanación energética')),
             ('sound', ('Sound healing', 'Sanación con sonido'), ('Vibrational and sound-based practices', 'Prácticas vibracionales y basadas en el sonido')),
             ('chakra', ('Chakra practices', 'Prácticas de chakras'), ("Working with the body's energy centres", 'Trabajo con los centros de energía del cuerpo')),
             ('energy', ('Energy work', 'Trabajo energético'), ("Practices that tend the body's subtle energy", 'Prácticas que cuidan la energía sutil del cuerpo'))]),
 dict(id='conciencia', icon='eye', name=('Spirituality & Consciousness', 'Espiritualidad y Conciencia'),
      desc=('Practices and philosophies exploring consciousness, self-awareness and spirituality.', 'Prácticas y filosofías que exploran la conciencia, el autoconocimiento y la espiritualidad.'),
      items=[('lotus', ('Meditation', 'Meditación'), ('Consciousness and inner exploration', 'Conciencia y exploración interior')),
             ('present', ('Mindfulness', 'Atención plena'), ('Present-moment awareness in daily life', 'Presencia en el momento, en la vida diaria')),
             ('breath', ('Breathwork', 'Respiración consciente'), ('Conscious breathing to calm and awaken', 'Respirar con conciencia para calmar y despertar')),
             ('candle', ('Contemplative practices', 'Prácticas contemplativas'), ('Silence, reflection and prayer', 'Silencio, reflexión y oración'))]),
]

def practicas():
    es = {'pTitle': 'Prácticas', 'pSub': 'Prácticas holísticas, energéticas y de conciencia para el bienestar y la evolución espiritual',
          'pIntro': 'Caminos para cuidar el cuerpo, la energía y la mente, que acompañan el conocimiento ancestral de la red.',
          'pJump': 'Ir a una sección', 'pTradH': 'Sanación Tradicional', 'pTradP': 'Tradiciones de sanación indígenas y ancestrales',
          'pTradL': 'Ver Medicinas Ancestrales', 'pNote': 'Esta página es una introducción. Cada práctica se ofrecerá con guías de la red.'}
    jump, secs = '', ''
    for c in PRACTICES:
        ic = f'<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">{PI[c["icon"]]}</svg>'
        es[c['id'] + 'H'] = c['name'][1]; es[c['id'] + 'D'] = c['desc'][1]
        jump += f'<a href="#{c["id"]}">{ic}<span data-i18n="{c["id"]}H">{E(c["name"][0])}</span></a>'
        cards = ''
        for n, (ik, nm, ds) in enumerate(c['items']):
            k = f'{c["id"]}{n}'
            es[k + 'h'] = nm[1]; es[k + 'd'] = ds[1]
            cards += (f'<li class="pr-card"><span class="pr-ic">{"<svg viewBox=\"0 0 48 48\" aria-hidden=\"true\" focusable=\"false\">" + PI[ik] + "</svg>"}</span>'
                      f'<h3 data-i18n="{k}h">{E(nm[0])}</h3><p data-i18n="{k}d">{E(ds[0])}</p></li>')
        secs += f'''
<section class="band pr-sec" id="{c["id"]}">
  <div class="wrap">
    <div class="pr-head"><span class="pr-big">{ic}</span><div><h2 data-i18n="{c["id"]}H">{E(c["name"][0])}</h2><p data-i18n="{c["id"]}D">{E(c["desc"][0])}</p></div></div>
    <ul class="pr-grid">{cards}</ul>
  </div>
</section>'''
    root = f'<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">{PI["root"]}</svg>'
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="pTitle">Practices</span></nav>
    <div class="top">
      <h1 data-i18n="pTitle">Practices</h1>
      <div>
        <p class="sub" data-i18n="pSub">Holistic, energy and consciousness practices for well-being and spiritual evolution</p>
        <p data-i18n="pIntro">Ways of caring for body, energy and mind that walk alongside the ancestral knowledge of the network.</p>
      </div>
    </div>
    <nav class="jump pr-jump" aria-label="Sections" data-i18n-aria="pJump">{jump}</nav>
  </div>
</header>
{secs}
<section class="band">
  <div class="wrap">
    <a class="pr-trad" href="medicinas-ancestrales.html"><span class="pr-big">{root}</span><span class="pr-tt"><span class="pr-th" data-i18n="pTradH">Traditional Healing</span><span class="pr-tp" data-i18n="pTradP">Indigenous and ancestral healing traditions</span></span><span class="pr-go"><span data-i18n="pTradL">See Ancestral medicines</span> <span aria-hidden="true">→</span></span></a>
    <p class="note" style="margin-top:22px" data-i18n="pNote">This page is an introduction. Each practice will be offered with guides from the network.</p>
  </div>
</section>'''
    css = """<style>
nav.pr-jump{position:static;z-index:auto;background:none;backdrop-filter:none;-webkit-backdrop-filter:none;padding:0;border:0}
.pr-jump{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.pr-jump a{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 18px;border-radius:999px;background:var(--card);color:var(--ink);text-decoration:none;font-weight:500;font-size:15px;box-shadow:var(--shadow-sm)}
.pr-jump svg{width:20px;height:20px}
.pr-sec{scroll-margin-top:90px}
.pr-sec:nth-of-type(even){background:var(--sage)}
.pr-head{display:grid;grid-template-columns:auto minmax(0,1fr);gap:clamp(16px,3vw,28px);align-items:center;margin-bottom:clamp(24px,4vw,36px)}
.pr-big{display:grid;place-items:center;width:clamp(64px,8vw,84px);aspect-ratio:1;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3;flex:none}
.pr-big svg{width:50%;height:50%}
.pr-head h2{margin:0 0 6px}
.pr-head p{margin:0;font-size:clamp(17px,1.6vw,20px);color:var(--soft);max-width:60ch}
.pr-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:16px}
.pr-card{background:var(--card);border-radius:32px 32px 32px 10px;padding:26px 22px 22px;box-shadow:var(--shadow-md)}
.pr-ic{display:grid;place-items:center;width:62px;height:62px;border-radius:50%;background:var(--sage);color:var(--moss);margin-bottom:16px}
.pr-sec:nth-of-type(even) .pr-ic{background:#E9EAE0}
.pr-ic svg{width:30px;height:30px}
.pr-card h3{font-size:21px;margin:0 0 6px}
.pr-card p{margin:0;font-size:16px;color:var(--soft)}
.pr-trad{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:20px;align-items:center;background:#393D35;color:#FAF8F3;border-radius:36px 36px 36px 12px;padding:clamp(20px,3vw,30px);text-decoration:none;box-shadow:var(--shadow-md)}
.pr-trad .pr-big{background:#4F5347}
.pr-th{display:block;font:600 clamp(21px,2.4vw,26px)/1.2 Outfit,sans-serif;color:#FAF8F3}
.pr-tp{display:block;margin-top:4px;color:#E6E2D9;font-size:16.5px}
.pr-go{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 18px;border-radius:999px;background:#FAF8F3;color:#393D35;font-weight:600;font-size:15px;white-space:nowrap}
.pr-trad:hover .pr-go{background:#E6E2D9}
.pr-trad:focus-visible{outline:3px solid #393D35;outline-offset:4px}
@media(max-width:640px){.pr-trad{grid-template-columns:auto minmax(0,1fr)}.pr-go{grid-column:1/-1;justify-self:start}.pr-head{grid-template-columns:minmax(0,1fr)}}
</style>"""
    search = 'The practices page of the Conscientia website: holistic and energy practices (Reiki, sound healing, chakra practices, energy work) and spirituality and consciousness practices (meditation, mindfulness, breathwork, contemplative practices), in English and Spanish.'
    out = page('practicas', ('Practices', 'Prácticas'), 'Holistic, energy and consciousness practices shared by the Conscientia network: Reiki, sound healing, meditation, breathwork and more.', body, es, search)
    return out.replace('</head>', css + '\n</head>', 1)

open('practicas.html', 'w', encoding='utf-8').write(practicas())


def juegos():
    es = {'gTitle': 'Centro de Juegos', 'gSub': 'Juegos suaves para sentir lo que compartimos',
          'gIntro': 'Sin puntos, sin prisa y sin perder. Cada juego es una pequeña práctica de conciencia.',
          'gPlay': 'Jugar', 'gTime': 'Duración', 'gHow': 'Cómo se juega',
          'w1t': 'Teje la Red', 'w1d': 'Une siete semillas de luz con hilos hasta formar una sola red, y mira cómo florece.',
          'w1a': 'Toca dos semillas', 'w1b': 'Únelas con un hilo', 'w1c': 'Teje la red completa', 'w1m': '2 a 4 minutos', 'w1k': 'Reciprocidad · Ayni',
          'w2t': 'Respira con la Luna', 'w2d': 'Inhala mientras la luna crece y exhala mientras descansa. Ocho respiraciones la llevan de nueva a llena.',
          'w2a': 'Elige un ritmo', 'w2b': 'Sigue a la luna', 'w2c': 'Llega a la luna llena', 'w2m': '1 a 3 minutos', 'w2k': 'Respiración consciente',
          'gSound': 'Ambos juegos tienen sonido opcional, apagado al inicio.',
          'gSecretH': 'Caminos escondidos', 'gSecretP': 'Teje la Red también se esconde en el sitio. Busca la semilla que brilla en el pie de página, el icono de Conexión o escribe «ayni» en cualquier página.',
          'gBreathL': 'Ver prácticas de respiración'}
    stepi = lambda n: f'<span class="gm-n" aria-hidden="true">{n}</span>'
    clock = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
    play = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>'
    weave = ('<svg class="gm-art" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><g class="gm-lines">'
             '<path d="M50 50L50 24M50 50L72.5 37M50 50L72.5 63M50 50L50 76M50 50L27.5 63M50 50L27.5 37M50 24L72.5 37L72.5 63L50 76L27.5 63L27.5 37Z"/></g>'
             '<g class="gm-bloom"><circle cx="50" cy="50" r="26"/><circle cx="50" cy="24" r="26"/><circle cx="72.5" cy="37" r="26"/><circle cx="72.5" cy="63" r="26"/><circle cx="50" cy="76" r="26"/><circle cx="27.5" cy="63" r="26"/><circle cx="27.5" cy="37" r="26"/></g>'
             '<g class="gm-dots"><circle cx="50" cy="50" r="4.5"/><circle cx="50" cy="24" r="3.6"/><circle cx="72.5" cy="37" r="3.6"/><circle cx="72.5" cy="63" r="3.6"/><circle cx="50" cy="76" r="3.6"/><circle cx="27.5" cy="63" r="3.6"/><circle cx="27.5" cy="37" r="3.6"/></g></svg>')
    import math
    ms = ''
    for k in range(8):
        a = k / 8 * 2 * math.pi - math.pi / 2
        x, y, p = 50 + 40 * math.cos(a), 50 + 40 * math.sin(a), (k + 1) / 8
        r = 4.6
        if p >= 1:
            d = f'M0,{-r}A{r},{r} 0 1 1 0,{r}A{r},{r} 0 1 1 0,{-r}Z'
        else:
            rx = abs(1 - 2 * p) * r
            d = f'M0,{-r}A{r},{r} 0 0 1 0,{r}A{rx:.2f},{r} 0 0 {0 if p < .5 else 1} 0,{-r}Z'
        ms += f'<g transform="translate({x:.2f} {y:.2f})"><circle r="{r}" class="gm-md"/><path d="{d}" class="gm-ml"/></g>'
    moon = f'<svg class="gm-art" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><circle class="gm-glow" cx="50" cy="50" r="22"/><circle class="gm-full" cx="50" cy="50" r="15"/>{ms}</svg>'
    def card(k, art, opener, mod):
        steps = ''.join(f'<li>{stepi(i + 1)}<span data-i18n="{k}{c}">{{{k}{c}}}</span></li>' for i, c in enumerate('abc'))
        return (f'<article class="gm-card {mod}" aria-labelledby="{k}t"><div class="gm-vis">{art}</div><div class="gm-body">'
                f'<p class="gm-tag" data-i18n="{k}k">{{{k}k}}</p><h2 id="{k}t" data-i18n="{k}t">{{{k}t}}</h2><p data-i18n="{k}d">{{{k}d}}</p>'
                f'<h3 class="sr" data-i18n="gHow">How to play</h3><ol class="gm-steps">{steps}</ol>'
                f'<div class="gm-foot"><span class="gm-time">{clock}<span class="sr" data-i18n="gTime">Duration</span><span data-i18n="{k}m">{{{k}m}}</span></span>'
                f'<button type="button" class="btn gm-play {opener}" aria-describedby="{k}t">{play}<span data-i18n="gPlay">Play</span></button></div></div></article>')
    en = {'w1t': 'Weave the Network', 'w1d': 'Join seven seeds of light with threads until they form one network, and watch it bloom.',
          'w1a': 'Tap two seeds', 'w1b': 'Join them with a thread', 'w1c': 'Weave the whole network', 'w1m': '2 to 4 minutes', 'w1k': 'Reciprocity · Ayni',
          'w2t': 'Breathe with the Moon', 'w2d': 'Breathe in as the moon grows and out as it rests. Eight breaths carry it from new to full.',
          'w2a': 'Choose a rhythm', 'w2b': 'Follow the moon', 'w2c': 'Reach the full moon', 'w2m': '1 to 3 minutes', 'w2k': 'Conscious breathing'}
    cards = (card('w1', weave, 'egg-open', 'gm-weave') + card('w2', moon, 'breath-open', 'gm-moon'))
    for k, v in en.items():
        cards = cards.replace('{' + k + '}', E(v))
    body = f"""
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="gTitle">Game Center</span></nav>
    <div class="top">
      <h1 data-i18n="gTitle">Game Center</h1>
      <div>
        <p class="sub" data-i18n="gSub">Gentle games to feel what we share</p>
        <p data-i18n="gIntro">No points, no rush and no losing. Each game is a small practice of awareness.</p>
      </div>
    </div>
  </div>
</header>
<section class="band gm-sec" aria-labelledby="gTitleH">
  <div class="wrap">
    <h2 class="sr" id="gTitleH" data-i18n="gTitle">Game Center</h2>
    <div class="gm-grid">{cards}</div>
    <p class="gm-snd"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span data-i18n="gSound">Both games have optional sound, off at the start.</span></p>
  </div>
</section>
<section class="band gm-more">
  <div class="wrap gm-pair">
    <div class="gm-secret"><span class="gm-seed" aria-hidden="true"></span><div><h2 data-i18n="gSecretH">Hidden Paths</h2><p data-i18n="gSecretP">Weave the Network also hides around the site. Look for the glowing seed in the footer, the Connection icon, or type “ayni” on any page.</p></div></div>
    <a class="pr-trad gm-link" href="practicas.html#conciencia"><span class="pr-big"><svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><path d="M8 20c6 0 8-6 16-6s10 6 16 6M8 28c6 0 8 6 16 6s10-6 16-6" {RIS}/></svg></span><span class="pr-tt"><span class="pr-th" data-i18n="gBreathL">See breathing practices</span></span><span class="pr-go" aria-hidden="true">→</span></a>
  </div>
</section>"""
    css = """<style>
.gm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:clamp(18px,3vw,28px)}
.gm-card{display:flex;flex-direction:column;background:var(--card);border-radius:36px 36px 36px 12px;overflow:hidden;box-shadow:var(--shadow-md)}
.gm-vis{display:grid;place-items:center;aspect-ratio:16/10;background:radial-gradient(circle at 50% 50%,#4F5347 0%,#2F322B 78%)}
.gm-moon .gm-vis{background:radial-gradient(circle at 50% 45%,#3F4D5A 0%,#232A31 80%)}
.gm-art{width:min(62%,230px);height:auto;overflow:visible}
.gm-lines path{fill:none;stroke:#E3E6CF;stroke-width:1.2;stroke-linejoin:round;opacity:.8}
.gm-bloom circle{fill:none;stroke:#C9CDB0;stroke-width:.6;opacity:.45}
.gm-dots circle{fill:#FAF8F3;filter:drop-shadow(0 0 3px rgb(250 248 243/.8))}
.gm-glow{fill:rgb(244 238 214/.12)}
.gm-full{fill:#F4EED6;filter:drop-shadow(0 0 8px rgb(244 238 214/.7))}
.gm-md{fill:#1B2026;stroke:rgb(244 238 214/.5);stroke-width:.5}
.gm-ml{fill:#F4EED6}
.mo .gm-dots circle{animation:gm-pulse 3.6s ease-in-out infinite}
.mo .gm-dots circle:nth-child(2n){animation-delay:1.2s}
.mo .gm-full,.mo .gm-glow{transform-origin:50px 50px;animation:gm-breathe 9s ease-in-out infinite}
@keyframes gm-pulse{50%{opacity:.55}}
@keyframes gm-breathe{0%,100%{transform:scale(.86)}45%,55%{transform:scale(1.14)}}
.gm-body{display:flex;flex-direction:column;flex:1;padding:clamp(22px,3vw,30px)}
.gm-tag{display:inline-block;align-self:flex-start;margin:0 0 10px;padding:5px 14px;border-radius:999px;background:var(--sage);color:var(--ink);font-size:14px;font-weight:600}
.gm-body h2{margin:0 0 8px;font-size:clamp(26px,3vw,32px)}
.gm-body>p{margin:0;color:var(--soft);font-size:16.5px}
.gm-steps{list-style:none;margin:18px 0 22px;padding:0;display:grid;gap:10px}
.gm-steps li{display:flex;align-items:center;gap:12px;font-weight:500}
.gm-n{display:grid;place-items:center;width:32px;height:32px;flex:none;border-radius:50%;background:#393D35;color:#FAF8F3;font:600 15px/1 Outfit,sans-serif}
.gm-foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.gm-time{display:inline-flex;align-items:center;gap:6px;color:var(--soft);font-size:15px}
.gm-time svg{width:20px;height:20px}
.gm-play{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding-inline:26px;font:inherit;font-weight:600;cursor:pointer}
.gm-play svg{width:18px;height:18px}
.gm-snd{display:flex;align-items:center;gap:10px;margin:24px 0 0;color:var(--soft);font-size:15.5px}
.gm-snd svg{width:22px;height:22px;flex:none}
.gm-more{background:var(--sage)}
.gm-pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:clamp(18px,3vw,28px);align-items:stretch}
.gm-secret{display:flex;gap:18px;align-items:flex-start;background:var(--card);border-radius:36px 36px 36px 12px;padding:clamp(20px,3vw,30px);box-shadow:var(--shadow-md)}
.gm-secret h2{margin:0 0 6px;font-size:clamp(22px,2.4vw,26px)}
.gm-secret p{margin:0;color:var(--soft);font-size:16px}
.gm-seed{width:18px;height:18px;flex:none;margin-top:8px;border-radius:50%;background:#777B68;box-shadow:0 0 0 6px rgb(119 123 104/.22),0 0 18px rgb(119 123 104/.5)}
.gm-link{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:18px;align-items:center;background:#393D35;color:#FAF8F3;border-radius:36px 36px 36px 12px;padding:clamp(20px,3vw,30px);text-decoration:none;box-shadow:var(--shadow-md)}
.gm-link .pr-big{display:grid;place-items:center;width:64px;aspect-ratio:1;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#4F5347;color:#FAF8F3}
.gm-link .pr-big svg{width:55%;height:55%}
.gm-link .pr-th{font:600 clamp(20px,2.2vw,24px)/1.25 Outfit,sans-serif;color:#FAF8F3}
.gm-link .pr-go{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#FAF8F3;color:#393D35;font-size:20px}
.gm-link:hover .pr-go{background:#E6E2D9}
.gm-link:focus-visible{outline:3px solid #393D35;outline-offset:4px}
</style>"""
    search = 'Game Center: gentle games about reciprocity and breath. Weave the Network and Breathe with the Moon, a breathing exercise. Juegos, centro de juegos, respiración, luna, meditación, calma, ayni.'
    out = page('juegos', ('Game Center', 'Centro de Juegos'), 'Gentle Conscientia games: Weave the Network, about reciprocity, and Breathe with the Moon, a guided breathing exercise.', body, es, search)
    return out.replace('</head>', css + '\n</head>', 1)

open('juegos.html', 'w', encoding='utf-8').write(juegos())

# ---------- La Dieta del Perdón: protected reading page, text kept exactly as written (portal-content/dieta/, encrypted by tools/portal.py) ----------
def slugify(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

DI = {
 'moment': '<circle cx="24" cy="24" r="15" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M24 15v9l6 4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
 'write': '<path d="M12 36l3-10 17-17a3.5 3.5 0 0 1 5 5L20 31z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M28 13l5 5M12 36h24" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
 'listen': '<path d="M24 38s-13-7.5-13-17a7 7 0 0 1 13-3.6A7 7 0 0 1 37 21c0 9.5-13 17-13 17z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M17 24h4l2-4 3 8 2-4h4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
 'grow': '<path d="M24 40V22" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M24 26c-8 0-12-5-12-12 8 0 12 5 12 12zM24 22c0-6 4-10 11-10 0 6-4 10-11 10z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M14 40h20" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
 'fire': '<path d="M24 41c-7 0-12-5-12-11 0-8 8-11 7-19 6 3 9 8 8 13 2-1 3-3 3-5 4 3 6 7 6 11 0 6-5 11-12 11z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 41c-3 0-5-2-5-5 0-4 5-5 5-9 3 2 5 5 5 9 0 3-2 5-5 5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
 'history': '<path d="M14 10h17a4 4 0 0 1 4 4v24H18a4 4 0 0 1-4-4z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/><path d="M19 18h10M19 24h10M19 30h6" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
 'love': '<path d="M19 33s-10-6-10-13a5.5 5.5 0 0 1 10-3 5.5 5.5 0 0 1 10 3c0 7-10 13-10 13z" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linejoin="round"/><path d="M31 37s-6-3.8-6-8.3a3.6 3.6 0 0 1 6-2 3.6 3.6 0 0 1 6 2c0 4.5-6 8.3-6 8.3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
 'parents': '<circle cx="17" cy="15" r="4.5" fill="none" stroke="currentColor" stroke-width="2.3"/><circle cx="31" cy="15" r="4.5" fill="none" stroke="currentColor" stroke-width="2.3"/><path d="M9 38v-6a8 8 0 0 1 16 0M23 38v-6a8 8 0 0 1 16 0" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>',
 'self': '<circle cx="24" cy="24" r="15" fill="none" stroke="currentColor" stroke-width="2.3"/><path d="M24 31s-7-4.2-7-9a3.8 3.8 0 0 1 7-2 3.8 3.8 0 0 1 7 2c0 4.8-7 9-7 9z" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/>',
 'divine': '<circle cx="24" cy="24" r="6.5" fill="none" stroke="currentColor" stroke-width="2.3"/><path d="M24 8v5M24 35v5M8 24h5M35 24h5M12.7 12.7l3.5 3.5M31.8 31.8l3.5 3.5M12.7 35.3l3.5-3.5M31.8 16.2l3.5-3.5" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>',
 'roots': '<path d="M24 26V10" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/><path d="M24 18c-5 0-8-3-8-8 5 0 8 3 8 8zM24 15c4 0 7-3 7-7-4 0-7 3-7 7z" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/><path d="M8 26h32M24 26c0 6-6 7-10 12M24 26c0 6 6 7 10 12M24 26v13" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>',
 'thanks': '<path d="M8 30c4-1 8 0 11 3l5 4 5-4c3-3 7-4 11-3" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/><path d="M24 10v4M14 14l2.5 3M34 14l-2.5 3" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/><path d="M17 27a7 7 0 0 1 14 0" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/>',
 'seed': '<path d="M24 6c1 10 5 14 15 15-10 1-14 5-15 15-1-10-5-14-15-15 10-1 14-5 15-15z" fill="currentColor"/>',
}
STEP_ICONS = ['moment', 'write', 'listen', 'grow', 'fire']
DAY_ICONS = ['history', 'love', 'parents', 'self', 'divine', 'roots', 'thanks']

HERO_VID_JS = r"""<script>
(function(){
var v=document.getElementById('sceneVid'),vb=document.getElementById('vidBtn');if(!v||!vb)return;
var still=matchMedia('(prefers-reduced-motion: reduce)');
function label(){var sp=vb.querySelector('span'),on=!v.paused;sp.dataset.i18n=on?'vidPause':'vidPlay';sp.dataset.en=on?'Pause video':'Play video';vb.classList.toggle('paused',!on);if(window.csI18n)csI18n.extend({});vb.title=sp.textContent}
function ready(){if(!vb.hidden)return;vb.hidden=false;if(!still.matches)v.play().catch(function(){}).finally(label);else label()}
v.addEventListener('loadeddata',ready);if(v.readyState>=2)ready();
function gone(){v.remove();vb.remove()}
v.querySelector('source').addEventListener('error',gone);if(v.networkState===3)gone();
v.addEventListener('play',label);v.addEventListener('pause',label);
vb.addEventListener('click',function(){v.paused?v.play().catch(function(){}):v.pause()});
})();
</script>"""

DZ_JS = r'''<script>
(function(){
document.addEventListener('cs:unlocked',function(){
var tl=document.querySelector('.dz-tl');if(!tl)return;
var sec=tl.closest('.dz-days'),tabs=[].slice.call(tl.querySelectorAll('.dz-node')),panels=tabs.map(function(t){return document.getElementById(t.getAttribute('aria-controls'))});
var pn=sec.querySelector('.dz-pn'),prev=pn.querySelector('.dz-prev'),next=pn.querySelector('.dz-next'),cn=pn.querySelector('.dz-cn'),fill=tl.querySelector('.dz-fill'),cur=-1;
var calm=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
tl.hidden=false;pn.hidden=false;sec.classList.add('tl-on');
panels.forEach(function(p,i){p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby',tabs[i].id);p.tabIndex=0});
function sel(i,focus){
if(i<0||i>=tabs.length||i===cur)return;
var dir=i>cur?1:-1;cur=i;
tabs.forEach(function(t,j){var on=j===i;t.setAttribute('aria-selected',on?'true':'false');t.tabIndex=on?0:-1;t.classList.toggle('done',j<i);panels[j].hidden=!on});
var p=panels[i];p.classList.remove('dz-in');p.style.setProperty('--dir',dir);void p.offsetWidth;p.classList.add('dz-in');
fill.style.width=(i/(tabs.length-1)*100)+'%';cn.textContent=i+1;prev.disabled=i===0;next.disabled=i===tabs.length-1;
if(focus)tabs[i].focus();
}
function show(){var r=tl.getBoundingClientRect();if(r.top<70||r.top>innerHeight*.6)tl.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'})}
tabs.forEach(function(t,i){t.addEventListener('click',function(){sel(i)})});
tl.addEventListener('keydown',function(e){var k=e.key,n=null;if(k==='ArrowRight')n=(cur+1)%tabs.length;else if(k==='ArrowLeft')n=(cur-1+tabs.length)%tabs.length;else if(k==='Home')n=0;else if(k==='End')n=tabs.length-1;if(n!==null){e.preventDefault();sel(n,true)}});
prev.addEventListener('click',function(){sel(cur-1);show();if(prev.disabled)next.focus()});
next.addEventListener('click',function(){sel(cur+1);show();if(next.disabled)prev.focus()});
function fromHash(scroll){var id=decodeURIComponent(location.hash.slice(1));for(var i=0;i<panels.length;i++)if(panels[i].id===id){sel(i);if(scroll)tl.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});return true}return false}
document.querySelectorAll('.dz-week a').forEach(function(a){a.addEventListener('click',function(e){var id=a.getAttribute('href').slice(1);for(var i=0;i<panels.length;i++)if(panels[i].id===id){e.preventDefault();history.replaceState(null,'','#'+id);sel(i);tl.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});tabs[i].focus({preventScroll:true});return}})});
window.addEventListener('hashchange',function(){fromHash(true)});
if(!fromHash(true))sel(0);
});
})();
</script>'''

DZ_SRC = 'portal-content/dieta/'

LOCK_ES = dict(lockH='Entrar', pwL='Contraseña', showPw='Mostrar contraseña', keep='Mantener la sesión en este dispositivo',
               pwBtn='Entrar a La Maloka', noPw='¿No tienes la contraseña? Pídela a tu guía o escribe a hola@conscientia.example.',
               keepNote='No marques esta opción en una computadora compartida.', signedIn='Sesión iniciada como estudiante.', signOut='Cerrar sesión')

def lock_html():
    return '''<section class="band" id="lock">
  <div class="wrap">
    <div class="lockcard">
      <h2 data-i18n="lockH">Sign in</h2>
      <form id="lockForm" novalidate>
        <label class="f" for="pw"><span data-i18n="pwL">Password</span>
          <input type="password" id="pw" name="password" autocomplete="current-password" aria-describedby="lockMsg" required></label>
        <label class="check"><input type="checkbox" id="showPw"><span data-i18n="showPw">Show password</span></label>
        <label class="check"><input type="checkbox" id="keep" aria-describedby="keepNote"><span data-i18n="keep">Keep me signed in on this device</span></label>
        <p class="note" id="keepNote" style="margin:-8px 0 0" data-i18n="keepNote">Leave this unchecked on a shared computer.</p>
        <p id="lockMsg" role="status" aria-live="polite"></p>
        <div><button class="btn" type="submit" id="pwBtn" data-i18n="pwBtn">Enter La Maloka</button></div>
      </form>
      <p class="note" style="margin:18px 0 0" data-i18n="noPw">Don’t have the password? Ask your guide or write to hola@conscientia.example.</p>
    </div>
  </div>
</section>'''


def dieta():
    lines = [l for l in open(DZ_SRC + 'dieta-del-perdon.txt', encoding='utf-8').read().split('\n')]
    en_lines = open(DZ_SRC + 'dieta-del-perdon.en.txt', encoding='utf-8').read().split('\n')
    assert len(en_lines) == len(lines)
    TR = {}
    for a_, b_ in zip(lines, en_lines):
        TR.setdefault(a_.strip(), b_.strip())
    dzes = {}
    def K(es_text, en_text=None):
        k = f'dz{len(dzes)}'
        dzes[k] = es_text
        return k, (en_text if en_text is not None else TR[es_text.strip()])
    def T(tag, es_text, cls='', en_text=None, extra=''):
        k, en = K(es_text, en_text)
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c}{extra} data-i18n="{k}">{E(en)}</{tag}>'
    is_caps = lambda l: l == l.upper() and re.search(r'[A-ZÁÉÍÓÚÑ]{3}', l)
    ico = lambda k, cls='': f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">{DI[k]}</svg>'
    body_lines = [l for l in lines[2:]]
    intro, sections, cur = [], [], None
    for l in body_lines:
        if not l.strip():
            continue
        if is_caps(l) and ' | ' not in l:
            cur = {'h': l, 'items': []}
            sections.append(cur)
            continue
        (cur['items'] if cur else intro).append(l)
    used = set()
    def uid(s):
        base = slugify(s)[:40] or 'parte'; i = base; n = 2
        while i in used: i = f'{base}-{n}'; n += 1
        used.add(i); return i
    P = lambda l, cls='': T('p', l, cls)

    s_how, s_days, s_prep, s_end = sections
    out = ''

    out += '<section class="band dz-intro"><div class="wrap dz-introw">'
    out += T('p', intro[0], 'dz-lead') + '<div class="dz-introc">'
    for l in intro[1:-1]:
        out += P(l)
    out += f'</div><figure class="dz-key"><span class="dz-keyic">{ico("seed")}</span>{T("p", intro[-1])}</figure>'
    out += '</div></section>'

    how_id = uid(s_how['h'])
    it = s_how['items']
    out += f'<section class="band dz-how"><div class="wrap">{T("h2", s_how["h"], extra=f' id="{how_id}"')}{T("p", it[0], "dz-sub")}<ol class="dz-steps">'
    steps, st = [], None
    for l in it[1:]:
        if re.match(r'^\d\. ', l):
            st = {'h': l, 'items': []}; steps.append(st)
        else:
            st['items'].append(l)
    for i, s_ in enumerate(steps):
        last = i == len(steps) - 1
        body = ''
        if last:
            items = s_['items']
            o1 = items.index(next(x for x in items if x.startswith('Opción 1.')))
            o2 = items.index(next(x for x in items if x.startswith('Opción 2.')))
            imp = next(x for x in items if x.startswith('Importante:'))
            body += ''.join(P(x) for x in items[:o1])
            body += '<div class="dz-opts">'
            body += f'<div class="dz-opt">{T("h4", items[o1])}{P(items[o1 + 1])}</div>'
            body += f'<div class="dz-opt">{T("h4", items[o2])}{P(items[o2 + 1])}</div></div>'
            rest = [x for x in items[o2 + 2:] if x != imp]
            body += f'<div class="dz-ritual">{"".join(P(x) for x in rest)}</div>'
            imp_en = TR[imp.strip()]
            ki, _ = K('Importante:', imp_en.split(':', 1)[0] + ':')
            kr, _ = K(imp[11:], imp_en.split(':', 1)[1])
            body += f'<p class="dz-warn"><strong data-i18n="{ki}">{E(imp_en.split(":", 1)[0])}:</strong><span data-i18n="{kr}">{E(imp_en.split(":", 1)[1])}</span></p>'
        else:
            first, more = s_['items'][0], s_['items'][1:]
            body += P(first, 'dz-first') + ''.join(P(x) for x in more)
        num, title = s_['h'][:2], s_['h'][3:]
        out += (f'<li class="dz-step{" dz-step-wide" if last else ""}" id="{uid(s_["h"])}"><div class="dz-stephead">'
                f'<span class="dz-ic">{ico(STEP_ICONS[i])}</span><h3><span class="n">{num}</span> {T("span", title, "st", TR[s_["h"].strip()][3:])}</h3></div>{body}</li>')
    out += '</ol></div></section>'

    days_id = uid(s_days['h'])
    it = s_days['items']
    days, d = [], None
    for l in it[1:]:
        if ' | ' in l and is_caps(l):
            name, title = l.split(' | ', 1)
            en_name, en_title = TR[l.strip()].split(' | ', 1)
            d = {'name': name, 'title': title, 'en_name': en_name, 'en_title': en_title, 'items': []}; days.append(d)
        else:
            d['items'].append(l)
    out += (f'<section class="dz-photo" aria-labelledby="{days_id}"><div class="wrap">{T("h2", s_days["h"], extra=f' id="{days_id}"')}'
            f'{T("p", it[0])}<nav class="dz-week" aria-label="7" data-i18n-aria="dWeek"><ol>')
    for i, dd in enumerate(days):
        did = uid(dd['name'])
        dd['id'] = did
        out += f'<li><a href="#{did}"><span class="dz-wic">{ico(DAY_ICONS[i])}</span>{T("span", dd["name"], "dz-wn", dd["en_name"])}</a></li>'
    out += '</ol></nav></div></section>'
    out += ('<section class="band dz-days"><div class="wrap"><div class="dz-tpl"><span class="dz-tpic" aria-hidden="true">' + ico('write') + '</span><div><p class="dz-tph" data-i18n="dTplH">Writing template</p>'
            '<p class="dz-tpp" data-i18n="dTplP">Print it and write your affirmation each day, with lines numbered 1 to 21 and space for your notes.</p></div>'
            '<a class="btn" href="portal.html#handouts"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg><span data-i18n="dTplB">In La Maloka</span></a></div>')
    out += '<div class="dz-tl" hidden><div class="dz-rail" role="tablist" aria-label="7" data-i18n-aria="dWeek"><span class="dz-track" aria-hidden="true"><span class="dz-fill"></span></span>'
    for i, dd in enumerate(days):
        out += (f'<button type="button" role="tab" class="dz-node" id="tab-{dd["id"]}" aria-controls="{dd["id"]}" aria-selected="false" tabindex="-1">'
                f'<span class="dz-nic" aria-hidden="true">{ico(DAY_ICONS[i])}</span><span class="dz-nn">{i+1}</span>{T("span", dd["name"], "dz-nl", dd["en_name"])}</button>')
    out += '</div></div><div class="dz-timeline">'
    for i, dd in enumerate(days):
        items = dd['items']
        assert items[0] == 'Afirmación:'
        aff, paras = items[1], items[2:]
        out += (f'<div class="dz-day" id="{dd["id"]}" data-n="{i+1}"><span class="dz-dot" aria-hidden="true">{ico(DAY_ICONS[i])}</span><div class="dz-card">'
                f'<h3>{T("span", dd["name"], "dname", dd["en_name"])}<span class="sep" aria-hidden="true"> | </span>{T("span", dd["title"], "dtitle", dd["en_title"])}</h3>'
                f'<div class="dz-aff">{T("p", "Afirmación:", "aff")}{T("blockquote", aff)}</div>'
                f'<div class="dz-notes">{"".join(P(x) for x in paras)}</div></div></div>')
    out += ('</div><div class="dz-pn" hidden><button type="button" class="btn ghost dz-prev"><span aria-hidden="true">←</span> <span data-i18n="dPrev">Previous day</span></button>'
            '<p class="dz-count" aria-live="polite"><b class="dz-cn">1</b> / 7</p>'
            '<button type="button" class="btn dz-next"><span data-i18n="dNext">Next day</span> <span aria-hidden="true">→</span></button></div></div></section>')

    prep_id = uid(s_prep['h'])
    it = s_prep['items']
    paras = [x for x in it if not x.startswith('* ')]
    ready = [x[2:] for x in it if x.startswith('* ')]
    out += f'<section class="band dz-prep"><div class="wrap"><div class="dz-prepw"><figure class="dz-prepimg"><img src="assets/img/dieta-prep.jpg?v=2" alt="" width="720" height="900" loading="lazy" decoding="async"></figure><div class="dz-prepr">{T("h2", s_prep["h"], extra=f' id="{prep_id}"')}{"".join(P(x) for x in paras)}<ul class="dz-ready">'
    out += ''.join(f'<li><span aria-hidden="true">{ico("seed")}</span>{T("span", x, en_text=TR["* " + x][2:])}</li>' for x in ready)
    out += '</ul></div></div></div></section>'

    end_id = uid(s_end['h'])
    it = s_end['items']
    out += (f'<section class="dz-end" aria-labelledby="{end_id}"><div class="wrap"><svg class="dz-emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>{T("h2", s_end["h"], extra=f' id="{end_id}"')}'
            f'{"".join(P(x) for x in it[:-1])}{T("p", it[-1], "closing")}<p class="dz-backw"><a class="btn dz-back" href="recursos.html#handouts"><span aria-hidden="true">←</span> <span data-i18n="dBack">Back to Resources</span></a></p></div></section>')

    es = {'resH': 'Recursos', 'dLang': 'Texto original en español.', 'dSub': lines[1], 
          'dBack': 'Volver a Recursos', 'dWeek': 'Los 7 días', 'dJump': 'En esta página', 'dPrev': 'Día anterior', 'dNext': 'Día siguiente', 'dTpl': 'Descargar la plantilla para escribir (en La Maloka)', 'dTplH': 'Plantilla para escribir', 'dTplP': 'Imprímela y escribe tu afirmación cada día, con líneas numeradas del 1 al 21 y espacio para tus notas.', 'dTplB': 'En La Maloka'}
    es.update(dzes)
    jump = ''.join(T('a', h, extra=f' href="#{i}"') for i, h in [(how_id, s_how['h']), (days_id, s_days['h']), (prep_id, s_prep['h']), (end_id, s_end['h'])])
    es.update(dzes)
    secret = f"""<div class="dz-jumpbar"><div class="wrap"><nav class="jump dz-jump" aria-label="On this page" data-i18n-aria="dJump">{jump}</nav></div></div>
<div class="dieta">{out}</div>"""
    secret_es = {k: v for k, v in es.items() if k in dzes or k in ('dBack', 'dWeek', 'dJump', 'dPrev', 'dNext', 'dTplH', 'dTplP', 'dTplB')}
    import json as _j
    secret = re.sub(r'href="index\.html', 'href="./', secret)
    secret = re.sub(r'href="([a-z0-9-]+)\.html', r'href="\1', secret)
    os.makedirs('portal-content/pages', exist_ok=True)
    open('portal-content/pages/dieta.html', 'w', encoding='utf-8').write(secret)
    _j.dump(secret_es, open('portal-content/pages/dieta-es.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    es = {k: v for k, v in es.items() if k not in secret_es}
    es.update(LOCK_ES)
    es.update(vidPause='Pausar video', vidPlay='Reproducir video')
    es.update(dSub='Una práctica de siete días para Almas viajeras', dLock='Este material es solo para las Almas viajeras de La Maloka. Entra con tu contraseña para leerlo.')
    es.pop('dLang', None)
    body = f"""
<header class="fhero dz-fhero" id="top" aria-labelledby="dzH">
  <video id="sceneVid" muted loop playsinline preload="metadata" poster="assets/video/river.jpg" aria-hidden="true" tabindex="-1"><source src="assets/video/river.mp4" type="video/mp4"></video>
  <svg class="emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>
  <button type="button" class="vidbtn" id="vidBtn" hidden><svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg><svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg><span data-i18n="vidPause">Pause video</span></button>
  <div class="in">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><a href="recursos.html#handouts"><span data-i18n="resH">Resources</span></a><span aria-hidden="true">›</span><span aria-current="page">La Dieta del Perdón</span></nav>
    <h1 id="dzH" lang="es">{E(lines[0])}</h1>
    <p class="lede" data-i18n="dSub">A seven-day practice for Traveling Souls</p>
    <div class="dact"><a class="btn" href="portal.html#handouts"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg><span data-i18n="dTpl">Download the writing template (in La Maloka)</span></a></div>
  </div>
</header>
<div class="dz-lockwrap"><p class="dz-locknote" data-i18n="dLock">This material is only for La Maloka’s Traveling Souls. Sign in with your password to read it.</p></div>
{lock_html()}
<div id="portal" data-box="dieta.json" hidden>
  <div class="wrap dz-pbarw"><h2 id="portalTitle" tabindex="-1" class="sr">La Dieta del Perdón</h2><div class="pbar"><p class="who" data-i18n="signedIn">You are signed in as a student.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div></div>
  <div id="portalBody"></div>
</div>"""
    global DZ_CSS
    css = DZ_CSS = """<style>
.dieta p{font-size:18px;line-height:1.7;margin:0 0 12px}
.dieta h2{font-size:clamp(28px,3.6vw,44px);margin:0 0 14px}
.dz-sub{font-size:20px!important;color:var(--soft);max-width:60ch;margin-bottom:34px!important}
.dz-introw{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px 64px;align-items:start}
.dz-lead{font:400 clamp(22px,2.4vw,28px)/1.5 Outfit,sans-serif!important;color:var(--ink);margin:0!important}
.dz-introc p{color:var(--soft)}
.dz-key{grid-column:1/-1;margin:8px 0 0;display:grid;grid-template-columns:56px minmax(0,1fr);gap:18px;align-items:center;background:var(--moss);color:var(--onmoss);border-radius:28px;padding:26px clamp(22px,4vw,44px);box-shadow:var(--shadow-md)}
.dz-key p{margin:0!important;font:italic 400 clamp(19px,2vw,23px)/1.55 Georgia,"DejaVu Serif",serif!important;color:var(--onmoss)}
.dz-keyic{display:grid;place-items:center;width:56px;height:56px;border-radius:50%;background:rgb(250 248 243 / .12);color:#C9CDB0}
.dz-keyic svg{width:28px;height:28px}
.dz-how{background:var(--sage)}
.dz-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.dz-step{background:var(--card);border-radius:28px;padding:26px clamp(20px,3vw,32px) 16px;box-shadow:var(--shadow-md)}
.dz-step p{font-size:16.5px;color:var(--soft)}
.dz-step p.dz-first{font-size:18px;color:var(--ink)}
.dz-step-wide{grid-column:1/-1}
.dz-stephead{display:flex;align-items:center;gap:16px;margin-bottom:14px}
.dz-stephead h3{font-size:22px;margin:0}
.dz-stephead .n{display:none}
.dz-ic{flex:none;display:grid;place-items:center;width:58px;height:58px;border-radius:50%;background:var(--moss);color:#FAF8F3;box-shadow:var(--shadow-sm)}
.dz-ic svg{width:30px;height:30px}
.dz-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0}
.dz-opt{background:var(--sage);border-radius:20px;padding:18px 20px 8px}
.dz-opt h4{font-size:18px;margin:0 0 6px}
.dz-ritual{border-left:3px solid #A5AA8C;padding-left:18px;margin:16px 0}
.dz-ritual p{font-style:italic}
.dz-warn{display:block;background:#393D35;color:#FAF8F3!important;border-radius:18px;padding:14px 18px!important;font-size:16px!important}
.dz-photo{position:relative;isolation:isolate;color:#FAF8F3;padding:clamp(70px,10vw,130px) max(5vw,16px) clamp(40px,6vw,64px);background:#2B2E27 url(assets/img/dieta-week.jpg) center 70%/cover}
.dz-photo::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgb(30 36 32 / .55),rgb(27 31 27 / .88))}
.dz-photo h2{color:#FAF8F3}
.dz-photo .t2{color:#C9CDB0}
.dz-photo p{font-size:20px!important;color:#F1EEE7;max-width:60ch}
.dz-week ol{list-style:none;margin:30px 0 0;padding:0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px}
.dz-week a{display:flex;flex-direction:column;align-items:center;gap:8px;padding:14px 6px;border-radius:20px;background:rgb(250 248 243 / .1);color:#FAF8F3;text-decoration:none;font:600 14px "DM Sans",sans-serif;min-height:44px;border:1px solid rgb(250 248 243 / .22)}
.dz-week a:hover{background:rgb(250 248 243 / .2)}
.dz-week a:focus-visible{outline:3px solid #FAF8F3;outline-offset:2px}
.dz-wic svg{width:30px;height:30px;color:#C9CDB0}
.dz-timeline{list-style:none;margin:0 auto;padding:0;max-width:880px;position:relative}
.dz-timeline::before{content:"";position:absolute;left:27px;top:20px;bottom:20px;width:2px;background:linear-gradient(#A5AA8C,#777B68)}
.dz-day{position:relative;display:grid;grid-template-columns:56px minmax(0,1fr);gap:22px;margin-bottom:26px;scroll-margin-top:90px}
.dz-dot{position:relative;display:grid;place-items:center;width:56px;height:56px;border-radius:50%;background:var(--moss);color:#FAF8F3;box-shadow:0 0 0 6px var(--bg),var(--shadow-sm)}
.dz-dot svg{width:28px;height:28px}
.dz-card{background:var(--card);border-radius:28px;padding:24px clamp(20px,3vw,34px) 12px;box-shadow:var(--shadow-md)}
.dz-card h3{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;font-size:21px;margin:0 0 16px}
.dname{background:var(--moss);color:var(--onmoss);padding:4px 12px;border-radius:999px;font:600 13px "DM Sans",sans-serif;letter-spacing:.1em}
.sep{display:none}
.dz-aff{background:#E9EAE0;border-radius:22px;padding:16px 22px 18px;margin:0 0 16px}
.dz-aff .aff{font:600 13px "DM Sans",sans-serif!important;letter-spacing:.08em;color:var(--soft);margin:0 0 4px!important}
.dz-aff blockquote{margin:0;font:italic 400 clamp(19px,2vw,23px)/1.5 Georgia,"DejaVu Serif",serif;color:var(--ink)}
.dz-notes p{font-size:16.5px;color:var(--soft)}
.dz-prepimg{margin:0;border-radius:46% 54% 40% 60%/34% 38% 62% 66%;overflow:hidden;box-shadow:var(--shadow-md);width:100%;aspect-ratio:4/5;position:sticky;top:110px}
.dz-prepr>p{max-width:60ch}
.dz-prepr .dz-ready{margin-top:24px}
.dz-prepimg img{display:block;width:100%;height:100%;object-fit:cover}
.dz-prepw{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:32px clamp(36px,5vw,72px);align-items:start}
.dz-ready{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.dz-ready li{display:flex;gap:10px;align-items:flex-start;background:var(--card);border-radius:20px;padding:16px 16px;font-size:16.5px;line-height:1.45;box-shadow:var(--shadow-sm)}
.dz-ready li>span:first-child{flex:none;color:#6A6E5A}
.dz-ready li>span+span{flex:1;min-width:0}
.dz-ready li svg{width:22px;height:22px}
.dz-end{background:linear-gradient(180deg,rgb(57 61 53 / .82) 0%,rgb(57 61 53 / .86) 55%,#393D35 100%),url(assets/img/dieta-end.jpg?v=2) center 40%/cover no-repeat #393D35;color:#E6E2D9;text-align:center;padding:clamp(64px,9vw,120px) max(5vw,16px)}
.dz-end h2,.dz-end p{text-shadow:0 1px 18px rgb(0 0 0 / .35)}
.dz-end .wrap{max-width:760px}
.dz-end .dz-backw{margin:40px 0 0}
.dz-end .dz-back{background:#FAF8F3;color:#393D35;border-color:#FAF8F3;text-shadow:none}
.dz-end .dz-back:hover{background:#E6E2D9}
.dz-end .dz-back:focus-visible{outline:3px solid #FAF8F3;outline-offset:3px}
.dz-end h2{color:#FAF8F3}
.dz-end .t2{color:#C9CDB0}
.dz-end p{color:#E6E2D9}
.dz-end p.closing{font:italic 400 clamp(26px,3.4vw,38px)/1.35 Georgia,"DejaVu Serif",serif;color:#FAF8F3;margin:34px 0 0}
.dz-emb{width:72px;height:72px;color:#C9CDB0;margin:0 auto 18px;display:block}
.dlang{margin:14px 0 0}
.dz-fhero{min-height:min(48vh,448px);background-image:url(assets/video/river.jpg)}

.dz-fhero .in{padding-top:clamp(40px,5vw,64px);padding-bottom:clamp(30px,4vw,48px)}
.dz-fhero h1{margin-bottom:12px}
.dz-fhero .crumbs{margin-bottom:18px}
.dz-fhero .crumbs,.dz-fhero .crumbs a,.dz-fhero .crumbs span{color:#F1EEE7}
.dz-fhero .dlang{color:#E6E2D9;font-size:15px}
.dz-lockwrap{padding:clamp(36px,5vw,56px) max(5vw,16px) 0;text-align:center}
.dz-locknote{max-width:52ch;margin:0 auto;font-size:18px;color:var(--soft)}
.dz-lockwrap+#lock{padding-top:24px}
.dz-pbarw{padding-top:28px}
.dz-fhero .dact .btn.ghost{background:transparent;color:#FAF8F3;box-shadow:inset 0 0 0 2px rgb(250 248 243 / .85);border-color:transparent}
.dz-jumpbar{padding:22px max(5vw,16px) 4px}
.dz-jumpbar .dz-jump{margin-top:0}
.dact{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}
.dact .btn svg{width:18px;height:18px;margin-right:8px;vertical-align:-3px}
.dz-jump{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px}
.dz-jump a{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;box-shadow:var(--shadow-sm)}
.dz-jump a:hover{border-color:var(--brand)}
@media(max-width:900px){.dz-prepimg{max-width:420px;margin:0 auto;position:static}.dz-introw,.dz-prepw{grid-template-columns:minmax(0,1fr)}.dz-steps{grid-template-columns:minmax(0,1fr)}.dz-week ol{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:600px){.dz-opts,.dz-ready{grid-template-columns:minmax(0,1fr)}.dz-week ol{grid-template-columns:repeat(2,minmax(0,1fr))}.dz-day{grid-template-columns:minmax(0,1fr);gap:0;margin-bottom:18px}.dz-dot,.dz-timeline::before{display:none}.dz-card{padding:20px 18px 8px;border-radius:24px}.dz-aff{padding:14px 16px;border-radius:18px}.dz-aff blockquote{font-size:18.5px}.dz-step{padding:22px 18px 10px}.dz-key{grid-template-columns:minmax(0,1fr)}.dz-ic{width:48px;height:48px}.dz-ic svg{width:24px;height:24px}}
@media print{.topbar,body>nav,footer,.dact,.crumbs,.dz-jump,.dz-week,.dz-backw{display:none!important}.dz-photo,.dz-end{background:none!important;color:#000}.dz-photo *,.dz-end *{color:#000!important}.dz-step,.dz-card,.dz-ready li,.dz-key{box-shadow:none;border:1px solid #ccc}}
.dz-days{overflow-x:clip}
.dz-tl{scroll-margin-top:100px}
.dz-tpl{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:18px;align-items:center;max-width:980px;margin:0 auto clamp(30px,5vw,48px);background:var(--card);border-radius:30px 30px 30px 10px;padding:18px 22px;box-shadow:var(--shadow-md)}
.dz-tpic{display:grid;place-items:center;width:56px;height:56px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.dz-tpic svg{width:26px;height:26px}
.dz-tph{margin:0;font:600 19px/1.3 Outfit,sans-serif;color:var(--ink)}
.dz-tpp{margin:2px 0 0;font-size:15.5px!important;color:var(--soft)}
@media(max-width:640px){.dz-tpl{grid-template-columns:auto minmax(0,1fr)}.dz-tpl .btn{grid-column:1/-1;justify-self:start}}
.dz-tl[hidden],.dz-pn[hidden],.tl-on .dz-day[hidden]{display:none}
.dz-rail{position:relative;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));max-width:980px;margin:0 auto clamp(24px,4vw,40px)}
.dz-track{position:absolute;left:calc(100% / 14);right:calc(100% / 14);top:31px;height:4px;border-radius:4px;background:#C4C0B4}
.dz-fill{display:block;height:100%;width:0;border-radius:inherit;background:linear-gradient(90deg,#A5AA8C,#393D35);transition:width .7s cubic-bezier(.2,.7,.2,1)}
.dz-node{position:relative;display:flex;flex-direction:column;align-items:center;gap:8px;min-height:44px;padding:0 2px 6px;background:none;border:0;border-radius:18px;cursor:pointer;color:var(--soft);font:600 14.5px "DM Sans",sans-serif}
.dz-nic{display:grid;place-items:center;width:64px;height:64px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:var(--card);border:2px solid #C4C0B4;color:var(--moss);box-shadow:var(--shadow-md);transition:transform .45s cubic-bezier(.2,.7,.2,1),background-color .45s,color .45s,border-color .45s}
.dz-nic svg{width:28px;height:28px}
.dz-nn{position:absolute;top:-6px;left:calc(50% + 14px);display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:#FAF8F3;border:1px solid #A5AA8C;color:var(--ink);font:600 12px/1 Outfit,sans-serif}
.dz-node:hover .dz-nic{transform:translateY(-3px)}
.dz-node.done .dz-nic{background:#E6E2D9;border-color:#A5AA8C}
.dz-node[aria-selected=true]{color:var(--ink)}
.dz-node[aria-selected=true] .dz-nic{background:#393D35;border-color:#393D35;color:#FAF8F3;transform:scale(1.12)}
.dz-node[aria-selected=true] .dz-nn{background:#393D35;border-color:#FAF8F3;color:#FAF8F3}
.dz-node[aria-selected=true] .dz-nl{text-decoration:underline 2px;text-underline-offset:6px}
.dz-node:focus-visible{outline:3px solid #393D35;outline-offset:4px}
.tl-on .dz-timeline::before,.tl-on .dz-dot{display:none}
.tl-on .dz-day{grid-template-columns:minmax(0,1fr);margin:0;scroll-margin-top:110px}
.tl-on .dz-day:focus-visible{outline:3px solid #393D35;outline-offset:6px;border-radius:28px}
.tl-on .dz-card{padding-top:clamp(24px,3vw,32px)}
.dz-pn{display:flex;align-items:center;justify-content:space-between;gap:12px;max-width:880px;margin:22px auto 0}
.dz-count{margin:0;font:500 16px Outfit,sans-serif;color:var(--soft)}
.dz-cn{font-size:22px;color:var(--ink)}
.dz-pn .btn:disabled{opacity:.45;cursor:default;box-shadow:none;transform:none}
@media(prefers-reduced-motion:no-preference){.dz-in{animation:dzIn .6s cubic-bezier(.2,.7,.2,1)}@keyframes dzIn{from{opacity:0;transform:translateX(calc(var(--dir,1) * 34px))}}}
@media(max-width:700px){.dz-nic{width:44px;height:44px}.dz-nic svg{width:21px;height:21px}.dz-track{top:21px}.dz-nn{width:20px;height:20px;font-size:11px;left:calc(50% + 8px);top:-7px}.dz-nl{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.dz-node{padding-bottom:0}.dz-node[aria-selected=true] .dz-nic{transform:scale(1.08)}}
@media(max-width:420px){.dz-nic{width:40px;height:40px}.dz-track{top:19px}.dz-pn .btn{padding-left:16px;padding-right:16px}.dz-pn [data-i18n]{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.dz-pn .btn{min-width:52px;justify-content:center}}
@media print{.dz-tl,.dz-pn{display:none!important}.tl-on .dz-day[hidden]{display:block!important}}
</style>"""
    search = 'La Dieta del Perdón: a seven-day forgiveness practice for La Maloka’s Traveling Souls (password protected).'
    out_html = page('dieta-del-perdon', ('La Dieta del Perdón', 'La Dieta del Perdón'), 'La Dieta del Perdón: material para Almas viajeras de La Maloka.', body, es, search)
    out_html = out_html.replace('</body>', DZ_JS + '\n' + HERO_VID_JS + '\n</body>', 1)
    out_html = out_html.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>', 1)
    return out_html.replace('</head>', PORTAL_CSS + '\n' + css + '\n</head>', 1)


print('written accesibilidad')

# ---------- Student portal (the page is public; its content is encrypted, see tools/portal.py) ----------
PORTAL_CSS = '''<style>
.lockcard{max-width:520px;border:1px solid var(--line);border-radius:32px 32px 32px 10px;background:var(--card);padding:clamp(22px,4vw,36px)}
.lockcard h2{margin:0 0 6px;font-size:clamp(24px,3vw,30px)}
.lockcard form{display:grid;gap:14px;margin-top:18px}
.lockcard label.f{display:grid;gap:6px;font-weight:600}
.lockcard input[type=password],.lockcard input[type=text]{min-height:48px;padding:0 16px;border:1.5px solid var(--soft);border-radius:14px;background:var(--bg);color:var(--ink);font:16px "DM Sans",sans-serif}
.lockcard input[aria-invalid=true]{border-color:#b3261e}
.check{display:flex;align-items:center;gap:10px;min-height:44px;font-size:16px}
.check input{width:24px;height:24px;accent-color:var(--moss);margin:0}
#lockMsg{min-height:1.5em;margin:0;font-weight:600}
#lockMsg.err{color:light-dark(#b3261e,#ffb4ab)}
.pbar{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;margin-top:22px}
.pbar .who{margin:0;font-weight:600}
.btn.small{min-height:44px;padding:0 18px;font-size:15px}
.btn svg{width:18px;height:18px}
.psec h2{margin:0 0 10px}
.psec>.wrap>p{max-width:62ch}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:18px;margin-top:20px}
.pcard,.pmod{display:flex;flex-direction:column;gap:8px;padding:22px 24px;border:1px solid var(--line);border-radius:28px 28px 28px 10px;background:var(--card)}
.pcard h3,.pmod h3{margin:0;font-size:21px;line-height:1.25}
.pcard p,.pmod p{margin:0;font-size:16px}
.pcard .btn{align-self:flex-start;margin-top:auto}
.pmeta{font-size:13.5px;font-weight:700;color:var(--sun)}
.pmods{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:18px;margin-top:20px}
.plessons{margin:6px 0 0;padding:0;list-style:none;display:grid;gap:8px}
.plessons details{border:1px solid var(--line);border-radius:16px;background:var(--bg)}
.plessons summary{cursor:pointer;min-height:44px;display:flex;align-items:center;padding:8px 14px;font-weight:600;list-style-position:inside}
.plessons summary:focus-visible{outline:3px solid var(--sun);outline-offset:2px;border-radius:16px}
.plessons details p{padding:0 14px 12px;font-size:15.5px}
.pmore{margin-top:auto!important}
.pmore a{display:inline-flex;align-items:center;min-height:44px;font-weight:600}
.tablewrap{overflow-x:auto;margin-top:18px;border:1px solid var(--line);border-radius:20px;background:var(--card)}
.ptable{width:100%;border-collapse:collapse;font-size:16px}
.ptable th,.ptable td{text-align:left;padding:14px 18px;border-bottom:1px solid var(--line);vertical-align:middle}
.ptable tr:last-child td{border-bottom:0}
.ptable th{font-size:14px;color:var(--soft);font-weight:700}
.sr{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
#portalTitle:focus{outline:none}
@media(max-width:640px){.ptable thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.ptable tr{display:grid;gap:6px;padding:14px 16px;border-bottom:1px solid var(--line)}.ptable td{padding:0;border:0}.ptable tr:last-child{border-bottom:0}}
</style>'''

def portal():
    es = dict(pTitle='La Maloka', pSub='Materiales del curso, material descargable, círculos y anuncios',
              pIntro='Este espacio es solo para Almas viajeras inscritas. Entra con la contraseña que te dio tu guía.',
              pJump='Secciones de La Maloka',
              jAnn='Anuncios', jCirc='Círculos', jCourse='Curso', jHand='Material descargable')
    es.update(LOCK_ES)
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="pTitle">La Maloka</span></nav>
    <div class="top">
      <h1 data-i18n="pTitle">La Maloka</h1>
      <div><p class="sub" data-i18n="pSub">Course materials, handouts, circles and announcements</p>
      <p data-i18n="pIntro">This space is only for enrolled Traveling Souls. Sign in with the password your guide gave you.</p></div>
    </div>
  </div>
</header>

{lock_html()}

<div id="portal" hidden>
  <section class="band" aria-labelledby="portalTitle">
    <div class="wrap">
      <h2 id="portalTitle" tabindex="-1" class="sr" data-i18n="pTitle">La Maloka</h2>
      <div class="pbar"><p class="who" data-i18n="signedIn">You are signed in as a student.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div>
      <nav class="jump" aria-label="Portal sections" data-i18n-aria="pJump"><a href="#announcements" data-i18n="jAnn">Announcements</a><a href="#circles" data-i18n="jCirc">Circles</a><a href="#course" data-i18n="jCourse">Course</a><a href="#handouts" data-i18n="jHand">Handouts</a></nav>
    </div>
  </section>
  <div id="portalBody"></div>
</div>'''
    search = ('La Maloka, the password-protected student space of the Conscientia website: a sign-in card, and after signing in, announcements, a circle schedule with call links, course modules and downloadable handouts, in English and Spanish.')
    out = page('portal', ('La Maloka', 'La Maloka'), 'La Maloka, the Conscientia space for enrolled students.', body, es, search)
    jump_css = RES_CSS  # same section buttons as the Resources page
    out = out.replace('</head>', jump_css + '\n' + PORTAL_CSS + '\n</head>', 1)
    return out.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>', 1)

open('portal.html', 'w', encoding='utf-8').write(portal())
print('written portal')
if os.path.exists(DZ_SRC + 'dieta-del-perdon.txt'):
    open('dieta-del-perdon.html', 'w', encoding='utf-8').write(dieta())
else:
    print('dieta skipped: portal-content/dieta/ is not here')

# ---------- Preparación física, mental y espiritual: protected reading page (portal-content/psilocibina/, encrypted by tools/portal.py) ----------
PS_SRC = 'portal-content/psilocibina/'
PSS = 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
PSI = {
 'intro': f'<path d="M24 42V22M24 22c0-8 5-13 13-14 0 9-5 14-13 14zM24 28c0-7-4-11-11-12 0 8 4 12 11 12z" {PSS}/>',
 'food': f'<path d="M24 14c-3-4-9-4-12 0-4 5-2 16 4 22 3 3 6 3 8 1 2 2 5 2 8-1 6-6 8-17 4-22-3-4-9-4-12 0z" {PSS}/><path d="M24 14c0-4 2-7 5-8" {PSS}/>',
 'fast': f'<path d="M14 6h20M14 42h20M16 6c0 10 16 12 16 18S16 32 16 42M32 6c0 10-16 12-16 18s16 8 16 18" {PSS}/>',
 'sleep': f'<path d="M36 30A15 15 0 1 1 22 8a12 12 0 0 0 14 22z" {PSS}/><path d="M32 8h6l-6 7h6" {PSS}/>',
 'mind': f'<path d="M24 40S8 30 8 18a8 8 0 0 1 16-2 8 8 0 0 1 16 2c0 12-16 22-16 22z" {PSS}/>',
 'subst': f'<rect x="9" y="17" width="30" height="14" rx="7" transform="rotate(-40 24 24)" {PSS}/><path d="M19 19l10 10" {PSS}/>',
 'union': f'<circle cx="18" cy="24" r="10" {PSS}/><circle cx="30" cy="24" r="10" {PSS}/>',
 'move': f'<path d="M4 40l13-20 8 11 6-8 13 17z" {PSS}/><circle cx="34" cy="11" r="4" {PSS}/>',
 'spirit': f'<path d="M24 38c-6-4-9-10-9-16 4 1 7 4 9 8 2-4 5-7 9-8 0 6-3 12-9 16z" {PSS}/><path d="M24 30c-2-6-2-13 0-20 2 7 2 14 0 20zM6 30c5-2 10-1 13 3M42 30c-5-2-10-1-13 3" {PSS}/>',
 'safe': f'<path d="M24 5l15 6v11c0 10-6 17-15 21C15 39 9 32 9 22V11z" {PSS}/><path d="M17 24l5 5 9-10" {PSS}/>',
 'integ': f'<path d="M10 8h22l6 6v26H10z" {PSS}/><path d="M16 20h16M16 27h16M16 34h9" {PSS}/>',
 'final': f'<circle cx="24" cy="24" r="7" {PSS}/><path d="M24 5v6M24 37v6M5 24h6M37 24h6M10.5 10.5l4 4M33.5 33.5l4 4M37.5 10.5l-4 4M14.5 33.5l-4 4" {PSS}/>',
 'law': f'<path d="M24 6v34M14 40h20M10 12h28M10 12l-6 14a6 6 0 0 0 12 0zM38 12l-6 14a6 6 0 0 0 12 0z" {PSS}/>',
 'alert': f'<path d="M24 6L4 40h40z" {PSS}/><path d="M24 19v10M24 34v.5" {PSS}/>',
 'q': f'<circle cx="24" cy="24" r="18" {PSS}/><path d="M18.5 19a5.5 5.5 0 1 1 7.5 5c-1.4.6-2 1.5-2 3v1M24 34v.5" {PSS}/>',
 'moon': f'<path d="M34 30A13 13 0 1 1 22 10a10 10 0 0 0 12 20z" {PSS}/><path d="M37 9v6M34 12h6" {PSS}/>',
 'sun': f'<circle cx="24" cy="24" r="8" {PSS}/><path d="M24 6v5M24 37v5M6 24h5M37 24h5M11.3 11.3l3.5 3.5M33.2 33.2l3.5 3.5M36.7 11.3l-3.5 3.5M14.8 33.2l-3.5 3.5" {PSS}/>',
 'dot': '<path d="M24 6c1 10 5 14 15 15-10 1-14 5-15 15-1-10-5-14-15-15 10-1 14-5 15-15z" fill="currentColor"/>',
}
PS_LINKS = {
    '* Escuchar música tranquila.': 'recursos.html#music',
    '* Meditar unos minutos al día.': 'practicas.html#conciencia',
    '* Meditar.': 'practicas.html#conciencia',
    '* Practicar ejercicios de respiración tranquila.': 'practicas.html#conciencia',
    '* Realizar una oración o afirmación personal.': 'dieta-del-perdon.html',
}
PS_ORDER = ['food', 'fast', 'sleep', 'mind', 'subst', 'union', 'move', 'spirit', 'safe', 'integ', 'final']


AGR = 'https://www.youtube.com/watch?v=uhT9Vdk-bm4&amp;list=OLAK5uy_ltuLvFZPo40dJzYhumCJsuooD9UszzjZU&amp;index=12'


def psilo():
    es_l = open(PS_SRC + 'psilocibina.txt', encoding='utf-8').read().split('\n')
    en_l = open(PS_SRC + 'psilocibina.en.txt', encoding='utf-8').read().split('\n')
    assert len(es_l) == len(en_l)
    pes = {}
    def T(tag, i, cls='', extra='', strip=0):
        k = f'ps{len(pes)}'
        pes[k] = es_l[i].strip()[strip:]
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c}{extra} data-i18n="{k}">{E(en_l[i].strip()[strip:])}</{tag}>'
    ico = lambda k, cls='': f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">{PSI[k]}</svg>'
    idx = [i for i, l in enumerate(es_l) if l.strip()]
    sec_re = re.compile(r'^(\d+)\. ')
    g_es = open(PS_SRC + 'gratitud.txt', encoding='utf-8').read().strip().split('\n')
    g_en = open(PS_SRC + 'gratitud.en.txt', encoding='utf-8').read().strip().split('\n')
    g0 = len(es_l)
    es_l = es_l + g_es
    en_l = en_l + g_en
    starts = [i for i in idx if sec_re.match(es_l[i])]
    notice = next(i for i in idx if es_l[i].startswith('AVISO'))
    intro = [i for i in idx if 2 < i < starts[0]]
    secs = []
    for n, s in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else notice
        secs.append((s, [i for i in idx if s < i < end]))
    ids = [f'ps-{n + 1}' for n in range(len(secs))]

    def block(lines, sec_key):
        out, j = '', 0
        while j < len(lines):
            i = lines[j]
            l = es_l[i].strip()
            if l.startswith('* '):
                items = []
                while j < len(lines) and es_l[lines[j]].strip().startswith('* '):
                    items.append(lines[j]); j += 1
                q = all(es_l[x].strip().endswith('?') for x in items)
                warn = sec_key == 'safe'
                icon = 'q' if q else ('alert' if warn else 'dot')
                cls = 'ps-list' + (' ps-q' if q else '') + (' ps-warnl' if warn else '')
                lis = ''
                for x in items:
                    if es_l[x].strip() == '* Practicar la gratitud.':
                        quote = ''.join(T('p', g0 + q) for q in range(len(g_es) - 1))
                        lis += (f'<li class="ps-grat"><div class="ps-gh"><span class="ps-li">{ico(icon)}</span>{T("span", x, strip=2)}</div>'
                                f'<figure class="ps-quote"><blockquote>{quote}</blockquote><figcaption>{E(g_es[-1])} <span aria-hidden="true">·</span> <a class="ps-yt" href="{AGR}" target="_blank" rel="noopener"><span lang="es">Agradezco</span><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5v14l11-7z" fill="currentColor"/></svg><span class="sr" data-i18n="ytNew">(YouTube, opens in a new tab)</span></a></figcaption></figure></li>')
                    elif es_l[x].strip() in PS_LINKS:
                        lk = T('a', x, 'ps-lk', extra=f' href="{PS_LINKS[es_l[x].strip()]}"', strip=2)
                        lis += f'<li><span class="ps-li">{ico(icon)}</span><span>{lk} <span class="ps-arr" aria-hidden="true">→</span></span></li>'
                    else:
                        lis += f'<li><span class="ps-li">{ico(icon)}</span>{T("span", x, strip=2)}</li>'
                out += f'<ul class="{cls}">{lis}</ul>'
                continue
            if l == 'Un día antes de la experiencia:':
                cards = ''
                for ic, cls in (('moon', 'ps-dbefore'), ('sun', 'ps-dday')):
                    h3 = T("h3", lines[j], "ps-dh").replace(':</h3>', '</h3>')
                    pes[f'ps{len(pes) - 1}'] = pes[f'ps{len(pes) - 1}'].rstrip(':')
                    cards += f'<li class="{cls}"><span class="ps-dic">{ico(ic)}</span>{h3}{T("p", lines[j + 1])}</li>'
                    j += 2
                out += f'<ol class="ps-days">{cards}</ol>'
                continue
            if l.endswith(':') and j + 1 < len(lines) and es_l[lines[j + 1]].strip().startswith('* '):
                out += T('p', i, 'ps-label')
            elif l.startswith('Importante:'):
                out += f'<div class="ps-note">{ico("alert", "ps-nic")}{T("p", i)}</div>'
            elif l == 'Consideraciones de salud mental':
                body = []
                j += 1
                while j < len(lines):
                    body.append(lines[j]); j += 1
                out += (f'<aside class="ps-care" aria-labelledby="ps-care-h"><span class="ps-careic">{ico("safe")}</span><div>{T("h3", i, extra=" id=\"ps-care-h\"")}'
                        + ''.join(T('p', x) for x in body) + '</div></aside>')
                continue
            elif l.startswith('Una persona que presente convulsiones'):
                out += f'<div class="ps-emerg" role="note">{ico("alert", "ps-eic")}{T("p", i)}</div>'
            else:
                first = not out
                out += T('p', i, 'ps-lead' if first else '')
            j += 1
        return out

    jump = ''.join(f'<li><a href="#{ids[n]}"><span class="ps-jn">{n + 1}</span><span class="ps-jic">{ico(PS_ORDER[n])}</span>{T("span", s, "ps-jt", strip=len(sec_re.match(es_l[s]).group(0)))}</a></li>' for n, (s, _) in enumerate(secs))
    pes_jump = dict(pes)
    out = (f'<section class="band ps-intro"><div class="wrap"><div class="ps-introw"><div>{T("p", 1, "ps-kicker")}{T("h2", 2)}'
           + ''.join(T('p', i, 'ps-lead' if n == 0 else '') for n, i in enumerate(intro[:-1])) + '</div>'
           + f'<div class="ps-keyc">{ico("intro", "ps-keyic")}{T("p", intro[-1])}</div></div>'
           + f'<nav class="ps-map" aria-label="In this guide" data-i18n-aria="psMap"><p class="ps-maph" data-i18n="psMap">In this guide</p><ol>{jump}</ol></nav></div></section>')
    pes['psDzK'] = 'Práctica complementaria'
    pes['psDzH'] = 'La Dieta del Perdón'
    pes['psDzP'] = 'Siete días de afirmaciones escritas para soltar el pasado y llegar a tu ceremonia con el corazón ligero.'
    pes['psDzL'] = 'Leer La Dieta del Perdón'
    dz_card = ('<a class="ps-dz" href="dieta-del-perdon.html"><span class="ps-dzic">' + ico('integ') + '</span><span class="ps-dzt">'
               '<span class="ps-dzk" data-i18n="psDzK">A companion practice</span><span class="ps-dzh" lang="es" data-i18n="psDzH">La Dieta del Perdón</span>'
               '<span class="ps-dzp" data-i18n="psDzP">Seven days of written affirmations to let go of the past and arrive at your ceremony with a light heart.</span></span>'
               '<span class="ps-dzgo"><span data-i18n="psDzL">Read La Dieta del Perdón</span> <span aria-hidden="true">→</span></span></a>')
    for n, (s, lines) in enumerate(secs[:-1]):
        key = PS_ORDER[n]
        num = sec_re.match(es_l[s]).group(1)
        out += (f'<section class="band ps-sec ps-{key}" id="{ids[n]}" aria-labelledby="{ids[n]}-h"><div class="wrap"><div class="ps-grid">'
                f'<div class="ps-side"><span class="ps-num" aria-hidden="true">{num}</span><span class="ps-big">{ico(key)}</span></div>'
                f'<div class="ps-main">{T("h2", s, extra=f" id=\"{ids[n]}-h\"", strip=len(num) + 2)}{block(lines, key)}{dz_card if key == "spirit" else ""}</div></div></div></section>')
    s, lines = secs[-1]
    out += (f'<section class="ps-end" id="{ids[-1]}" aria-labelledby="{ids[-1]}-h"><div class="wrap"><svg class="dz-emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>'
            f'{T("h2", s, extra=f" id=\"{ids[-1]}-h\"", strip=4)}' + ''.join(T('p', i, 'closing' if n == len(lines) - 1 else '') for n, i in enumerate(lines)) + '</div></section>')
    nl = [i for i in idx if i > notice]
    out += (f'<section class="band ps-legal" aria-labelledby="ps-legal-h"><div class="wrap"><div class="ps-legalc"><span class="ps-legalic">{ico("law")}</span><div>'
            f'{T("h2", notice, extra=" id=\"ps-legal-h\"")}' + ''.join(T('p', i) for i in nl) + '</div></div><p class="dz-backw"><a class="btn dz-back" href="recursos.html#handouts"><span aria-hidden="true">←</span> <span data-i18n="dBack">Back to Resources</span></a></p></div></section>')
    secret = f'<div class="psg">{out}</div>'
    secret = re.sub(r'href="([a-z0-9-]+)\.html', r'href="\1', secret)
    os.makedirs('portal-content/pages', exist_ok=True)
    open('portal-content/pages/psilocibina.html', 'w', encoding='utf-8').write(secret)
    pes['psMap'] = 'En esta guía'
    pes['dBack'] = 'Volver a Recursos'
    pes['ytNew'] = '(YouTube, se abre en una pestaña nueva)'
    json.dump(pes, open('portal-content/pages/psilocibina-es.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    es = dict(LOCK_ES)
    es.update(resH='Recursos', psH='Preparación Física, Mental y Espiritual', psSub='Una guía sobre los Niños Santos para Almas viajeras',
              psLock='Esta guía es solo para las Almas viajeras de La Maloka. Entra con tu contraseña para leerla.', dBack='Volver a Recursos',
              psPdf='Descargar el PDF (en La Maloka)', psDz='Lee también: La Dieta del Perdón')
    es.update(vidPause='Pausar video', vidPlay='Reproducir video')
    lock_svg = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
    body = f"""
<header class="fhero dz-fhero ps-fhero" id="top" aria-labelledby="psHd">
  <video id="sceneVid" muted loop playsinline preload="metadata" poster="assets/video/avocado.jpg" aria-hidden="true" tabindex="-1"><source src="assets/video/avocado.mp4" type="video/mp4"></video>
  <svg class="emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>
  <button type="button" class="vidbtn" id="vidBtn" hidden><svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg><svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg><span data-i18n="vidPause">Pause video</span></button>
  <div class="in">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><a href="recursos.html#handouts"><span data-i18n="resH">Resources</span></a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="psH">Physical, Mental and Spiritual Preparation</span></nav>
    <h1 id="psHd" data-i18n="psH">Physical, Mental and Spiritual Preparation</h1>
    <p class="lede" data-i18n="psSub">A guide on Niños Santos for Traveling Souls</p>
    <div class="dact"><a class="btn" href="portal.html#handouts">{lock_svg}<span data-i18n="psPdf">Download the PDF (in La Maloka)</span></a><a class="btn ghost" href="dieta-del-perdon.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5c3-1 5.5-.6 8 1.2 2.5-1.8 5-2.2 8-1.2V19c-3-1-5.5-.6-8 1.2-2.5-1.8-5-2.2-8-1.2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 6.7v13.5" fill="none" stroke="currentColor" stroke-width="2"/></svg><span data-i18n="psDz">Also read: La Dieta del Perdón</span></a></div>
  </div>
</header>
<div class="dz-lockwrap"><p class="dz-locknote" data-i18n="psLock">This guide is only for La Maloka’s Traveling Souls. Sign in with your password to read it.</p></div>
{lock_html()}
<div id="portal" data-box="psilocibina.json" hidden>
  <div class="wrap dz-pbarw"><h2 id="portalTitle" tabindex="-1" class="sr" data-i18n="psH">Physical, Mental and Spiritual Preparation</h2><div class="pbar"><p class="who" data-i18n="signedIn">You are signed in as a student.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div></div>
  <div id="portalBody"></div>
</div>"""
    css = """<style>
.dz-fhero{min-height:min(48vh,448px);background-image:url(assets/video/avocado.jpg)}
.dz-fhero .in{padding-top:clamp(40px,5vw,64px);padding-bottom:clamp(30px,4vw,48px)}
.ps-fhero::before{background:linear-gradient(180deg,rgb(38 41 34 / .74) 0%,rgb(38 41 34 / .74) 40%,rgb(38 41 34 / .85) 70%,rgb(33 36 30 / .95) 100%),linear-gradient(90deg,rgb(38 41 34 / .4) 0%,rgb(38 41 34 / .1) 60%,transparent 100%)}
.dz-fhero h1{margin-bottom:12px}
.dz-fhero .crumbs{margin-bottom:18px}
.dz-fhero .crumbs,.dz-fhero .crumbs a,.dz-fhero .crumbs span{color:#F1EEE7}
.dz-lockwrap{padding:clamp(36px,5vw,56px) max(5vw,16px) 0;text-align:center}
.dz-locknote{max-width:52ch;margin:0 auto;font-size:18px;color:var(--soft)}
.dz-lockwrap+#lock{padding-top:24px}
.dz-pbarw{padding-top:28px}
.ps-legal .dz-backw{text-align:center;margin:28px 0 0}
.ps-legal .dz-back:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.psg p{font-size:18px;line-height:1.7;margin:0 0 12px}
.psg h2{font-size:clamp(28px,3.4vw,42px);margin:0 0 14px}
.ps-kicker{font:600 13px/1.3 "DM Sans",sans-serif!important;letter-spacing:.12em;text-transform:uppercase;color:var(--moss)!important;margin-bottom:10px!important}
.ps-lead{font:400 clamp(20px,2.1vw,25px)/1.5 Outfit,sans-serif!important;color:var(--ink)}
.ps-introw{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,.8fr);gap:28px 56px;align-items:center}
.ps-introw p{color:var(--soft)}
.ps-introw .ps-lead{color:var(--ink)}
.ps-keyc{background:var(--moss);color:var(--onmoss);border-radius:36px 36px 36px 12px;padding:clamp(24px,3vw,34px);box-shadow:var(--shadow-md)}
.ps-keyc p{margin:0!important;color:var(--onmoss)!important;font:italic 400 clamp(19px,2vw,22px)/1.55 Georgia,"DejaVu Serif",serif!important}
.ps-keyic{display:block;width:44px;height:44px;margin-bottom:14px;color:#C9CDB0}
.ps-map{margin-top:clamp(36px,5vw,56px)}
.ps-maph{font:600 13px/1.3 "DM Sans",sans-serif!important;letter-spacing:.12em;text-transform:uppercase;color:var(--soft);margin-bottom:14px!important}
.ps-map ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:12px}
.ps-map a{position:relative;display:flex;align-items:center;gap:12px;min-height:64px;padding:12px 16px 12px 12px;border-radius:22px;background:var(--card);color:var(--ink);text-decoration:none;box-shadow:var(--shadow-sm);font-weight:500;font-size:15.5px;line-height:1.3}
.ps-map a:hover{background:#FFF}
.ps-map a:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.ps-jic{flex:none;display:grid;place-items:center;width:42px;height:42px;border-radius:50%;background:var(--sage);color:var(--moss)}
.ps-jic svg{width:22px;height:22px}
.ps-jn{position:absolute;top:6px;left:42px;display:grid;place-items:center;min-width:20px;height:20px;padding:0 5px;border-radius:999px;background:#393D35;color:#FAF8F3;font:600 11px/1 "DM Sans",sans-serif}
.ps-sec{scroll-margin-top:90px}
.ps-sec:nth-of-type(odd){background:var(--sage)}
.ps-sec:nth-of-type(odd) .ps-list li,.ps-sec:nth-of-type(odd) .ps-note{background:var(--card)}
.ps-grid{display:grid;grid-template-columns:auto minmax(0,1fr);gap:clamp(18px,4vw,48px);align-items:start}
.ps-side{position:sticky;top:110px;display:grid;justify-items:center;gap:8px}
.ps-num{font:600 clamp(40px,5vw,64px)/1 Outfit,sans-serif;color:var(--moss)}
.ps-big{display:grid;place-items:center;width:clamp(64px,8vw,88px);aspect-ratio:1;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.ps-big svg{width:50%;height:50%}
.ps-main>p{max-width:66ch;color:var(--soft)}
.ps-main>p.ps-lead{color:var(--ink)}
.ps-label{font-weight:700;color:var(--ink)!important;margin-top:22px!important}
.ps-list{list-style:none;margin:6px 0 22px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px}
.ps-list li{display:flex;gap:12px;align-items:flex-start;background:var(--card);border-radius:22px 22px 22px 8px;padding:16px 18px;box-shadow:var(--shadow-sm);font-size:16.5px;line-height:1.5}
.ps-list li>span+span{flex:1;min-width:0}
.ps-li{flex:none;display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--sage);color:var(--moss)}
.ps-li svg{width:15px;height:15px}
.ps-q .ps-li svg,.ps-warnl .ps-li svg{width:19px;height:19px}
.ps-q li{font:italic 400 17px/1.5 Georgia,"DejaVu Serif",serif}
.ps-warnl .ps-li{background:#393D35;color:#FAF8F3}
.ps-days{list-style:none;margin:10px 0 22px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:14px}
.ps-days li{border-radius:32px 32px 32px 10px;padding:24px 24px 22px;box-shadow:var(--shadow-md)}
.ps-dbefore{background:#393D35;color:#E6E2D9}
.ps-sec .ps-dday{background:var(--card);color:var(--ink)}
.ps-days h3{font-size:21px;margin:12px 0 8px}
.ps-dbefore h3{color:#FAF8F3}
.ps-dbefore .t2{color:#C9CDB0}
.ps-days p{margin:0!important;font-size:17px!important;line-height:1.6}
.ps-dbefore p{color:#E6E2D9!important}
.ps-dday p{color:var(--ink)!important}
.ps-dic{display:grid;place-items:center;width:52px;height:52px;border-radius:50%}
.ps-dic svg{width:28px;height:28px}
.ps-dbefore .ps-dic{background:rgb(250 248 243 / .12);color:#C9CDB0}
.ps-dday .ps-dic{background:#E9EAE0;color:var(--moss)}
.ps-dz{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 18px;align-items:center;margin:26px 0 4px;max-width:720px;background:#393D35;color:#E6E2D9;border-radius:32px 32px 32px 10px;padding:clamp(20px,3vw,28px);text-decoration:none;box-shadow:var(--shadow-md)}
.ps-dz:hover .ps-dzgo{background:#E6E2D9}
.ps-dz:focus-visible{outline:3px solid #393D35;outline-offset:4px}
.ps-dzic{display:grid;place-items:center;width:56px;height:56px;border-radius:50%;background:rgb(250 248 243 / .12);color:#C9CDB0}
.ps-dzic svg{width:28px;height:28px}
.ps-dzk{display:block;font:600 12.5px/1.3 "DM Sans",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#C9CDB0}
.ps-dzh{display:block;font:600 clamp(21px,2.3vw,25px)/1.25 Outfit,sans-serif;color:#FAF8F3;margin:4px 0 6px}
.ps-dzp{display:block;font-size:16.5px;line-height:1.55;color:#E6E2D9}
.ps-dzgo{grid-column:2;justify-self:start;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 18px;border-radius:999px;background:#FAF8F3;color:#393D35;font-weight:600;font-size:15px;margin-top:6px}
.ps-fhero .dact .btn.ghost{background:transparent;color:#FAF8F3;box-shadow:inset 0 0 0 2px rgb(250 248 243 / .85);border-color:transparent}
@media(max-width:520px){.ps-dz{grid-template-columns:minmax(0,1fr)}.ps-dzgo{grid-column:1}}
.ps-list li.ps-grat{grid-column:1/-1;display:block;background:#393D35;color:#E6E2D9;border-radius:32px 32px 32px 10px;padding:clamp(20px,3vw,30px);box-shadow:var(--shadow-md)}
.ps-sec .ps-list li.ps-grat{background:#393D35}
.ps-gh{display:flex;gap:12px;align-items:center;font-weight:600;font-size:17.5px;color:#FAF8F3}
.ps-grat .ps-li{background:rgb(250 248 243 / .14);color:#C9CDB0}
.ps-quote{margin:16px 0 0;padding:0 0 0 20px;border-left:3px solid #C9CDB0}
.ps-quote blockquote{margin:0}
.ps-quote blockquote::before{content:"«"/"";display:block;font:400 64px/.6 Georgia,"DejaVu Serif",serif;color:#C9CDB0;margin:14px 0 6px}
.ps-quote blockquote p:last-child::after{content:" »"/"";color:#C9CDB0;font-style:normal}
.ps-quote p{font:italic 400 clamp(17px,1.8vw,19px)/1.65 Georgia,"DejaVu Serif",serif!important;color:#E6E2D9!important;margin:0 0 12px!important;max-width:none!important}
.ps-quote figcaption{font-weight:600;font-size:15.5px;color:#FAF8F3}
.ps-yt{display:inline-flex;align-items:center;gap:6px;color:#FAF8F3;text-decoration:underline;text-underline-offset:3px;min-height:44px;padding:0 4px}
.ps-yt svg{width:16px;height:16px;flex:none}
.ps-yt:hover{color:#C9CDB0}
.ps-yt:focus-visible{outline:2px solid #FAF8F3;outline-offset:2px;border-radius:6px}
.ps-lk{color:var(--ink);font-weight:600;text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:4px}
.ps-lk:hover{color:var(--moss)}
.ps-lk:focus-visible{outline:3px solid var(--moss);outline-offset:3px;border-radius:4px}
.ps-arr{color:var(--moss);font-weight:600}
.ps-note{display:flex;gap:14px;align-items:flex-start;background:var(--sage);border-left:5px solid var(--moss);border-radius:8px 24px 24px 8px;padding:18px 20px;margin:8px 0 14px;max-width:66ch}
.ps-note p{margin:0!important;color:var(--ink)!important}
.ps-nic{flex:none;width:26px;height:26px;color:var(--moss)}
.ps-care{display:grid;grid-template-columns:auto minmax(0,1fr);gap:18px;align-items:start;background:#393D35;color:#E6E2D9;border-radius:36px 36px 36px 12px;padding:clamp(22px,3vw,32px);margin:18px 0 6px;box-shadow:var(--shadow-md)}
.ps-care h3{color:#FAF8F3;font-size:22px;margin:4px 0 10px}
.ps-care .t2{color:#C9CDB0}
.ps-care p{color:#E6E2D9!important;font-size:17px!important}
.ps-careic{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;background:rgb(250 248 243 / .12);color:#C9CDB0}
.ps-careic svg{width:28px;height:28px}
.ps-emerg{display:flex;gap:16px;align-items:flex-start;background:#393D35;color:#FAF8F3;border-radius:24px;padding:20px 22px;margin:8px 0 16px;box-shadow:var(--shadow-md)}
.ps-emerg p{margin:0!important;color:#FAF8F3!important;font-weight:500}
.ps-eic{flex:none;width:30px;height:30px;color:#E9C9A0}
.ps-end{background:#393D35;color:#E6E2D9;text-align:center;padding:clamp(64px,9vw,120px) max(5vw,16px) clamp(40px,6vw,64px)}
.ps-end .wrap{max-width:760px}
.ps-end h2{color:#FAF8F3}
.ps-end .t2{color:#C9CDB0}
.ps-end p{color:#E6E2D9!important}
.ps-end p.closing{font:italic 400 clamp(24px,3vw,34px)/1.4 Georgia,"DejaVu Serif",serif!important;color:#FAF8F3!important;margin:30px 0 0}
.ps-end .dz-emb{width:96px;height:96px;color:#C9CDB0;margin:0 auto 18px;display:block}
.ps-legal{background:var(--deep)}
.ps-legalc{display:grid;grid-template-columns:auto minmax(0,1fr);gap:20px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:28px;padding:clamp(22px,3vw,34px)}
.ps-legalc h2{font-size:clamp(20px,2.2vw,24px)!important;letter-spacing:.02em}
.ps-legalc p{font-size:15.5px!important;color:var(--soft)}
.ps-legalic{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;background:var(--sage);color:var(--moss)}
.ps-legalic svg{width:28px;height:28px}
@media(max-width:900px){.ps-introw{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.ps-grid{grid-template-columns:minmax(0,1fr);gap:14px}.ps-side{position:static;grid-auto-flow:column;justify-content:start;align-items:center;gap:14px}.ps-care,.ps-legalc{grid-template-columns:minmax(0,1fr)}}
@media print{.topbar,body>nav,footer,.dact,.crumbs,.ps-map,.dz-backw,.pbar{display:none!important}.ps-end,.ps-care,.ps-emerg,.ps-keyc{background:none!important;color:#000!important}.psg *{color:#000!important;box-shadow:none!important}}
</style>"""
    search = 'Physical, mental and spiritual preparation: an information guide on Niños Santos (psilocybin mushrooms) for La Maloka’s Traveling Souls (password protected).'
    out_html = page('preparacion-psilocibina', ('Physical, Mental and Spiritual Preparation', 'Preparación Física, Mental y Espiritual'), 'A guide on Niños Santos for Traveling Souls.', body, es, search)
    out_html = out_html.replace('</body>', HERO_VID_JS + '\n</body>', 1)
    out_html = out_html.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>', 1)
    return out_html.replace('</head>', PORTAL_CSS + '\n' + css + '\n</head>', 1)


if os.path.exists(PS_SRC + 'psilocibina.txt'):
    open('preparacion-psilocibina.html', 'w', encoding='utf-8').write(psilo())
else:
    print('psilocibina skipped: portal-content/psilocibina/ is not here')

# ---------- Baño de limpieza ancestral: protected reading page (portal-content/bano/, encrypted by tools/portal.py) ----------
BN_SRC = 'portal-content/bano/'
BS = 'fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
BNI = {
 'soda': f'<path d="M19 6h10M21 6v13L11 37a3.5 3.5 0 0 0 3 5h20a3.5 3.5 0 0 0 3-5L27 19V6" {BS}/><path d="M15 31h18" {BS}/>',
 'sun': f'<circle cx="24" cy="24" r="8" {BS}/><path d="M24 5v5M24 38v5M5 24h5M38 24h5M10.6 10.6l3.5 3.5M33.9 33.9l3.5 3.5M10.6 37.4l3.5-3.5M33.9 14.1l3.5-3.5" {BS}/>',
 'skin': f'<path d="M24 42c-7 0-12-5-12-11 0-8 8-11 7-19 6 3 9 8 8 13 2-1 3-3 3-5 4 3 6 7 6 11 0 6-5 11-12 11z" {BS}/>',
 'preg': f'<circle cx="22" cy="9.5" r="4" {BS}/><path d="M20 15c-3 2-4 6-4 10l2 3v14M24 15c2 2 2 5 2 7 5 1 8 4 8 8 0 3-3 5-6 5h-4v7" {BS}/>',
 'clean': f'<circle cx="17" cy="28" r="9" {BS}/><circle cx="32" cy="17" r="6" {BS}/><circle cx="34" cy="34" r="4" {BS}/><path d="M13 25a4 4 0 0 1 4-3" {BS}/>',
 'bitter': f'<path d="M10 38C10 20 22 9 40 8c0 18-11 30-29 30z" {BS}/><path d="M10 38l17-17M19 29h-6M24 24v-6" {BS}/>',
 'sweet': f'<circle cx="24" cy="21" r="4.5" {BS}/><path d="M24 16.5c-2-6 4-9 4-9s5 4 0 9M28.5 21c6-2 9 4 9 4s-4 5-9 0M24 25.5c2 6-4 9-4 9M19.5 21c-6 2-9-4-9-4s4-5 9 0M24 30v12M24 38c-4 0-7-2-8-5" {BS}/>',
 'ready': f'<path d="M18 22h12v20H18z" {BS}/><path d="M24 22v-4M24 7c3 3 4 5 4 7a4 4 0 0 1-8 0c0-2 1-4 4-7z" {BS}/>',
 'open': f'<path d="M18 22h12v20H18z" {BS}/><path d="M24 22v-4M24 7c3 3 4 5 4 7a4 4 0 0 1-8 0c0-2 1-4 4-7z" {BS}/>',
 'close': f'<path d="M17 8l-9 6 4 7 4-2v21h16V19l4 2 4-7-9-6c-1 3-4 5-7 5s-6-2-7-5z" {BS}/>',
 'down': f'<path d="M24 8v30M14 29l10 10 10-10" {BS}/>',
 'up': f'<path d="M24 40V10M14 19l10-10 10 10" {BS}/>',
 'drop': f'<path d="M24 6c6 8 11 14 11 21a11 11 0 0 1-22 0c0-7 5-13 11-21z" {BS}/><path d="M18.5 28a5.5 5.5 0 0 0 5.5 5.5" {BS}/>',
 'bucket': f'<path d="M10 16h28l-3.5 25a2 2 0 0 1-2 1.7h-17a2 2 0 0 1-2-1.7z" {BS}/><path d="M12 16c0-7 5.4-11 12-11s12 4 12 11M13 26c4 2 8 2 11 0s7-2 11 0" {BS}/>',
 'strip': f'<path d="M24 42V10" {BS}/><path d="M24 18c-6 0-9-4-9-9 6 0 9 4 9 9zM24 26c6 0 9-4 9-9-6 0-9 4-9 9z" {BS}/><path d="M31 33l7 7M38 33l-7 7" {BS}/>',
 'water': f'<path d="M6 20c3 0 4.5-3 9-3s6 3 9 3 4.5-3 9-3 6 3 9 3M6 30c3 0 4.5-3 9-3s6 3 9 3 4.5-3 9-3 6 3 9 3M6 40c3 0 4.5-3 9-3s6 3 9 3 4.5-3 9-3 6 3 9 3" {BS}/>',
 'moon': f'<path d="M34 31A13 13 0 1 1 21 11a10 10 0 0 0 13 20z" {BS}/>',
 'noperf': f'<path d="M18 17h12v4c4 2 6 6 6 10v8a3 3 0 0 1-3 3H15a3 3 0 0 1-3-3v-8c0-4 2-8 6-10zM20 17v-5h8v5M31 10h5" {BS}/><path d="M7 7l34 34" {BS}/>',
 'organic': f'<path d="M24 42V24M24 30c-7 0-11-4-11-11 7 0 11 4 11 11zM24 26c0-6 4-10 10-10 0 6-4 10-10 10z" {BS}/>',
 'days': f'<rect x="7" y="10" width="34" height="31" rx="5" {BS}/><path d="M7 19h34M16 6v8M32 6v8" {BS}/>',
 'cup': f'<path d="M9 18h26v10a12 12 0 0 1-24 0zM35 21h2a5 5 0 0 1 0 10h-3M8 44h30" {BS}/><path d="M18 13c0-3 3-3 3-6M26 13c0-3 3-3 3-6" {BS}/>',
 'sugar': f'<path d="M10 18l14-8 14 8v14l-14 8-14-8z" {BS}/><path d="M7 7l34 34" {BS}/>',
 'sunmoon': f'<circle cx="16" cy="18" r="6" {BS}/><path d="M16 5v3M16 28v3M3 18h3M26 18h3" {BS}/><path d="M42 33a9 9 0 1 1-9-12 7 7 0 0 0 9 12z" {BS}/>',
 'basil': f'<path d="M24 44V20" {BS}/><path d="M24 26c-8 0-13-5-13-13 8 0 13 5 13 13zM24 22c0-8 5-14 13-14 0 8-5 14-13 14z" {BS}/>',
 'pill': f'<rect x="6" y="17" width="36" height="14" rx="7" transform="rotate(-35 24 24)" {BS}/><path d="M19 16l10 16" {BS}/>',
 'pray': f'<path d="M24 8c-3 4-5 9-5 15v9l-7 6 4 4 9-7M24 8c3 4 5 9 5 15v9l7 6-4 4-9-7" {BS}/>',
 'alert': f'<path d="M24 6L4 40h40z" {BS}/><path d="M24 19v10M24 34v.5" {BS}/>',
 'yt': '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
}


def bano():
    D = json.load(open(BN_SRC + 'bano.json', encoding='utf-8'))
    bes = {}
    def K(pair):
        k = f'bn{len(bes)}'
        bes[k] = pair[1]
        return k
    def T(tag, pair, cls='', extra=''):
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c}{extra} data-i18n="{K(pair)}">{E(pair[0])}</{tag}>'
    ico = lambda k, cls='': f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">{BNI[k]}</svg>'
    def TH(tag, pair, cls=''):
        c = f' class="{cls}"' if cls else ''
        for b_en, b_es in D['bold']:
            if b_en in pair[0] and b_es in pair[1]:
                e0, e1 = pair[0].split(b_en, 1)
                s0, s1 = pair[1].split(b_es, 1)
                return f'<{tag}{c}>{T("span", (e0, s0))}{T("strong", (b_en, b_es))}{T("span", (e1, s1))}</{tag}>'
        return T(tag, pair, cls)

    out = ''
    flow = ''
    for n, (ic, name, how, arrow) in enumerate(D['flow']):
        flow += (f'<li class="bn-w bn-w{n + 1}"><span class="bn-wn" aria-hidden="true">{n + 1}</span><span class="bn-wic">{ico(ic)}</span>'
                 f'{T("h3", name, "bn-wh")}<p class="bn-wp"><span class="bn-arr">{ico(arrow)}</span>{T("span", how)}</p></li>')
    out += (f'<section class="band bn-intro" aria-labelledby="bnFlowH"><div class="wrap">'
            f'{T("h2", D["flowH"], extra=" id=\"bnFlowH\"")}<ol class="bn-flow">{flow}</ol>'
            f'<div class="bn-src">{T("p", D["source"])}'
            f'<a class="bn-yt" href="{D["video"]}" target="_blank" rel="noopener">{ico("drop", "bn-yti")}{T("span", D["sourceLink"])}<svg class="bn-ext" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{BNI["yt"]}</svg><span class="sr" data-i18n="ytNew">(YouTube, opens in a new tab)</span></a></div></div></section>')

    cards = ''
    for ic, name, body, strong in D['safe']:
        st = f'<p class="bn-never">{ico("alert", "bn-nic")}{T("strong", strong)}</p>' if strong else ''
        cards += f'<li class="bn-safe"><span class="bn-sic">{ico(ic)}</span>{T("h3", name)}{T("p", body)}{st}</li>'
    out += f'<section class="band bn-safety" id="bn-seguridad" aria-labelledby="bnSafeH"><div class="wrap">{T("h2", D["safeH"], extra=" id=\"bnSafeH\"")}<ul class="bn-safes">{cards}</ul></div></section>'

    groups = ''
    for g, (ic, name, items) in enumerate(D['ing']):
        lis = ''.join(f'<li><label class="bn-chk"><input type="checkbox"><span class="bn-box" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></span>{T("span", it)}</label></li>' for it in items)
        groups += f'<div class="bn-g bn-g-{ic}" role="group" aria-labelledby="bnG{g}"><div class="bn-gh"><span class="bn-gic">{ico(ic)}</span>{T("h3", name, extra=f" id=\"bnG{g}\"")}</div><ul class="bn-list">{lis}</ul></div>'
    out += (f'<section class="band bn-ing" id="bn-ingredientes" aria-labelledby="bnIngH"><div class="wrap">{T("h2", D["ingH"], extra=" id=\"bnIngH\"")}'
            f'<p class="dz-sub">{T("span", D["ingP"])} {T("span", D["ingTip"], "bn-tip")}</p><div class="bn-groups">{groups}</div></div></section>')

    tabs, panels = '', ''
    for i, (ic, name, nums) in enumerate(D['phases']):
        pid = f'bn-fase-{i + 1}'
        tabs += (f'<button type="button" role="tab" class="dz-node" id="tab-{pid}" aria-controls="{pid}" aria-selected="false" tabindex="-1">'
                 f'<span class="dz-nic" aria-hidden="true">{ico(ic)}</span><span class="dz-nn">{i + 1}</span>{T("span", name, "dz-nl")}</button>')
        steps = ''.join(f'<li><span class="bn-sn" aria-hidden="true">{n}</span>{TH("p", D["steps"][n - 1])}</li>' for n in nums)
        panels += (f'<div class="dz-day" id="{pid}"><span class="dz-dot" aria-hidden="true">{ico(ic)}</span><div class="dz-card bn-card">'
                   f'<h3><span class="bn-ph">{ico(ic)}</span>{T("span", name, "dtitle")}</h3><ol class="bn-steps" start="{nums[0]}">{steps}</ol></div></div>')
    ph = len(D['phases'])
    out += (f'<section class="band dz-days bn-days" id="bn-pasos" aria-labelledby="bnStepsH"><div class="wrap">{T("h2", D["stepsH"], extra=" id=\"bnStepsH\"")}'
            f'<div class="dz-tl" hidden><div class="dz-rail bn-rail" role="tablist" aria-labelledby="bnStepsH"><span class="dz-track" aria-hidden="true"><span class="dz-fill"></span></span>{tabs}</div></div>'
            f'<div class="dz-timeline">{panels}</div>'
            f'<div class="dz-pn" hidden><button type="button" class="btn ghost dz-prev"><span aria-hidden="true">←</span> <span data-i18n="bnPrev">Previous</span></button>'
            f'<p class="dz-count" aria-live="polite"><b class="dz-cn">1</b> / {ph}</p>'
            f'<button type="button" class="btn dz-next"><span data-i18n="bnNext">Next</span> <span aria-hidden="true">→</span></button></div></div></section>')

    out += (f'<section class="dz-end bn-end" aria-labelledby="bnEndH"><div class="wrap"><svg class="dz-emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>'
            f'{T("h2", D["freqK"], extra=" id=\"bnEndH\"")}{T("p", D["freq"], "closing")}'
            f'<p class="dz-backw"><a class="btn dz-back" href="recursos.html#handouts"><span aria-hidden="true">←</span> <span data-i18n="dBack">Back to Resources</span></a></p></div></section>')

    jump = ''.join(f'<a href="#{h}" data-i18n="{K(p)}">{E(p[0])}</a>' for h, p in (('bn-seguridad', D['safeH']), ('bn-ingredientes', D['ingH']), ('bn-pasos', D['stepsH'])))
    secret = (f'<div class="dz-jumpbar"><div class="wrap"><nav class="jump dz-jump" aria-label="On this page" data-i18n-aria="dJump">{jump}</nav></div></div>'
              f'<div class="dieta bn">{out}</div>')
    secret = re.sub(r'href="([a-z0-9-]+)\.html', r'href="\1', secret)
    bes.update(dBack='Volver a Recursos', dJump='En esta página', bnPrev='Anterior', bnNext='Siguiente', ytNew='(YouTube, se abre en una pestaña nueva)')
    os.makedirs('portal-content/pages', exist_ok=True)
    open('portal-content/pages/bano.html', 'w', encoding='utf-8').write(secret)
    json.dump(bes, open('portal-content/pages/bano-es.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    es = dict(LOCK_ES)
    es.update(resH='Recursos', bnH=D['title'][1], bnSub='Un baño ritual en tres aguas, para Almas viajeras',
              bnLock='Este material es solo para las Almas viajeras de La Maloka. Entra con tu contraseña para leerlo.',
              bnPdf='Descargar el PDF (en La Maloka)', bnDz='Lee también: La Dieta del Perdón')
    lock_svg = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
    book = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5c3-1 5.5-.6 8 1.2 2.5-1.8 5-2.2 8-1.2V19c-3-1-5.5-.6-8 1.2-2.5-1.8-5-2.2-8-1.2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 6.7V20" stroke="currentColor" stroke-width="2"/></svg>'
    body = f"""
<header class="fhero dz-fhero bn-fhero" id="top" aria-labelledby="bnHd">
  <svg class="emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>
  <div class="in">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><a href="recursos.html#handouts"><span data-i18n="resH">Resources</span></a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="bnH">{E(D["title"][0])}</span></nav>
    <h1 id="bnHd" data-i18n="bnH">{E(D["title"][0])}</h1>
    <p class="lede" data-i18n="bnSub">A ritual bath in three waters, for Traveling Souls</p>
    <div class="dact"><a class="btn" href="portal.html#handouts">{lock_svg}<span data-i18n="bnPdf">Download the PDF (in La Maloka)</span></a><a class="btn ghost" href="dieta-del-perdon.html">{book}<span data-i18n="bnDz">Read also: La Dieta del Perdón</span></a></div>
  </div>
</header>
<div class="dz-lockwrap"><p class="dz-locknote" data-i18n="bnLock">This material is only for La Maloka’s Traveling Souls. Sign in with your password to read it.</p></div>
{lock_html()}
<div id="portal" data-box="bano.json" hidden>
  <div class="wrap dz-pbarw"><h2 id="portalTitle" tabindex="-1" class="sr" data-i18n="bnH">{E(D["title"][0])}</h2><div class="pbar"><p class="who" data-i18n="signedIn">You are signed in as a student.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div></div>
  <div id="portalBody"></div>
</div>"""
    global BN_CSS
    css = BN_CSS = """<style>
.bn-fhero{background-image:url(assets/img/dieta-prep.jpg?v=2);background-position:center 28%}
.bn-fhero::before{background:linear-gradient(180deg,rgb(38 41 34 / .7) 0%,rgb(38 41 34 / .72) 40%,rgb(38 41 34 / .85) 70%,rgb(33 36 30 / .95) 100%)}
.bn-intro{background:var(--bg)}
.bn-flow{list-style:none;margin:8px 0 clamp(30px,4vw,44px);padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;counter-reset:w}
.bn-w{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;padding:26px 18px 22px;border-radius:32px 32px 32px 10px;box-shadow:var(--shadow-md)}
.bn-w1{background:#E9EAE0;color:var(--ink)}
.bn-w2{background:#5E6252;color:#FAF8F3}
.bn-w3{background:#393D35;color:#FAF8F3}
.bn-w:not(:last-child)::after{content:"";position:absolute;right:-13px;top:50%;width:10px;height:10px;border-top:2.5px solid #777B68;border-right:2.5px solid #777B68;transform:translateY(-50%) rotate(45deg);z-index:1}
.bn-wn{position:absolute;top:12px;left:16px;font:600 15px/1 Outfit,sans-serif;opacity:.85}
.bn-wic{display:grid;place-items:center;width:64px;height:64px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:rgb(250 248 243 / .16);margin-bottom:10px}
.bn-w1 .bn-wic{background:#FAF8F3;color:var(--moss)}
.bn-wic svg{width:34px;height:34px}
.bn .bn-wh{font-size:21px;margin:0 0 6px;color:inherit}
.bn-w .t2{color:inherit;opacity:.85}
.bn-w1 .t2{color:var(--moss);opacity:1}
.bn .bn-wp{display:flex;align-items:center;gap:6px;margin:0;font-size:15.5px;font-weight:600;line-height:1.35}
.bn-arr svg{display:block;width:22px;height:22px}
.bn-introw{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:20px 48px;align-items:center}
.bn-src{display:flex;flex-wrap:wrap;align-items:center;gap:14px 28px;background:var(--card);border-radius:28px 28px 28px 10px;padding:20px 22px;box-shadow:var(--shadow-sm)}
.bn .bn-src p{flex:1 1 320px;margin:0;color:var(--soft);font-size:16px}
.bn-src .bn-yt{background:var(--sage);box-shadow:none}
.bn-yt{display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:0 20px 0 14px;border-radius:999px;background:var(--card);color:var(--ink);font-weight:600;text-decoration:none;box-shadow:var(--shadow-sm)}
.bn-yt:hover{background:#FFF}
.bn-yt:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.bn-yti{width:24px;height:24px;color:var(--moss)}
.bn-ext{width:16px;height:16px;color:var(--soft)}
.bn-freq{grid-column:auto;margin:0}
.bn .bn-fk{font:600 13px/1.3 "DM Sans",sans-serif!important;letter-spacing:.12em;text-transform:uppercase;color:#C9CDB0!important;margin:0 0 4px!important}
.bn-safety{background:#393D35;color:#E6E2D9}
.bn-safety h2{color:#FAF8F3}
.bn-safety .t2{color:#C9CDB0}
.bn-safes{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px}
.bn-safe{background:rgb(250 248 243 / .08);border:1px solid rgb(250 248 243 / .18);border-radius:28px 28px 28px 10px;padding:22px 20px 18px}
.bn-sic{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;background:#FAF8F3;color:#393D35;margin-bottom:12px}
.bn-sic svg{width:28px;height:28px}
.bn-safe h3{font-size:20px;margin:0 0 6px;color:#FAF8F3}
.bn-safe .t2{color:#C9CDB0}
.bn .bn-safe p{font-size:16px;line-height:1.6;color:#E6E2D9;margin:0 0 8px}
.bn .bn-safe .bn-never{display:flex;gap:10px;align-items:flex-start;background:#FAF8F3;color:#393D35;border-radius:16px;padding:12px 14px;margin:10px 0 0;font-size:15.5px}
.bn-nic{flex:none;width:22px;height:22px;color:#393D35}
.bn-ing{background:var(--sage)}
.bn-tip{font-weight:600;color:var(--ink)}
.bn-groups{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:16px}
.bn-g{background:var(--card);border-radius:30px 30px 30px 10px;padding:22px 18px 14px;box-shadow:var(--shadow-md)}
.bn-gh{display:flex;align-items:center;gap:12px;margin:0 0 10px}
.bn-gh h3{font-size:20px;margin:0}
.bn-gic{flex:none;display:grid;place-items:center;width:48px;height:48px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.bn-gic svg{width:26px;height:26px}
.bn-list{list-style:none;margin:0;padding:0}
.bn-list li+li{border-top:1px solid var(--line)}
.bn-chk{position:relative;display:flex;align-items:center;gap:12px;min-height:48px;padding:6px 4px;cursor:pointer;font-size:16.5px;line-height:1.4}
.bn-chk input{position:absolute;opacity:0;width:28px;height:28px;margin:0;left:4px}
.bn-box{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:9px;border:2px solid #6A6E5A;background:var(--card);color:transparent;transition:background .2s,color .2s}
.bn-box svg{width:18px;height:18px}
.bn-chk input:checked+.bn-box{background:#393D35;border-color:#393D35;color:#FAF8F3}
.bn-chk input:checked~span:last-child{text-decoration:line-through;text-decoration-thickness:1.5px;color:var(--soft)}
.bn-chk input:focus-visible+.bn-box{outline:3px solid #393D35;outline-offset:3px}
.bn-days{background:var(--bg)}
.bn-days h2{text-align:center;margin-bottom:28px!important}
.bn-rail{grid-template-columns:repeat(5,minmax(0,1fr));max-width:760px}
.bn-rail .dz-track{left:10%;right:10%}
.bn-card h3{align-items:center}
.bn-ph{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--sage);color:var(--moss)}
.bn-ph svg{width:26px;height:26px}
.bn-card .dtitle{font-size:22px}
.bn-steps{list-style:none;margin:0 0 12px;padding:0;display:grid;gap:12px}
.bn-steps li{display:grid;grid-template-columns:40px minmax(0,1fr);gap:14px;align-items:start;background:#E9EAE0;border-radius:20px;padding:14px 16px}
.bn-sn{display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:#393D35;color:#FAF8F3;font:600 17px/1 Outfit,sans-serif}
.bn .bn-steps p{margin:6px 0 0;font-size:17px;color:var(--ink)}
.bn-steps strong{background:#C9CDB0;padding:0 6px;border-radius:6px}
.bn-end{background:linear-gradient(180deg,rgb(57 61 53 / .82) 0%,rgb(57 61 53 / .86) 55%,#393D35 100%),url(assets/img/dieta-week.jpg) center 60%/cover no-repeat #393D35}
.bn-extra{background:var(--sage)}
.bn-xgrid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:20px;align-items:start}
.bn-x{border-radius:36px 36px 36px 12px;padding:clamp(22px,3vw,32px);box-shadow:var(--shadow-md)}
.bn-xa{background:var(--card)}
.bn-xb{background:#393D35;color:#E6E2D9}
.bn-xh{display:flex;align-items:center;gap:16px;margin-bottom:18px}
.bn-xic{flex:none;display:grid;place-items:center;width:60px;height:60px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.bn-xb .bn-xic{background:#FAF8F3;color:#393D35}
.bn-xic svg{width:32px;height:32px}
.bn .bn-xk{font:600 13px/1.3 "DM Sans",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--moss);margin:0 0 4px}
.bn-x h3{font-size:clamp(22px,2.4vw,27px);margin:0}
.bn-xb h3{color:#FAF8F3}
.bn-xb .t2{color:#C9CDB0}
.bn-xrow{padding:16px 0;border-top:1px solid var(--line)}
.bn .bn-xl{font-weight:700;color:var(--ink);margin:0 0 10px;font-size:16.5px}
.bn-plants{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.bn-plants li{display:inline-flex;align-items:center;gap:8px;padding:6px 16px 6px 6px;border-radius:999px;background:#E9EAE0;font-weight:600;font-size:16px}
.bn-pchip{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:#393D35;color:#FAF8F3}
.bn-pchip svg{width:19px;height:19px}
.bn .bn-xnote{margin:10px 0 0;font-size:16px;color:var(--soft);font-style:italic}
.bn-prep{list-style:none;margin:0;padding:0;display:grid;gap:10px;counter-reset:pr}
.bn-prep li{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center}
.bn-pic{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--sage);color:var(--moss)}
.bn-pic svg{width:24px;height:24px}
.bn .bn-prep p{margin:0;font-size:16.5px;color:var(--ink)}
.bn-sched{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:12px}
.bn-cnt{display:flex;flex-direction:column;justify-content:center;gap:8px;background:#393D35;color:#FAF8F3;border-radius:24px;padding:16px 18px}
.bn .bn-cnt p{margin:0;color:#FAF8F3;font:600 18px/1.35 Outfit,sans-serif}
.bn-cic svg{width:30px;height:30px;color:#C9CDB0}
.bn-two{background:#E9EAE0;border-radius:24px;padding:14px 16px}
.bn-two ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.bn-two li{display:flex;align-items:center;gap:10px;font-weight:600;font-size:15.5px}
.bn-two li>span:first-child{display:grid;place-items:center;width:36px;height:36px;border-radius:50%;flex:none}
.bn-am>span:first-child{background:#FAF8F3;color:#6A6E5A}
.bn-pm>span:first-child{background:#393D35;color:#FAF8F3}
.bn-two svg{width:22px;height:22px}
.bn .bn-last{display:flex;gap:10px;align-items:flex-start;margin:12px 0 0;font-size:16px;color:var(--soft)}
.bn-lic{flex:none;width:24px;height:24px;color:var(--moss)}
.bn-rules{display:grid;gap:12px}
.bn .bn-noperf{display:flex;align-items:center;gap:12px;margin:0;font-weight:600;font-size:16.5px;color:var(--ink)}
.bn-npic{flex:none;width:40px;height:40px;padding:6px;border-radius:50%;background:#E9EAE0;color:#393D35}
.bn-org{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.bn-org li{display:inline-flex;align-items:center;gap:6px;padding:6px 14px 6px 10px;border-radius:999px;border:1.5px solid #A5AA8C;font-size:15.5px;font-weight:500}
.bn-org svg{width:18px;height:18px;color:var(--moss)}
.bn .bn-pregw{display:flex;gap:12px;align-items:flex-start;margin:6px 0 0;background:#393D35;color:#FAF8F3;border-radius:20px;padding:14px 16px;font-size:16px}
.bn-pwic{flex:none;width:28px;height:28px;color:#FAF8F3}
.bn .bn-xlead{margin:0 0 6px;color:#FAF8F3;font:400 clamp(19px,2vw,21px)/1.5 Outfit,sans-serif}
.bn .bn-tea{margin:0 0 16px;color:#E6E2D9;font-size:16.5px}
.bn-facts{list-style:none;margin:0 0 18px;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.bn-facts li{display:flex;flex-direction:column;gap:4px;background:rgb(250 248 243 / .08);border:1px solid rgb(250 248 243 / .18);border-radius:20px;padding:14px}
.bn-fic svg{width:28px;height:28px;color:#C9CDB0}
.bn-facts b{font:600 28px/1 Outfit,sans-serif;color:#FAF8F3}
.bn-facts span[data-i18n]{font-size:15px;color:#E6E2D9;line-height:1.35}
.bn-prep2 .bn-pic{background:rgb(250 248 243 / .12);color:#C9CDB0}
.bn .bn-prep2 p{color:#FAF8F3}
.bn-pray{margin:18px 0 0;padding:0 0 0 18px;border-left:3px solid #C9CDB0}
.bn-pray figcaption{display:flex;align-items:center;gap:8px;font-weight:600;color:#FAF8F3;font-size:15.5px}
.bn-pric{width:24px;height:24px;color:#C9CDB0}
.bn-pray blockquote{margin:8px 0 0}
.bn .bn-pray p{margin:0;font:italic 400 clamp(18px,1.9vw,20px)/1.6 Georgia,"DejaVu Serif",serif;color:#E6E2D9}
.bn .bn-mag{display:flex;align-items:center;gap:12px;margin:18px 0 0;background:#FAF8F3;color:#393D35;border-radius:20px;padding:14px 16px;font-size:16px;font-weight:500}
.bn-mic{flex:none;width:30px;height:30px;color:#393D35}
@media(max-width:900px){.bn-xgrid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:480px){.bn-sched{grid-template-columns:minmax(0,1fr)}}
@media(max-width:760px){.bn-flow{grid-template-columns:minmax(0,1fr);gap:22px}.bn-w{flex-direction:row;text-align:left;flex-wrap:wrap;column-gap:14px;padding:18px 18px 18px 18px}.bn-wn{position:static;order:-1;width:100%;display:none}.bn-wic{margin:0;width:56px;height:56px}.bn-w>.bn-wh{margin:0;flex:1}.bn-wp{width:100%;margin-top:8px!important}.bn-w:not(:last-child)::after{right:auto;left:50%;top:auto;bottom:-16px;transform:translateX(-50%) rotate(135deg)}.bn-introw{grid-template-columns:minmax(0,1fr)}}
@media print{.bn-safety{background:none!important}.bn-safety *{color:#000!important}.bn-chk input{display:none}}
</style>"""
    search = 'Ancestral cleansing bath: a ritual bath in three waters (cleansing, bitter and sweet), with ingredients, steps and safety notes, for La Maloka’s Traveling Souls (password protected). Baño de limpieza ancestral, baño amargo, baño dulce, ruda, plantas.'
    out_html = page('bano-de-limpieza', (D['title'][0], D['title'][1]), 'A ritual bath in three waters for Traveling Souls.', body, es, search)
    out_html = out_html.replace('</body>', DZ_JS + '\n</body>', 1)
    out_html = out_html.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>', 1)
    return out_html.replace('</head>', PORTAL_CSS + '\n' + DZ_CSS + '\n' + css + '\n</head>', 1)


if os.path.exists(BN_SRC + 'bano.json') and 'DZ_CSS' in globals():
    open('bano-de-limpieza.html', 'w', encoding='utf-8').write(bano())
else:
    print('bano skipped: portal-content/bano/ is not here')


def plantas():
    D = json.load(open(PL_SRC + 'plantas.json', encoding='utf-8'))
    bes = {}
    def T(tag, pair, cls='', extra=''):
        k = f'pl{len(bes)}'
        bes[k] = pair[1]
        c = f' class="{cls}"' if cls else ''
        return f'<{tag}{c}{extra} data-i18n="{k}">{E(pair[0])}</{tag}>'
    ico = lambda k, cls='': f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true" focusable="false">{BNI[k]}</svg>'
    A = D['plants']; S = D['susto']
    chip = lambda pair, ic: f'<li><span class="bn-pchip">{ico(ic)}</span>{T("span", pair)}</li>'
    prep = ''.join(f'<li><span class="bn-pic">{ico(ic)}</span>{T("p", pr)}</li>' for pr, ic in zip(A['prep'], ['bucket', 'strip', 'water']))
    org = ''.join(f'<li>{ico("organic")}{T("span", o)}</li>' for o in A['org'])
    out = (f'<section class="band pl-a" id="pl-banos" aria-labelledby="plAH"><div class="wrap">'
        f'<div class="pl-head"><span class="bn-xic">{ico("bitter")}</span><div>{T("p", A["k"], "bn-xk")}{T("h2", A["h"], extra=" id=\"plAH\"")}</div></div>'
        f'<div class="pl-cols"><div class="bn-x bn-xa">'
        f'<div class="bn-xrow pl-first">{T("p", A["buyL"], "bn-xl")}<ul class="bn-plants">{"".join(chip(b_, "bitter") for b_ in A["buy"])}</ul>{T("p", A["buyP"], "bn-xnote")}</div>'
        f'<div class="bn-xrow">{T("p", A["prepL"], "bn-xl")}<ol class="bn-prep">{prep}</ol></div></div>'
        f'<div class="bn-x bn-xa">'
        f'<div class="bn-xrow pl-first"><div class="bn-sched"><div class="bn-cnt"><span class="bn-cic">{ico("drop")}</span>{T("p", A["count"])}</div>'
        f'<div class="bn-two">{T("p", A["schedL"], "bn-xl")}<ul><li class="bn-am"><span>{ico("sun")}</span>{T("span", A["am"])}</li><li class="bn-pm"><span>{ico("moon")}</span>{T("span", A["pm"])}</li></ul></div></div>'
        f'<p class="bn-last">{ico("bucket", "bn-lic")}{T("span", A["last"])}</p></div>'
        f'<div class="bn-xrow bn-rules"><p class="bn-noperf">{ico("noperf", "bn-npic")}{T("span", A["noP"])}</p><div>{T("p", A["orgL"], "bn-xl")}<ul class="bn-org">{org}</ul></div></div>'
        f'<p class="bn-pregw">{ico("preg", "bn-pwic")}{T("strong", A["preg"])}</p></div></div></div></section>')
    facts = ''.join(f'<li><span class="bn-fic">{ico(ic)}</span>{f"<b>{E(n)}</b>" if n else ""}{T("span", lab)}</li>' for ic, n, lab in S['facts'])
    out += (f'<section class="band pl-b bn-xb" id="pl-susto" aria-labelledby="plBH"><div class="wrap">'
        f'<div class="pl-head"><span class="bn-xic">{ico("basil")}</span><div>{T("h2", S["h"], extra=" id=\"plBH\"")}</div></div>'
        f'{T("p", S["lead"], "bn-xlead")}{T("p", S["tea"], "bn-tea")}<ul class="bn-facts pl-facts">{facts}</ul>'
        f'<div class="pl-cols"><div><ol class="bn-prep bn-prep2"><li><span class="bn-pic">{ico("cup")}</span>{T("p", S["boil"])}</li><li><span class="bn-pic">{ico("sunmoon")}</span>{T("p", S["drink"])}</li></ol>'
        f'<p class="bn-mag">{ico("pill", "bn-mic")}{T("span", S["mag"])}</p></div>'
        f'<figure class="bn-pray"><figcaption>{ico("pray", "bn-pric")}{T("span", S["prayL"])}</figcaption><blockquote>{T("p", S["pray"])}</blockquote></figure></div></div></section>')
    out += (f'<section class="dz-end bn-end pl-end" aria-labelledby="plEndH"><div class="wrap"><svg class="dz-emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>'
            f'{T("h2", D["endH"], extra=" id=\"plEndH\"")}'
            f'<p class="dz-backw"><a class="btn dz-back" href="recursos.html#handouts"><span aria-hidden="true">←</span> <span data-i18n="dBack">Back to Resources</span></a></p></div></section>')
    jump = ''
    for h, p_ in (('pl-banos', A['h']), ('pl-susto', S['h'])):
        jump += T('a', p_, extra=f' href="#{h}"')
    secret = (f'<div class="dz-jumpbar"><div class="wrap"><nav class="jump dz-jump" aria-label="On this page" data-i18n-aria="dJump">{jump}</nav></div></div>'
              f'<div class="dieta bn pl">{out}</div>')
    secret = re.sub(r'href="([a-z0-9-]+)\.html', r'href="\1', secret)
    bes.update(dBack='Volver a Recursos', dJump='En esta página')
    os.makedirs('portal-content/pages', exist_ok=True)
    open('portal-content/pages/plantas.html', 'w', encoding='utf-8').write(secret)
    json.dump(bes, open('portal-content/pages/plantas-es.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    es = dict(LOCK_ES)
    es.update(resH='Recursos', plH=D['title'][1], plSub=D['sub'][1] + ', para Almas viajeras',
              plLock='Este material es solo para las Almas viajeras de La Maloka. Entra con tu contraseña para leerlo.',
              plBath='Lee también: Baño de Limpieza Ancestral')
    drop = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c3 4 5.5 7 5.5 10.5a5.5 5.5 0 0 1-11 0C6.5 10 9 7 12 3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
    body = f"""
<header class="fhero dz-fhero pl-fhero" id="top" aria-labelledby="plHd">
  <svg class="emb" aria-hidden="true" focusable="false"><use href="#cs"/></svg>
  <div class="in">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><a href="recursos.html#handouts"><span data-i18n="resH">Resources</span></a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="plH">{E(D["title"][0])}</span></nav>
    <h1 id="plHd" data-i18n="plH">{E(D["title"][0])}</h1>
    <p class="lede" data-i18n="plSub">{E(D["sub"][0])}, for Traveling Souls</p>
    <div class="dact"><a class="btn ghost" href="bano-de-limpieza.html">{drop}<span data-i18n="plBath">Read also: Ancestral Cleansing Bath</span></a></div>
  </div>
</header>
<div class="dz-lockwrap"><p class="dz-locknote" data-i18n="plLock">This material is only for La Maloka’s Traveling Souls. Sign in with your password to read it.</p></div>
{lock_html()}
<div id="portal" data-box="plantas.json" hidden>
  <div class="wrap dz-pbarw"><h2 id="portalTitle" tabindex="-1" class="sr" data-i18n="plH">{E(D["title"][0])}</h2><div class="pbar"><p class="who" data-i18n="signedIn">You are signed in as a student.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div></div>
  <div id="portalBody"></div>
</div>"""
    css = """<style>
.pl-fhero{background-image:url(assets/video/forest.jpg);background-position:center 40%}
.pl-fhero::before{background:linear-gradient(180deg,rgb(38 41 34 / .7) 0%,rgb(38 41 34 / .72) 40%,rgb(38 41 34 / .85) 70%,rgb(33 36 30 / .95) 100%)}
.pl-a{background:var(--sage)}
.pl-head{display:flex;align-items:center;gap:18px;margin-bottom:24px}
.pl-head h2{margin:0!important}
.pl-cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;align-items:start}
.pl .pl-first{border-top:0;padding-top:0}
.pl-b{background:#393D35;color:#E6E2D9}
.pl-b h2{color:#FAF8F3}
.pl-b .t2{color:#C9CDB0}
.pl-b .bn-xic{background:#FAF8F3;color:#393D35}
.pl-facts{grid-template-columns:repeat(4,minmax(0,1fr));margin-bottom:24px}
.pl-b .bn-pray{margin-top:0}
.pl-end{padding-top:clamp(56px,7vw,96px);padding-bottom:clamp(56px,7vw,96px)}
@media(max-width:900px){.pl-cols{grid-template-columns:minmax(0,1fr)}.pl-facts{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>"""
    search = 'Energy cleansing plant baths before the ceremony (rue, pirul, rosemary) and basil tea for trauma and susto, for La Maloka’s Traveling Souls (password protected). Baños de plantas, limpieza energética, ruda, pirul, romero, albahaca, susto.'
    out_html = page('banos-de-plantas', (D['title'][0], D['title'][1]), 'Energy cleansing plant baths and basil tea before the ceremony, for Traveling Souls.', body, es, search)
    out_html = out_html.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>', 1)
    return out_html.replace('</head>', PORTAL_CSS + '\n' + DZ_CSS + '\n' + BN_CSS + '\n' + css + '\n</head>', 1)


PL_SRC = 'portal-content/plantas/'
if os.path.exists(PL_SRC + 'plantas.json') and 'BN_CSS' in globals():
    open('banos-de-plantas.html', 'w', encoding='utf-8').write(plantas())
else:
    print('plantas skipped: portal-content/plantas/ is not here')


def equipo():
    es = dict(LOCK_ES)
    es.update(eqTitle='Portal del Equipo', eqSub='Solo para el equipo de Conscientia',
              eqIntro='Este espacio es solo para el equipo. Entra con la contraseña del equipo.',
              eqBtn='Entrar al portal del equipo', eqNoPw='¿No tienes la contraseña? Pídela a la coordinación de Conscientia.',
              eqIn='Sesión iniciada como equipo.', eqJump='Secciones del portal del equipo', jAs='Asedupaz')
    lock = lock_html().replace('data-i18n="pwBtn">Enter La Maloka', 'data-i18n="eqBtn">Enter the staff portal').replace(
        'data-i18n="noPw">Don’t have the password? Ask your guide or write to hola@conscientia.example.', 'data-i18n="eqNoPw">Don’t have the password? Ask the Conscientia coordinators.')
    body = f'''
<header class="band hero mhero" id="top">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">{t("home", "Home")}</a><span aria-hidden="true">›</span><span aria-current="page" data-i18n="eqTitle">Staff Portal</span></nav>
    <div class="top">
      <h1 data-i18n="eqTitle">Staff Portal</h1>
      <div><p class="sub" data-i18n="eqSub">For the Conscientia team only</p>
      <p data-i18n="eqIntro">This space is only for the team. Sign in with the staff password.</p></div>
    </div>
  </div>
</header>

{lock}

<div id="portal" data-base="assets/staff/" data-key="cs-staff" hidden>
  <section class="band" aria-labelledby="portalTitle">
    <div class="wrap">
      <h2 id="portalTitle" tabindex="-1" class="sr" data-i18n="eqTitle">Staff Portal</h2>
      <div class="pbar"><p class="who" data-i18n="eqIn">You are signed in as staff.</p><button type="button" class="btn ghost small" id="signOut" data-i18n="signOut">Sign out</button></div>
      <nav class="jump" aria-label="Staff portal sections" data-i18n-aria="eqJump"><a href="#asedupaz" data-i18n="jAs">Asedupaz</a></nav>
    </div>
  </section>
  <div id="portalBody"></div>
</div>'''
    css = """<style>
.st-sec{padding-top:clamp(16px,3vw,32px)}
.st-head{display:flex;align-items:center;gap:18px;margin-bottom:10px}
.st-head h2{margin:0}
.st-badge{display:grid;place-items:center;width:64px;height:64px;flex:none;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3;font:600 28px/1 Outfit,sans-serif}
.st-k{margin:0 0 4px;font:600 13px/1.3 "DM Sans",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--moss)}
.st-lead{font-size:clamp(18px,1.8vw,20px);color:var(--soft);max-width:60ch;margin:0 0 26px}
.st-class{background:var(--card);border-radius:36px 36px 36px 12px;padding:clamp(20px,3vw,34px);box-shadow:var(--shadow-md)}
.st-ch h3{font-size:clamp(26px,3vw,34px);margin:0 0 6px}
.st-ch p:last-child{margin:0 0 22px;color:var(--soft)}
.st-lessons{list-style:none;margin:0;padding:0;display:grid;gap:20px}
.st-lesson{border-top:1px solid var(--line);padding-top:22px}
.st-lh{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.st-lh h4{margin:0;font-size:22px}
.st-ln{display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:#393D35;color:#FAF8F3;font:600 18px/1 Outfit,sans-serif}
.st-video{position:relative;aspect-ratio:16/9;border-radius:24px;overflow:hidden;background:#262922;box-shadow:var(--shadow-md)}
.st-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.st-watch{margin:12px 0 0}
.st-watch a,.st-sup{display:inline-flex;align-items:center;gap:10px;min-height:48px;color:var(--ink);font-weight:600;text-decoration:none}
.st-watch a{text-decoration:underline;text-underline-offset:4px}
.st-watch svg,.st-sup>svg{width:17px;height:17px;flex:none;color:var(--soft)}
.st-read,.st-supw{margin-top:22px}
.st-read h5,.st-supw h5{font:600 18px/1.3 Outfit,sans-serif;margin:0 0 10px;color:var(--ink)}
.st-soon{display:inline-block;margin:0;padding:10px 16px;border-radius:16px;background:#E9EAE0;color:var(--ink);font-size:16px}
.st-sups{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px}
.st-sup{width:100%;padding:8px 16px 8px 8px;border-radius:18px;background:var(--sage)}
.st-sup:hover{background:#C9CDB0}
.st-sup>span[data-i18n]{flex:1}
.st-supic{display:grid;place-items:center;width:40px;height:40px;flex:none;border-radius:50%;background:#393D35;color:#FAF8F3}
.st-supic svg{width:18px;height:18px}
.st-watch a:focus-visible,.st-sup:focus-visible{outline:3px solid var(--moss);outline-offset:3px;border-radius:12px}
.st-supt{flex:1;display:flex;flex-direction:column;line-height:1.3}
.st-supm{font-size:13.5px;font-weight:500;color:var(--soft)}
.sm{margin-top:26px;border-radius:28px;background:var(--bg);box-shadow:var(--shadow-sm)}
.sm>summary{display:flex;align-items:center;gap:14px;min-height:64px;padding:12px 20px;cursor:pointer;list-style:none;font:600 clamp(19px,2vw,22px)/1.3 Outfit,sans-serif;color:var(--ink);border-radius:28px}
.sm>summary::-webkit-details-marker{display:none}
.sm>summary::after{content:"";margin-left:auto;width:12px;height:12px;border-right:2.5px solid currentColor;border-bottom:2.5px solid currentColor;transform:rotate(45deg) translateY(-4px);transition:transform .2s}
.sm[open]>summary::after{transform:rotate(-135deg)}
.sm>summary:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.sm-sic{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#393D35;color:#FAF8F3;flex:none}
.sm-sic svg{width:24px;height:24px}
.sm-intro,.sm-sec{padding:0 clamp(16px,3vw,28px) clamp(22px,3vw,30px)}
.sm-sec{border-top:1px solid var(--line);padding-top:clamp(22px,3vw,30px);scroll-margin-top:90px}
.sm-src{margin:0 0 20px!important;font-size:15px;color:var(--soft);font-style:italic}
.sm-tocH{margin:0 0 8px;font:600 13px/1.3 "DM Sans",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--moss)}
.sm-toc ol{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.sm-toc a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:var(--card);color:var(--ink);font-weight:600;font-size:15px;text-decoration:none;box-shadow:var(--shadow-sm)}
.sm-toc a:hover{background:#FFF}
.sm-toc a:focus-visible,.sm a:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.sm h5{font:600 clamp(23px,2.6vw,29px)/1.25 Outfit,sans-serif;margin:0 0 10px;color:var(--ink)}
.sm h6{font:600 18px/1.3 Outfit,sans-serif;margin:0 0 6px;color:var(--ink)}
.sm p{margin:0}
.sm-lead{font:400 clamp(18px,1.9vw,21px)/1.55 Outfit,sans-serif;color:var(--ink);max-width:62ch;margin-bottom:18px!important}
.sm-sub{color:var(--soft);font-size:16.5px;max-width:62ch;margin-bottom:16px!important}
.sm-label{font-weight:700;color:var(--ink);margin:18px 0 10px!important}
.sm-dims{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.sm-dims li{display:flex;flex-direction:column;align-items:center;gap:8px;padding:14px 6px;border-radius:20px;background:var(--card);font-weight:600;font-size:15px;box-shadow:var(--shadow-sm)}
.sm-dic{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--sage);color:var(--moss)}
.sm-dic svg{width:26px;height:26px}
.sm-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:16px}
.sm-box{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 14px;align-items:start;padding:18px;border-radius:24px 24px 24px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.sm-box>h6,.sm-box>p{grid-column:2}
.sm-box>.sm-bic{grid-row:1/span 2}
.sm-box p{font-size:16px;color:var(--soft);line-height:1.6}
.sm-bic{display:grid;place-items:center;width:46px;height:46px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.sm-bic svg{width:26px;height:26px}
.sm-roots{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:10px}
.sm-roots li{padding:16px;border-radius:20px;border:1.5px solid #A5AA8C}
.sm-roots p{font-size:15.5px;color:var(--soft);line-height:1.55}
.sm-int{margin:0 0 18px;padding:14px 20px;border-left:4px solid #A5AA8C;background:var(--card);border-radius:4px 18px 18px 4px}
.sm-int p{font:italic 400 clamp(18px,1.9vw,21px)/1.5 Georgia,"DejaVu Serif",serif;color:var(--ink)}
.sm-levels{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.sm-lv{display:flex;flex-direction:column;gap:8px;padding:16px;border-radius:24px 24px 24px 8px;box-shadow:var(--shadow-sm)}
.sm-lv1{background:#E9EAE0;color:var(--ink)}
.sm-lv2{background:#C9CDB0;color:var(--ink)}
.sm-lv3{background:#5E6252;color:#FAF8F3}
.sm-lv4{background:#393D35;color:#FAF8F3}
.sm-lvt{display:flex;align-items:center;justify-content:space-between}
.sm-lvn{font:600 30px/1 Outfit,sans-serif}
.sm-lvic{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:rgb(250 248 243 / .55)}
.sm-lv3 .sm-lvic,.sm-lv4 .sm-lvic{background:rgb(250 248 243 / .14)}
.sm-lvic svg{width:24px;height:24px}
.sm-el{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font:600 18px/1.2 Outfit,sans-serif}
.sm-an{font:600 12.5px/1 "DM Sans",sans-serif;padding:5px 10px;border-radius:999px;background:rgb(57 61 53 / .1)}
.sm-lv3 .sm-an,.sm-lv4 .sm-an{background:#2B2E27;color:#FAF8F3}
.sm .sm-lvd{font-size:15px;line-height:1.45}
.sm-q{margin-top:auto!important;font-weight:700;font-size:14px;letter-spacing:.06em;text-transform:uppercase}
.sm-l1{background:var(--card)}
.sm-verbs{grid-column:2;list-style:none;margin:10px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.sm-verbs li{padding:6px 16px;border-radius:999px;background:#393D35;color:#FAF8F3;font-weight:600;font-size:15px}
.sm-keys{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,128px),1fr));gap:8px}
.sm-keys li:last-child{grid-column:1/-1}
.sm-keys li{display:flex;align-items:center;gap:8px;min-height:52px;min-width:0;padding:7px 10px 7px 7px;border-radius:18px;background:var(--card);font-weight:600;font-size:15px;line-height:1.3;box-shadow:var(--shadow-sm)}
.sm-kn{display:grid;place-items:center;width:34px;height:34px;flex:none;border-radius:50%;background:#393D35;color:#FAF8F3;font:600 16px/1 Outfit,sans-serif}
.sm-note{margin-top:10px!important;font-size:14px;color:var(--soft)}
.sm-tools{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:10px}
.sm-tools li{padding:16px;border-radius:22px 22px 22px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.sm-tic{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--sage);color:var(--moss);margin-bottom:10px}
.sm-tic svg{width:26px;height:26px}
.sm-tools p{font-size:15px;color:var(--soft);line-height:1.5}
.sm-breath{list-style:none;margin:0 0 18px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.sm-breath li{display:flex;align-items:center;gap:8px;padding:10px;border-radius:16px;background:#E9EAE0;font-size:14.5px;min-width:0;overflow-wrap:anywhere;hyphens:auto;font-weight:600;line-height:1.3}
.sm-bn{display:grid;place-items:center;width:30px;height:30px;flex:none;border-radius:50%;background:var(--card);font:600 14px/1 Outfit,sans-serif}
.sm-journey{list-style:none;margin:0;padding:0;position:relative;display:grid;gap:12px}
.sm-journey::before{content:"";position:absolute;left:27px;top:28px;bottom:28px;width:2px;background:linear-gradient(#A5AA8C,#393D35)}
.sm-journey li{position:relative;display:grid;grid-template-columns:56px minmax(0,1fr);gap:16px;align-items:center}
.sm-jic{display:grid;place-items:center;width:56px;height:56px;border-radius:50%;background:#393D35;color:#FAF8F3;box-shadow:0 0 0 5px var(--bg)}
.sm-journey li:first-child .sm-jic{background:#E9EAE0;color:var(--moss)}
.sm-jic svg{width:30px;height:30px}
.sm-journey li>div{padding:14px 16px;border-radius:20px;background:var(--card);box-shadow:var(--shadow-sm)}
.sm-journey p{font-size:15.5px;color:var(--soft);line-height:1.55}
.sm-tree{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px}
.sm-tree li{position:relative;display:flex;flex-direction:column;gap:10px;padding:16px;border-radius:22px 22px 22px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.sm-tn{position:absolute;top:14px;right:16px;font:600 22px/1 Outfit,sans-serif;color:var(--moss)}
.sm-tic2{display:grid;place-items:center;width:46px;height:46px;border-radius:55% 45% 52% 48%/46% 54% 46% 54%;background:#393D35;color:#FAF8F3}
.sm-tic2 svg{width:26px;height:26px}
.sm-tree p{font-size:15.5px;line-height:1.5;color:var(--ink)}
.sm-sci{background:var(--sage)}
.sm-qs{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.sm-qs li{padding:16px 18px;border-radius:20px;background:#393D35}
.sm-qs p{font:italic 400 17.5px/1.55 Georgia,"DejaVu Serif",serif;color:#FAF8F3}
.sm-ext{width:15px;height:15px;margin-left:6px;vertical-align:-2px}
@media(max-width:820px){.sm-levels{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-breath{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-two{grid-template-columns:minmax(0,1fr)}}
@media(max-width:560px){.sm-dims{grid-template-columns:repeat(3,minmax(0,1fr))}.sm-keys{grid-template-columns:repeat(3,minmax(0,1fr))}.sm-keys li{flex-direction:column;justify-content:center;text-align:center;gap:6px;padding:10px 4px;font-size:13.5px}.sm-keys li:last-child{grid-column:auto/span 2}}
.st-ld{margin:-4px 0 14px;color:var(--soft);font-size:16px}
.st-fbn{margin:0 0 10px;font-size:14.5px;color:var(--soft)}
.st-jump{margin-top:14px}
.st-jump ol{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.st-jump a{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:#393D35;color:#FAF8F3;font-weight:600;text-decoration:none}
.st-jump a:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.st-lesson{scroll-margin-top:90px}
.c2-facts{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.c2-facts li{display:flex;flex-direction:column;gap:6px;padding:14px;border-radius:20px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-fk{font-size:12.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--moss)}
.c2-fv{font:600 16px/1.35 Outfit,sans-serif;color:var(--ink)}
.c2-areas,.c2-when{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.c2-areas li,.c2-when li{display:flex;flex-direction:column;align-items:center;text-align:center;gap:4px;padding:14px 8px;border-radius:20px;background:var(--card);font-weight:600;font-size:15px;line-height:1.3;box-shadow:var(--shadow-sm)}
.c2-areas .sm-tic,.c2-when .sm-tic{margin:0}
.c2-ex{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:10px}
.c2-ex li{display:flex;flex-direction:column;gap:8px;padding:14px;border-radius:22px 22px 22px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-exh{display:flex;align-items:center;gap:10px}
.c2-exh h6{margin:0;flex:1}
.c2-x{font:600 20px/1 Outfit,sans-serif;color:var(--moss)}
.c2-ex p{font-size:15px;color:var(--soft);line-height:1.5}
.sm .c2-tag{margin-top:auto;align-self:flex-start;padding:4px 12px;border-radius:999px;background:#E9EAE0;color:var(--ink);font-size:13px;font-weight:700}
.sm .c2-care{padding:12px 16px;border-radius:16px;border:1.5px dashed #A5AA8C;font-size:15px;color:var(--ink);margin-bottom:12px}
.sm .c2-game{display:flex;align-items:center;gap:10px;font-weight:600;font-size:15.5px;color:var(--ink)}
.c2-game a{display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:8px 18px 8px 8px;border-radius:999px;background:#393D35;color:#FAF8F3;text-decoration:none}
.c2-gic{width:32px;height:32px;flex:none;padding:5px;border-radius:50%;background:var(--sage);color:var(--moss)}
.c2-game a .c2-gic{background:rgb(250 248 243 / .16);color:#FAF8F3}
.c2-day{display:grid;grid-template-columns:1fr 2fr;gap:10px;margin-bottom:14px}
.c2-d{display:flex;flex-direction:column;gap:8px;padding:16px;border-radius:24px 24px 24px 8px}
.c2-d0{background:#E9EAE0;color:var(--ink)}
.c2-d1{background:#393D35;color:#FAF8F3}
.c2-d1 .sm-bic{background:rgb(250 248 243 / .16)}
.sm .c2-h{font:600 34px/1 Outfit,sans-serif}
.c2-d p:last-child{font-size:15px;line-height:1.5}
.c2-four{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px}
.c2-four li{display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 4px;border-radius:16px;background:var(--card);font-size:13.5px;font-weight:600;text-align:center;line-height:1.25}
.c2-four li>span:first-child{font:600 24px/1 Outfit,sans-serif;color:var(--moss)}
.c2-dirs{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.c2-dir{display:flex;flex-direction:column;gap:10px;padding:16px;border-radius:24px 24px 24px 8px;box-shadow:var(--shadow-sm)}
.c2-n{background:#FAF8F3;color:var(--ink)}
.c2-e{background:#E9EAE0;color:var(--ink)}
.c2-s{background:#5E6252;color:#FAF8F3}
.c2-w{background:#393D35;color:#FAF8F3}
.c2-s .sm-lvic,.c2-w .sm-lvic{background:rgb(250 248 243 / .14)}
.c2-n .sm-lvic{background:#E9EAE0}
.c2-dh{display:flex;align-items:center;gap:12px}
.c2-dir h6{margin:0;color:inherit;font-size:20px}
.sm .c2-el{font-size:14.5px;font-weight:600}
.sm .c2-bd{font-size:15px;line-height:1.45}
.c2-dl{margin:0;display:grid;gap:6px}
.c2-dl div{display:grid;grid-template-columns:auto 1fr;gap:8px;align-items:baseline;padding-top:6px;border-top:1px solid rgb(127 127 110 / .35)}
.c2-dl dt{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.c2-dl dd{margin:0;font-size:15px;line-height:1.4}
.c2-open{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px;counter-reset:op}
.c2-open li{display:grid;grid-template-columns:48px minmax(0,1fr);gap:12px;align-items:start;padding:14px;border-radius:20px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-open .sm-jic{width:48px;height:48px;box-shadow:none}
.c2-open .sm-jic svg{width:26px;height:26px}
.c2-open li:nth-child(n+3):nth-child(-n+9) .sm-jic{background:#5E6252}
.c2-open p{font-size:15px;color:var(--soft);line-height:1.5}
.c2-ask{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:8px}
.c2-ask li{display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:18px;background:#E9EAE0;font:italic 400 16.5px/1.4 Georgia,"DejaVu Serif",serif;color:var(--ink)}
.c2-qi svg{width:26px;height:26px;flex:none;color:var(--moss)}
.c2-qi{display:flex;flex:none}
.c2-tasks{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.c2-tasks label{display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 14px;border-radius:18px;background:var(--card);box-shadow:var(--shadow-sm);cursor:pointer;font-size:15.5px;line-height:1.4}
.c2-tasks input{position:absolute;opacity:0;width:1px;height:1px}
.c2-box{display:grid;place-items:center;width:28px;height:28px;flex:none;border-radius:8px;border:2px solid #5E6252;background:#FFF}
.c2-box svg{width:20px;height:20px;opacity:0;color:#FAF8F3}
.c2-tasks input:checked+.c2-box{background:#393D35;border-color:#393D35}
.c2-tasks input:checked+.c2-box svg{opacity:1}
.c2-tasks input:checked~span:last-child{text-decoration:line-through;color:var(--soft)}
.c2-tasks input:focus-visible+.c2-box{outline:3px solid var(--moss);outline-offset:3px}
.c2-ti svg{width:28px;height:28px;color:var(--moss)}
.c2-ti{display:flex;flex:none}
.sm .c2-au{font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--moss);margin-bottom:4px}
.st-pdf{display:flex;align-items:center;flex-wrap:wrap;gap:12px;margin:0 0 10px;padding:12px 14px 12px 8px;border-radius:20px;background:#393D35;color:#FAF8F3}
.st-pdf .st-supic{background:rgb(250 248 243 / .16);color:#FAF8F3}
.st-pdf .st-supt{min-width:160px;font-weight:600}
.st-pdf .st-supm{color:#E9EAE0}
.st-pdf .dl{background:#FAF8F3;color:#393D35;min-height:44px}
.st-pdf .dl:focus-visible{outline:3px solid #FAF8F3;outline-offset:3px}
.sm .c2-vsh{margin:18px 0 10px}
.c2-vs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-bottom:6px}
.c2-vs>div{padding:16px;border-radius:24px 24px 24px 8px}
.c2-vs0{background:#E9EAE0;color:var(--ink)}
.c2-vs1{background:#393D35;color:#FAF8F3}
.sm .c2-vst{font:600 19px/1.2 Outfit,sans-serif;margin-bottom:10px}
.c2-vs ul{margin:0;padding:0;list-style:none;display:grid;gap:8px}
.c2-vs li{position:relative;padding-left:20px;font-size:15px;line-height:1.45}
.c2-vs li::before{content:"";position:absolute;left:2px;top:.55em;width:9px;height:9px;border-radius:50%;background:currentColor;opacity:.55}
.c2-vs0 li::before{border-radius:2px;transform:rotate(45deg)}
.c2-snake{margin:6px 0 14px}
.sm .c2-mantra{margin-top:10px;padding:12px 16px;border-radius:16px;background:#393D35;color:#FAF8F3;font:italic 400 18px/1.45 Georgia,"DejaVu Serif",serif}
.c2-actn{font:600 22px/1 Outfit,sans-serif}
.c2-act li:first-child .c2-actn{background:#393D35;color:#FAF8F3}
.sm .c2-rq{margin-top:4px;padding:10px 12px;border-radius:14px;background:rgb(127 127 110 / .16);font:italic 400 15.5px/1.45 Georgia,"DejaVu Serif",serif}
.sm .c2-pad{margin-top:14px!important}
.c2-stones{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.c2-stones li{position:relative;display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:start;padding:14px 36px 14px 14px;border-radius:20px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-stones .sm-lvic{background:#E9EAE0}
.c2-sn{position:absolute;top:10px;right:14px;font:600 20px/1 Outfit,sans-serif;color:var(--moss)}
.c2-stones p{font-size:15px;color:var(--soft);line-height:1.45}
.c2-law{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.c2-law li{position:relative;display:flex;flex-direction:column;gap:6px;padding:16px;border-radius:22px 22px 22px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-law .sm-kn{position:absolute;top:14px;right:14px}
.c2-law .sm-tic{margin:0 0 4px}
.c2-law p{font-size:15px;color:var(--soft);line-height:1.45}
.sm .c2-d .c2-h2{font:600 22px/1.3 Outfit,sans-serif}
.c2-apl{list-style:none;margin:0 0 6px;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.c2-apl>li{padding:16px;border-radius:22px 22px 22px 8px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-apl .sm-bic{margin-bottom:10px}
.c2-apl ul{margin:0;padding:0;list-style:none;display:grid;gap:6px}
.c2-apl ul li{position:relative;padding-left:18px;font-size:15px;line-height:1.45;color:var(--ink)}
.c2-apl ul li::before{content:"";position:absolute;left:0;top:.5em;width:8px;height:8px;border-radius:50%;background:#A5AA8C}
.rw{margin:6px 0 20px;padding:clamp(14px,3vw,22px);border-radius:28px;background:var(--card);box-shadow:var(--shadow-sm);scroll-margin-top:90px}
.rw-wait{margin:0;color:var(--soft)}
.sm .rw-h{font:600 clamp(20px,2.2vw,24px)/1.25 Outfit,sans-serif;margin:0 0 12px}
.rw-top{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:16px}
.rw-tabs{display:flex;flex-wrap:wrap;gap:6px;padding:5px;border-radius:999px;background:#E9EAE0}
.rw-tab{min-height:44px;padding:0 14px;border:0;border-radius:999px;background:none;color:#393D35;font:600 15px "DM Sans",sans-serif;cursor:pointer}
.rw-tab[aria-pressed="true"]{background:#393D35;color:#FAF8F3;box-shadow:var(--shadow-sm)}
.rw-snd{display:inline-flex;align-items:center;gap:6px;min-height:44px;margin-left:auto;padding:0 14px;border:2px solid #5E6252;border-radius:999px;background:none;color:var(--ink);font:600 14px "DM Sans",sans-serif;cursor:pointer}
.rw-snd svg{width:20px;height:20px}
.rw-snd .rw-snd-on{display:none}
.rw-snd.on .rw-snd-on{display:inline}
.rw-snd.on .rw-snd-off{display:none}
.rw button:focus-visible{outline:3px solid var(--moss);outline-offset:3px}
.rw-body{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(16px,3vw,28px);align-items:start}
.rw-stage{position:relative;width:100%;max-width:400px;margin:0 auto;aspect-ratio:1}
.rw-svg{position:absolute;inset:12%;width:76%;height:76%;overflow:visible}
.rw-wedge{opacity:.95;transition:opacity .35s,filter .35s;stroke:#FAF8F3;stroke-width:1.5}
.rw-w-n{stroke:#C9C4B6}
.rw-stage:not([data-hl="all"]):not([data-hl="done"]) .rw-wedge{opacity:.28}
.rw-stage[data-hl="n"] .rw-w-n,.rw-stage[data-hl="e"] .rw-w-e,.rw-stage[data-hl="s"] .rw-w-s,.rw-stage[data-hl="w"] .rw-w-w{opacity:1;filter:drop-shadow(0 0 6px rgb(57 61 53 / .45))}
.rw-ring{fill:none;stroke:#5E6252;stroke-width:3}
.rw-cross{stroke:#FAF8F3;stroke-width:1.2;opacity:.7}
.rw-core{fill:#FAF8F3;stroke:#5E6252;stroke-width:2.5;transition:fill .3s}
.rw-stage[data-hl="c"] .rw-core,.rw-stage[data-hl="done"] .rw-core{fill:#5E6252;animation:rwPulse 2.4s ease-in-out infinite;transform-origin:100px 100px}
.rw-flame{fill:#D8B25A;opacity:0;transition:opacity .4s;transform-origin:100px 100px}
.rw-stage[data-hl="fire"] .rw-flame,.rw-stage[data-hl="done"] .rw-flame{opacity:1;animation:rwFlick 1.6s ease-in-out infinite}
.rw-roots path{fill:none;stroke:#5E6252;stroke-width:2.5;stroke-linecap:round;opacity:0;transition:opacity .4s}
.rw-stage[data-hl="root"] .rw-roots path,.rw-stage[data-hl="down"] .rw-roots path{opacity:1}
.rw-up circle{fill:#5E6252;opacity:0;transition:opacity .4s}
.rw-stage[data-hl="up"] .rw-up circle{opacity:1;animation:rwTwinkle 2s ease-in-out infinite}
.rw-up circle:nth-child(2n){animation-delay:.7s}
.rw-around{fill:none;stroke:#5E6252;stroke-width:2.5;stroke-dasharray:6 8;opacity:0;transition:opacity .4s;transform-origin:100px 100px}
.rw-stage[data-hl="around"] .rw-around,.rw-stage[data-hl="done"] .rw-around{opacity:1}
.rw-stage[data-hl="around"] .rw-around{animation:rwSpin 12s linear infinite}
.rw-stage[data-hl="closed"] .rw-wedge{opacity:.6}
.rw-stage[data-hl="closed"] .rw-ring{stroke:#393D35;stroke-width:5}
.rw-stage[data-hl="closed"] .rw-core{fill:#393D35}
.rw-stage[data-hl="closed"] .rw-d-c{color:#FAF8F3}
.rw-stage[data-hl="closed"] .rw-d-c .rw-de{color:#E9EAE0}
.c2-close{list-style:none;margin:0 0 14px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px}
.c2-close li{position:relative;display:grid;grid-template-columns:46px minmax(0,1fr);gap:12px;align-items:start;padding:14px 36px 14px 14px;border-radius:20px;background:var(--card);box-shadow:var(--shadow-sm)}
.c2-close .sm-tic{margin:0}
.c2-cn{position:absolute;top:10px;right:14px;font:600 20px/1 Outfit,sans-serif;color:var(--moss)}
.c2-close p{font-size:15px;color:var(--soft);line-height:1.45}
.rw-stone{opacity:0;transition:transform .7s cubic-bezier(.5,0,.2,1),opacity .3s}
.rw-stone ellipse{fill:#8A8F7A;stroke:#393D35;stroke-width:2}
.rw[data-mode="stone"] .rw-stone{opacity:1}
.rw-d{position:absolute;display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:70px;min-height:48px;padding:5px 10px;border:0;border-radius:18px;background:#FAF8F3;color:#393D35;box-shadow:0 2px 8px rgb(57 61 53 / .25);cursor:pointer;line-height:1.1;transform:translate(-50%,-50%);transition:background .2s,color .2s}
.rw-dn{font:600 15px Outfit,sans-serif}
.rw-de{font-size:12.5px;font-weight:600;color:#4F5347}
.rw-d[aria-pressed="true"]{background:#393D35;color:#FAF8F3}
.rw-d[aria-pressed="true"] .rw-de{color:#E9EAE0}
.rw-d-n{left:50%;top:7%}
.rw-d-s{left:50%;top:93%}
.rw-d-e{left:88%;top:50%}
.rw-d-w{left:12%;top:50%}
.rw-d-c{left:50%;top:50%;min-width:0;width:60px;height:60px;padding:0;border-radius:50%;background:transparent;box-shadow:none}
.rw-d-c .rw-dn{font-size:13px}
.rw-d-c .rw-de{font-size:11px}
.rw-stage[data-hl="c"] .rw-d-c,.rw-stage[data-hl="done"] .rw-d-c{color:#FAF8F3}
.rw-stage[data-hl="c"] .rw-d-c .rw-de,.rw-stage[data-hl="done"] .rw-d-c .rw-de{color:#E9EAE0}
.rw[data-mode="stone"] .rw-d-c{visibility:hidden}
.rw-panel{min-width:0}
.sm .rw-k{font-size:12.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--moss);margin-bottom:4px}
.sm .rw-t{font:600 clamp(22px,2.6vw,28px)/1.2 Outfit,sans-serif;margin:0 0 10px;outline:none}
.sm .rw-lead{font-size:17px;line-height:1.6;color:var(--ink)}
.rw-dl{margin:0;display:grid;gap:0}
.rw-row{display:grid;grid-template-columns:minmax(92px,auto) 1fr;gap:10px;padding:8px 0;border-top:1px solid var(--line)}
.rw-row dt{font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);padding-top:2px}
.rw-row dd{margin:0;font-size:16px;line-height:1.4;color:var(--ink);display:flex;align-items:center;gap:8px}
.rw-sw{width:18px;height:18px;flex:none;border-radius:50%;border:2px solid #393D35}
.sm .rw-q{margin-top:12px;padding:14px 16px;border-radius:18px;background:#393D35;color:#FAF8F3;font:italic 400 17px/1.5 Georgia,"DejaVu Serif",serif}
.rw-ql{display:block;margin-bottom:4px;font:700 12px "DM Sans",sans-serif;letter-spacing:.1em;text-transform:uppercase;font-style:normal;color:#E9EAE0}
.rw-rattle{display:grid;gap:10px}
.rw-shk{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 12px;border-radius:14px;background:#E9EAE0;color:#393D35}
.rw-shl{font-size:14px;font-weight:700}
.rw-sd{display:flex;gap:8px}
.rw-sd span{width:16px;height:16px;border-radius:50%;border:2px solid #5E6252;background:#FAF8F3;transition:background .2s,transform .2s}
.rw-sd span.on{background:#393D35;border-color:#393D35;transform:scale(1.1)}
.rw-ask{padding:12px 14px;border-left:4px solid #A5AA8C;border-radius:4px 16px 16px 4px;background:var(--bg)}
.rw-askl{display:block;font-size:12.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--moss);margin-bottom:4px}
.rw-ask p{font-size:16.5px;line-height:1.55;color:var(--ink)}
.rw-rattle.mid .rw-ask{border-left-color:#393D35}
.rw-mar{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:56px;padding:0 22px;border:0;border-radius:999px;background:#393D35;color:#FAF8F3;font:600 17px "DM Sans",sans-serif;cursor:pointer;justify-self:start}
.rw-mar svg{width:30px;height:30px}
.rw-marc{font-size:14px;font-weight:600;padding:3px 10px;border-radius:999px;background:rgb(250 248 243 / .18)}
.rw-mar.hit svg{animation:rwShake .25s ease-in-out}
.rw-rattle.done .rw-mar{background:#5E6252}
.rw-nav{display:flex;align-items:center;gap:10px;margin-top:16px}
.rw-prev,.rw-next{min-height:48px;padding:0 20px;border-radius:999px;font:600 15px "DM Sans",sans-serif;cursor:pointer}
.rw-prev{border:2px solid #5E6252;background:none;color:var(--ink)}
.rw-prev:disabled{opacity:.4;cursor:default}
.rw-next{margin-left:auto;border:2px solid #393D35;background:#393D35;color:#FAF8F3}
.rw-dots{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:5px;justify-content:center;flex:1}
.rw-dots li{width:8px;height:8px;border-radius:50%;background:#A5AA8C}
.rw-dots li.past{background:#5E6252}
.rw-dots li.now{width:20px;border-radius:999px;background:#393D35}
.c2-game a.rw-go{background:#5E6252}
@keyframes rwPulse{50%{transform:scale(1.12)}}
@keyframes rwFlick{50%{transform:scale(1.08) translateY(-1px)}}
@keyframes rwTwinkle{50%{opacity:.25}}
@keyframes rwSpin{to{transform:rotate(360deg)}}
@keyframes rwShake{25%{transform:rotate(-16deg)}75%{transform:rotate(16deg)}}
@media(prefers-reduced-motion:reduce){.rw *{animation:none!important;transition:none!important}}
@media(max-width:760px){.rw-tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));width:100%;border-radius:22px}.rw-tab{padding:0 8px;line-height:1.2}.rw-body{grid-template-columns:minmax(0,1fr)}.rw-stage{max-width:320px}.rw-snd{margin-left:0}}
@media(max-width:820px){.c2-law{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.c2-vs,.c2-stones,.c2-apl{grid-template-columns:minmax(0,1fr)}}
@media(max-width:820px){.c2-facts{grid-template-columns:repeat(2,minmax(0,1fr))}.c2-four{grid-template-columns:repeat(3,minmax(0,1fr))}.c2-dirs{grid-template-columns:minmax(0,1fr)}}
@media(max-width:560px){.c2-day{grid-template-columns:minmax(0,1fr)}.c2-areas li,.c2-when li{font-size:14px}}
@media print{.sm>summary::after{display:none}.st-video,.st-watch,.st-supw,.sm-toc{display:none}}
</style>"""
    out = page('equipo', ('Staff Portal', 'Portal del Equipo'), 'The Conscientia staff portal.', body, es, '')
    out = out.replace('</head>', RES_CSS + '\n' + PORTAL_CSS + '\n' + css + '\n</head>', 1)
    return out.replace('<script src="assets/nav.js"></script>', '<script src="assets/nav.js"></script>\n<script src="assets/portal.js"></script>\n<script src="assets/rueda.js"></script>', 1)


open('equipo.html', 'w', encoding='utf-8').write(equipo())
