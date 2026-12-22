"""Benchmark: the Otis film of otis_1854/make_story.py with every camera and position taken out. The skill has to find them (studio/auto_direct.py)."""
from research import ref
SRC = dict(asme='https://www.asme.org/topics-resources/content/elisha-graves-otis', pbs='https://www.pbs.org/wgbh/theymadeamerica/whomade/otis_hi.html', guinness='https://www.guinnessworldrecords.com/world-records/72451-first-safety-elevator-lift',
           sciam='https://www.scientificamerican.com/blog/anecdotes-from-the-archive/hold-the-elevator-how-otis-s-early-systems-worked/', ew='https://elevatorworld.com/?p=44063', vtd='https://vtdigger.org/?p=447296', wiki='https://www.wikipedia.org/wiki/Elisha_Otis')
BRIEF = dict(title='The Man Who Cut the Rope', topic='Elisha Otis demonstrates the safety hoist', kind='invention', year=1854, region='New York City, USA', audience='general', duration_s=30, voice=dict(wpm=262, pause_comma=.12, pause_stop=.26, lead=.1, tail=.5),
    logline='A man stands high above a crowd and has his own rope cut, to prove that he will not fall.', tone='held breath, then relief', period_notes='early Victorian, world-fair iron and glass', prefer_hooks=['dangerous_situation'],
    hook_material=dict(dangerous_situation='A man stood high above a crowd and ordered his own rope cut.', surprising_fact='He fell only a few inches.', unusual_mechanism='An old wagon spring kept him alive.'), visual_hooks=dict(dangerous_situation=True, unusual_mechanism=True),
    facts=[dict(id='demo', text='Otis demonstrated his safety hoist at the Crystal Palace exhibition in New York in 1854.', status='verified', source=SRC['asme'], confidence='high', uncertainty='PBS gives 1853; ASME, Guinness and the Otis company give 1854'),
           dict(id='cut', text='He stood on the raised platform above the crowd and had the hoisting rope cut.', status='verified', source=SRC['guinness'], confidence='high'),
           dict(id='blade', text='The rope was cut with an axe (Otis company, ASME), a sabre (PBS) or a knife (an illustration).', status='disputed', source=SRC['pbs'], confidence='low', uncertainty='sources disagree on the tool; the narration says "blade", the picture shows an axe'),
           dict(id='spring', text='The catch was a used wagon spring on top of the platform, joined to the lifting cable, with saw-toothed ratchet bars on both guide rails; when the cable failed the spring engaged the bars.', status='verified', source=SRC['asme'], confidence='high'),
           dict(id='inches', text='The platform dropped only a few inches.', status='verified', source=SRC['asme'], confidence='medium', uncertainty='the exact distance is not recorded'),
           dict(id='safe', text='He called out that all was safe; the exact words differ between accounts.', status='disputed', source=SRC['ew'], confidence='low', uncertainty='wording varies, so the line paraphrases')],
    reconstructions=['The hall is a stylised iron-and-glass exhibition hall, not a survey of the New York Crystal Palace.', 'The man with the axe, the faces in the crowd and the warehouse accident are invented.', 'The hoist follows the described mechanism; proportions are approximate.', 'The present-day lift is generic.'])
SCRIPT = ['This man stood high above a New York crowd, and ordered his own rope cut.{f:demo}{f:cut}',
          'In 1854, everyone knew what happened when a hoist rope broke.{r}',
          'The platform fell, and everything on it.{r}',
          'But Elisha Otis had built something they could not see.{r}',
          'On top of the platform sat an old wagon spring.{f:spring}',
          'The pull of the rope kept it bent. And the rails had teeth.{f:spring}',
          'Then the blade came down.{r}',
          'The rope snapped in two. The platform dropped a few inches, and stopped.{f:inches}',
          'The spring had snapped flat, straight into the teeth.{f:spring}',
          'He called down that all was safe.{r}',
          'Now people could trust a lift, and buildings began to climb.{r}',
          'Every time those doors close, you are trusting what he proved that day.{r}']
def role(outfit, seed, h, desc, **k): return dict(dict(who='man', outfit=outfit, role=k.pop('r', 'visitor at the exhibition'), costume=desc, height_m=round(1.72 * h, 2), body=dict(dict(hairCol=k.pop('hair', '#3a2a22'), seed=seed, height=h), **k.pop('body', {}))), **k)
ROLES = dict(otis=role('inventor', 'otis', 1.04, 'black stovepipe hat, blue frock coat, red cravat, moustache', r='inventor, 42', personality='calm, precise, a showman when needed', range='composed to open joy', distinct='blue coat and tall black hat'),
    cutter=role('worker', 'otis_cutter', 1.0, 'cap, shirtsleeves, braces', r='assistant with the axe', personality='tense', range='tense to shocked', distinct='shirtsleeves and braces'),
    lady=role('lady', 'otis_lady', .96, 'teal crinoline dress, straw bonnet', who='woman', r='visitor, the face of the crowd', personality='afraid for him', range='dread to laughter', distinct='teal dress'),
    gent=role('gentleman', 'otis_gent', 1.05, 'brown coat, tall brown hat', distinct='brown coat'), rose=role('lady_rose', 'otis_rose', .94, 'rose dress, pale bonnet', who='woman', distinct='rose dress'), dandy=role('dandy', 'otis_dandy', 1.02, 'green coat, grey hat, pale trousers', distinct='green coat'),
    kid=role('child', 'otis_kid', 1.0, 'sailor suit', who='kid', distinct='small, sailor suit'), porter=role('worker', 'otis_porter', 1.03, 'work shirt and cap', distinct='work shirt'), showman=role('showman', 'otis_showman', 1.06, 'crimson coat, red tall hat', distinct='crimson coat'), clerk=role('gentleman', 'otis_clerk', .99, 'brown coat, spectacles', distinct='spectacles'),
    hand=role('worker', 'otis_hand', 1.0, 'work shirt and cap', r='warehouse worker (memory)', distinct='cap'), rider=role('blazer', 'otis_rider', .97, 'modern blazer', who='woman', body=dict(skin=.42, hair='bob'), r='present-day lift passenger', year=2024, personality='at ease', distinct='modern clothes'))
PLACES = dict(
  hall=dict(kind='exhibition_hall', summary='iron-and-glass exhibition hall, 1854', things=dict(hoist=dict(kind='hoist', opts=dict(p=4.9, rope='taut')))),
  warehouse=dict(kind='factory', opts=dict(d=26), summary='a brick goods warehouse, some years earlier', things=dict(bad=dict(kind='hoist', opts=dict(p=2.3, h=5.3, rope='broken', safety=False, staging=False, load=4)))),
  city=dict(kind='street_modern', summary='a present-day avenue of glass towers', year=2024),
  lobby=dict(kind='office_modern', summary='a present-day lift lobby', year=2024, things=dict(lift=dict(kind='lift_modern', spot='far', opts=dict(open=.9)))))
CROWD = dict(ids='lady gent rose dandy kid porter showman clerk'.split(), look='hoist')
otis = lambda do='idle', **k: dict(do=do, on='hoist.deck', **k); cutter = lambda ph, **k: dict(do='chop', phase=ph, on='hoist.skirt', look='hoist.rope', **k)
BEATS = [
 dict(s=0, place='hall', shots=[dict(size='EWS', focus='hoist', who=dict(otis=otis('proud', look='away'), cutter=cutter('anticipation')), crowd=dict(CROWD, expr='worried'), event='a man stands on a raised platform in a great glass hall while a second man lifts an axe beside his rope', understand='someone is about to do something dangerous on purpose'),
   dict(at='ordered', size='TWO', who=dict(otis=otis('point', look='cutter'), cutter=cutter('anticipation')), event='Otis points at the rope and the cutter holds his axe ready', understand='he gives the order himself')]),
 dict(s=1, shots=[dict(size='MS', name='faces', focus='crowd', crowd=dict(CROWD, do='gasp', expr=['worried', 'shock', 'surprised']), angle='front', event='faces in the crowd look up and nobody moves', understand='the danger is real to them'),
   dict(at='hoist', place='warehouse', size='LOW', focus='bad', who=dict(hand=dict(do='react', look='bad')), craft=['dutch_angle', 'muted_memory'], event='the rope parts and the loaded platform falls past a worker who throws himself back', understand='what a broken rope means')]),
 dict(s=2, place='warehouse', shots=[dict(size='WS', focus='bad', state=dict(bad=dict(p=.16, load=5)), who=dict(hand=dict(do='gasp', look='bad')), craft=['muted_memory'], event='the platform lies smashed under burst crates and the worker stares at it', understand='nobody would survive this')]),
 dict(s=3, place='hall', shots=[dict(size='MCU', who=dict(otis=otis(expr='smirk', look='away')), event='Otis looks out over the hall with a small smile', understand='he knows something they do not'),
   dict(at='built', size='OTS', focus='otis', angle='behind', who=dict(otis=otis(look='away')), crowd=dict(CROWD), event='from behind his shoulder the whole crowd looks up at him', understand='they see a man and a rope, not the device')]),
 dict(s=4, shots=[dict(size='CU', focus='hoist.spring', name='spring', event='the bowed spring sits on the crossbeam with the rope pulling at its middle', understand='this is the hidden device')]),
 dict(s=5, shots=[dict(size='ECU', focus='hoist.clamp', move='tilt', event='the tight rope pulls the middle of the spring up and holds it bent', understand='rope tight means spring bent'),
   dict(at='rails', size='ECU', focus='hoist.pawl', name='catch', event='iron teeth run up the rail and the red catch waits beside them', understand='there is something to bite into')]),
 dict(s=6, shots=[dict(size='MS', who=dict(cutter=cutter('main', expr='angry')), event='the cutter swings the axe down toward the rope', understand='no way back')]),
 dict(s=7, shots=[dict(size='MCU', state=dict(hoist=dict(rope='cut')), craft=['smash_cut'], who=dict(cutter=cutter('contact', expr='angry')), event='the axe goes through and the rope ends spring apart', understand='it is done'),
   dict(at='platform', size='WS', focus='otis', who=dict(otis=otis('drop:main', look='away')), crowd=dict(CROWD, do='gasp', expr='shock'), event='the platform drops and Otis lifts off the boards', understand='he is falling'),
   dict(at='inches', size='MS', state=dict(hoist=dict(p=4.83)), who=dict(otis=otis('drop:contact', look='away')), event='the platform stops dead and he lands with bent knees', understand='it held')]),
 dict(s=8, shots=[dict(size='ECU', same='catch', focus='hoist.pawl', event='the same view: the red catch is jammed in the teeth', understand='no rope, no bend, so the catch bites'), dict(at='straight', size='CU', same='spring', focus='hoist.spring', event='the whole spring lies straight with the dead rope hanging loose above it', understand='the spring snapped flat')]),
 dict(s=9, shots=[dict(size='MWS', who=dict(otis=otis('present', expr='happy', look='away')), event='Otis stands up and opens his arms to the people below', understand='he is safe')]),
 dict(s=10, shots=[dict(size='MS', same='faces', focus='crowd', crowd=dict(CROWD, do='cheer', expr=['happy', 'grin']), event='the same people throw up their arms and cheer', understand='fear has turned into trust'),
   dict(at='buildings', place='city', size='LOW', focus='rider', who=dict(rider=dict(do='walk', expr='happy', look='away')), move='tilt', event='glass towers rise over a street as a woman walks past', understand='tall cities followed')]),
 dict(s=11, place='lobby', shots=[dict(size='WS', focus='lift', who=dict(rider=dict(do='walk', look='lift', spot='back')), event='she walks into a waiting lift without a thought', understand='we all do this every day'),
   dict(at='trusting', size='MS', state=dict(lift=dict(open=.42)), who=dict(rider=dict(do='idle', on='lift.cabfloor', look='camera', expr='happy')), angle='front', event='the doors slide shut on her easy smile', understand='his proof is still at work above her head')])]
REFS = [ref(SRC['asme'], 'Elisha Graves Otis (ASME)', '1854', 'New York Crystal Palace', 'wagon spring, ratchet bars, axe, fall of a few inches', 'mechanism of the catch', 'high', 'biographical summary, no drawing', 'professional society'),
        ref(SRC['guinness'], 'First safety elevator (Guinness World Records)', '1854', 'New York Crystal Palace', 'platform, rope cut in public', 'date and event', 'medium', 'short entry', 'secondary'),
        ref(SRC['pbs'], 'They Made America: Elisha Otis (PBS)', '1853-1854', 'New York', 'sabre instead of axe, date 1853', 'shows where sources disagree', 'medium', 'date and tool differ from ASME', 'secondary'),
        ref(SRC['sciam'], 'Hold the Elevator! How Otis\'s Early Systems Worked (Scientific American)', '1854 onward', 'New York', 'working of early Otis hoists', 'mechanism', 'medium', 'blog on archive issues', 'secondary'),
        ref(SRC['ew'], 'Elevator World on the Crystal Palace demonstration', '1854', 'New York', 'disputed details of the show', 'which claims to leave out', 'medium', 'argues against parts of the legend', 'trade press')]
