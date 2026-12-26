import json,re,collections,copy
o=json.load(open('cand.json'))
c2=json.load(open('cand2.json')); c3=json.load(open('cand3.json'))
keep_terms={x['term'] for x in c3}
protect_names={'DMCA','copyright strike','fair use','react','watch party','blind reaction','first time watching','pause and react','IRL stream','backpack stream','stream delay','TTS','cold open','soundbite','hear me out','let me explain','en passant','zugzwang','fork','pin','what am i looking at','tier list','fact check','deep dive','rapid fire','lightning round','walkthrough','cheat sheet','TLDR','ELI5','rabbit hole','awkward silence','form check','deload','sizzle','sear','plating','flip','simmer','mise en place','secret ingredient','it\'s done','check the replay','that\'s a foul','offside','power play','pole position','strikeout','zoning','neutral game','mix-up','plus frames','okizeme','any percent','tarping','high ground','jiggle peek','build order','fog of war','VOD review','subathon','media share','vod review','parasocial','cringe','step by step','quick question','follow-up question','bit extension','pitchy moment','needless to say'}
protect_names={'DMCA','copyright strike','fair use','react','watch party','blind reaction','first time watching','pause and react','IRL stream','backpack stream','stream delay','cold open','soundbite','hear me out','let me explain','en passant','zugzwang','fork','pin','fact check','deep dive','tier list','VOD review','plus frames','neutral game','mix-up','zoning','sizzle','sear','mise en place','secret ingredient','check the replay','power play','pole position','form check','TTS','subathon','rapid fire','lightning round','build order','any percent','fog of war'}
final=[]
for x in c2:
    if x['term'] in keep_terms or x['signal_type']=='boundary' or x['term'] in protect_names:
        final.append(x)
print('base',len(final))
# fixes
for x in final:
    if x['term']=='personal best': x['genres']=['speedrun','irl_outdoors_fishing','irl_fitness_gym']
    if x['term']=='near miss': x['meaning']='A close call on the road, almost a collision. Clip it only if the stream was driven safely; the clip must not reward distracted or reckless driving.'
