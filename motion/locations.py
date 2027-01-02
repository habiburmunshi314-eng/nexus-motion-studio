"""Track story geography separately from the foreground subject."""
import re,hashlib
PLACES={
 'pyramid':r'pyramids?|piramid|giza|misr|egypt',
 'desert':r'desert|registaan|registan|sahara|dunes?|ret ke teele',
 'ice':r'icebergs?|glaciers?|antarctic\w*|arctic|baraf|barf\w*|snow\w*|ice wall|hima?lay\w*',
 'city':r'city|cities|shehar|shahar|shaher|shahr|nagar|skyscrapers?|buildings?|skyline|metropolis|marketplace|busy market|market|bazaar|station|mela|crowded street',
 'village':r'village|gaon|gaav|gaanv|gaao?n|kasba',
 'library':r'library|libraries|kitabghar|bookshelves|pustakalaya',
 'mountain':r'mountains?|pahad\w*|pahaad\w*|valley|ghati',
 'forest':r'forest|jungle|jungal|woods|jangal|cedar|ped|trees?|woods|rainforest|van',
 'sea':r'samund[ae]r|samudra|ocean|sea|coast|sagar|waves?|leh?re?in|lahar\w*',
 'space':r'space|antariksh|galaxy|universe|orbit|stars?|taare|taaron|cosmos|brahmand',
 'room':r'kamra|kamre|room|desk|table|mez'
}
ACTIONS={'plane':r'airplane|aeroplane|plane|aircraft|hawai jahaz|hawaai jahaaz|viman|vimaan|flight',
 'ship':r'ships?|boats?|naav|kashti|samundari jahaz|jahaz|jahaaz',
 'blackhole':r'black ?hole|kaala chhed',
 'book':r'kitaab\w*|kitab\w*|books?'}
NEW={'pyramid','ice','desert','village','city','library','mountain'}
LAND={'city','village','desert','ice','pyramid','mountain','forest'}
def contains(s,p):
 return re.search(r'\b(?:'+p+r')\b',s,re.I)
def positive(s,p):
 return contains(s,p) and not contains(s,r'(?:no|without|bina)\s+(?:a |the )?(?:'+p+r')|(?:'+p+r')\s+(?:bhi |bilkul |kahin )?(?:nahi|nahin|nhi)')
def split(s):
 # Split a transition before assigning one backdrop per shot.
 chunks=re.split(r'(?<=[,;])\s+|\s+(?=(?:phir|fir|then|uske baad|aur phir)\s+)',s,flags=re.I)
 out=[]
 for x in chunks:
  if out and (len(out[-1].split())<2 or not any(positive(x,p) for p in [*PLACES.values(),*ACTIONS.values(),r'truck|gaadi|saucer|satellite'])):out[-1]+=' '+x
  else:out.append(x)
 return out
def seed(raw,key):return int.from_bytes(hashlib.sha256((raw.strip()+'|'+key).encode()).digest()[:4],'big')
def arrange(raw,shots):
 location=None;last=None;light='twilight';visits={}
 for q in shots:
  s=q.pop('clause');forced=q.pop('forced');n=q['scene']
  place=next((k for k,p in PLACES.items() if positive(s,p)),None)
  act=next((k for k,p in ACTIONS.items() if positive(s,p)),None)
  if forced in PLACES:place=forced
  if q.get('road_vehicle'):place='mountain';light='day'
  if q.get('ocean_route'):place='sea';light='day'
  if q.get('waterfall_route'):place='mountain';light='day'
  if q.get('steam_rail'):place='mountain';light='day'
  if q.get('windmill_route'):place='mountain';light='day'
  if q.get('autumn_route'):place='forest';light='day'
  if q.get('rain_route'):place='forest';light='day'
  if q.get('rbc_route'):place='card';light='day'
  if q.get('volcano_route'):place='mountain';light='twilight'
  if q.get('medaka_route'):place='freshwater';light='day'
  if q.get('rocketbox_clip'):place='forest';light='day'
  if q.get('market_cloth_route'):place='city';light='day'
  if q.get('civilian_aircraft'):place='mountain';light='day'
  if q.get('city_bus'):place='city';light='day'
  if q.get('civilian_ferry'):place='sea';light='day'
  if q.get('sailing_yacht'):place='sea';light='day'
  if q.get('orbital_visual'):place='space';light='day'
  if q.get('bicycle_route'):place='mountain';light='day'
  if q.get('carriage_route'):place='mountain';light='day'
  if q.get('articulated_truck_route'):place='mountain';light='day'
  # Exact fictional fort starts a new geographic world, not the previous landscape.
  if q.pop('_fort_request',False) or q.pop('_library_request',False):place='card';light='day'
  if contains(s,'night|raat|andhera|midnight'):light='night'
  elif contains(s,'morning|subah|din|daylight|sunrise') or q.get('interior_day') or q.get('stationary_track'):light='day'
  elif contains(s,'shaam|sunset|evening') or q.get('quiet_city') or q.get('dune_illustration'):light='twilight'
  if place:location=place
  if contains(s,'ruk gayi|ruk gaya|ruk gai|ruk gyi|stop|stops|halted'):q['parked']=True
  if not forced:
   if place and last in ("truck","plane","walk","disc") and contains(s,"woh|wo|it|usne") and n in ("card","forest","road","sea"):n=last
   if act and n not in ('disc','satellite'):n=act
   elif place and n in ('card','road','forest','sea','space'):n=place
   elif n=='card' and last and re.match(r'^(?:woh|wo|yeh|usne|wahan|it|there|phir woh)\b',s,re.I) and not contains(s,'nahi|nahin|without|no'):
    n=last
  if n in ('satellite','blackhole','space'):location='space'
  elif n=='ship':location='sea'
  elif n in ('book','library'):location='library'
  elif n in ('room','letter'):location='room'
  elif n in ('walk','truck','disc','house','road') and location not in LAND:location='forest'
  elif n=='plane' and location not in LAND|{'sea'}:location='mountain'
  elif n=='forest' and not place and location in NEW and location!='library':n=location
  if n in PLACES:location=n
  if n=='truck' and not forced and contains(s,'gaadi nahi|truck nahi|car nahi|truck gayab|gaadi gayab'):n='card'
  key=location or n
  idx=visits.get(key,0);visits[key]=idx+1
  q.update(scene=n,location=key,layout=seed(raw,key),camera=['push','arc','pull'][idx%3],light=light,
           action='sink' if n=='ship' and contains(s,r'doob\w*|dub\w*|sink\w*') and not contains(s,'nahi|nahin|not') else 'default')
  if n in ('space','satellite','blackhole','room','letter','library','book','wheel','card'):q['wet']=False
  last=n if n!='card' else None
 return shots
