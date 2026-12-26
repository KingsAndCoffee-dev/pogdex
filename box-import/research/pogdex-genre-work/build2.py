import json,re,collections
base=json.load(open('cand4.json'))
drop={105,179,89,2,5,21,23,27,38,40,68,76,77,78,83,109,112,113,114,115,128,131,132,135,137,139,144,147,148,149,163,175,176,184,186,187,188,202,210,216,218,219,221,223,225,227,245,246,247,250,253,258,260,263,265,266,267,268,274,278,280,284,285,290,291,300,304,305}
terms=[x for i,x in enumerate(base) if i not in drop]
CHESS='https://support.chess.com/en/articles/8572705-how-are-moves-classified-what-is-a-blunder-or-brilliant-etc'
TMUSIC='https://legal.twitch.com/en/legal/music/20231407/'
YTREUSE='https://support.google.com/youtube/answer/1311392'
TCG='https://safety.twitch.tv/articles/en_US/Knowledge/Community-Guidelines'
def H(term,meaning,cap,cat,genres,sig,w,tone='hype',fresh='evergreen',flags=(),sources=(),ver='unverified',notes=None):
    return dict(term=term,meaning=meaning,example_caption=cap,category=cat,genres=genres,signal_type=sig,clip_weight=w,tone=tone,freshness=fresh,flags=list(flags),sources=[dict(label=a,url=b) for a,b in sources],verification=ver,notes=notes or {})
hand=[
H('blunder','A move that badly worsens your position, usually giving away material or the game. Streamers say it when a mistake swings the whole game.','He saw the queen hang and still played it. Blunder of the year.','genre_jargon',['chess'],'fail',4,'funny',sources=[('Chess.com Help: How are moves classified?',CHESS)],ver='verified'),
H('brilliant move','Chess.com label for a strong, hard-to-find move that is best or nearly best and usually involves a sound sacrifice. Streamers shout it when a game turns on one idea.','Brilliant move out of nowhere, chat lost it.','genre_jargon',['chess'],'skill_play',5,sources=[('Chess.com Help: How are moves classified?',CHESS)],ver='verified'),
H('great move','Chess.com label for a move that is a clear step above the others, such as the only move that holds or wins. Often called out with relief or admiration.','The only move, and he found it. Great move.','genre_jargon',['chess'],'skill_play',4,sources=[('Chess.com Help: How are moves classified?',CHESS)],ver='verified'),
H('inaccuracy','A small slip that costs a little, not a game-losing error. Mostly background chatter, so it carries little clip weight on its own.','','genre_jargon',['chess'],'context',1,'chill',sources=[('Chess.com Help: How are moves classified?',CHESS)],ver='verified'),
H('miss','In chess review, a move that lets a winning chance slip by. Commentary like "that was a miss" often marks a swing worth clipping.','Missed mate in two. That was a miss.','genre_jargon',['chess'],'fail',3,'sarcastic',flags=['needs_context'],sources=[('Chess.com Help: How are moves classified?',CHESS)],ver='verified'),
H('anyway','A pivot word speakers use to close a tangent and move on. Strong out-point cue: end the clip just before it.','','clip_signal',['any'],'boundary',2,'chill'),
H('moving on','Closes a topic on purpose. Place the clip out-point before it, so the clip ends on the thought, not the transition.','','clip_signal',['any'],'boundary',2,'chill'),
H('so yeah','Trailing filler that marks a finished thought. Cut before it unless it is the punchline itself.','','clip_signal',['any'],'boundary',1,'chill'),
H('back to the game','Streamer returns to gameplay after a chat tangent. Marks the end of a talk segment.','','clip_signal',['gaming_general','just_chatting'],'boundary',2,'chill'),
H('cut that out','The speaker asks for something to be removed. Treat as a strong signal NOT to clip the preceding seconds.','','clip_signal',['any'],'boundary',-4,'caution',flags=['privacy_sensitive']),
H('not for the VOD','Speaker marks the moment as off limits for recordings or clips. Do not clip or publish it.','','clip_signal',['any'],'boundary',-5,'caution',flags=['privacy_sensitive']),
H('blur that','Speaker asks for something on screen (a name, plate, address) to be hidden. Skip this window, or blur before any clip leaves the app.','','clip_signal',['irl_general','irl_travel_walking','irl_shopping_unboxing','irl_driving'],'boundary',-4,'caution',flags=['privacy_sensitive']),
H('brb','Be right back. Dead air follows, so it is an out-point cue and a negative signal for the next minutes.','','clip_signal',['any'],'boundary',-2,'chill'),
H('pulling over','A driving streamer stops the car. Marks a safe break in a driving stream, so it is a good cut point after a tense moment.','','clip_signal',['irl_driving'],'boundary',2,'chill',flags=['safety_sensitive']),
H('you need to see this','Direct hook: the speaker is about to show or say the main thing. Start the clip at or just before it.','','clip_signal',['any'],'setup',4),
H('nobody is ready for this','Teaser that promises a payoff right after. Good in-point for a setup-and-reveal clip.','','clip_signal',['any'],'setup',3),
H("here's where it gets good",'Speaker flags the turn of a story. The payoff is close, so keep the clip running through it.','','clip_signal',['commentary_storytime','podcast_interview','just_chatting'],'setup',4),
H('wait, what','A quick double-take question. Often marks a reveal or a surprise; pair with the line before it for context.','','clip_signal',['any'],'question',3,'funny'),
H("i can't believe that worked",'Disbelief after a plan succeeds. Strong payoff cue in gaming, cooking, and unboxing.','','clip_signal',['any'],'reveal',4),
H('chat is going crazy','The speaker reports a chat spike out loud. A cheap confirmation signal when chat data is not available.','','clip_signal',['any'],'hype',3),
H("here's what happened next",'Story pivot into the result. Keep it, plus the next 10 to 20 seconds, in the clip.','','clip_signal',['commentary_storytime','podcast_interview','just_chatting'],'story_beat',3),
H('number one rule','A teaching hook that promises a single key tip. Works as a clip opener in educational and cooking content.','','clip_signal',['educational','cooking'],'teaching',3,'chill'),
H('i take it back','A comic reversal after a bold claim or prediction. Often the punchline of a setup.','','clip_signal',['any'],'punchline',4,'funny'),
H('world record pace','The runner says the current attempt is on track for a record. High-stakes cue; clip from the split call to the finish or the reset.','','clip_signal',['speedrun'],'hype',5),
H('match point','One point from winning a game or set. Tension cue in fighting games and sports watch-alongs.','','genre_jargon',['fighting','sports_watchalong','sports_playbyplay'],'setup',4),
H('cooking with the camera still rolling','Not used.','', 'clip_signal',['cooking'],'context',1) ,
]
hand=[h for h in hand if h['term']!='cooking with the camera still rolling']
terms+= [x for x in hand]
json.dump(terms,open('final_terms_raw.json','w'),indent=1)
print(len(terms),len(hand))
