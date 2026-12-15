"""Tonight's 5 episodes (2026-12-15): castle, snowy village, school, home, park. Emotional endings.
    py scripts/tonight_batch.py   -> writes plan.json + script.txt for each clip
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from quickplan import beat, build  # noqa: E402

C, L, R = (0, 0.5, 0), (-2.5, 0.5, 35), (2.5, 0.5, -35)
RUNIN = (-9, 0.5, -90)

# 1. CASTLE ----------------------------------------------------------------------------------------------------
cc, mv = "castle_courtyard", "medieval_village"
build("kingdom_no_tears", {"kid": "greenhat", "huss": "huss", "king": "mayor", "grandma": "grandma", "baker": "lunchlady"}, [
    beat("In this kingdom, nobody is allowed to cry.", cc, {"huss": RUNIN}, "huss",
         [("huss", "run", (-1, 0.5), 0), ("huss", "face", "angry", "w5")], life=(2, 0), not_shown={"cry": "the rule itself"}),
    beat("If a single tear drops, the castle bell rings and everyone stares.", cc, {"kid": C}, "kid",
         [("kid", "face", "shock", "w5"), ("kid", "look", 25, "w9")], life=(2, 0), not_shown={"drops": "describes the rule", "tear": "describes the rule"}),
    beat("The baker never cries.", mv, {"baker": C}, "baker", [("baker", "face", "smug", 0)], not_shown={"cries": "never happens"}),
    beat("The guards never cry.", cc, {"kid": C}, "kid", [("kid", "pose", "arms_crossed", "w1")], life=(2, 0), not_shown={"cry": "never happens"}),
    beat("Even the king has never cried.", cc, {"king": C}, "king", [("king", "pose", "hips", "w2")], not_shown={"cried": "never happened"}),
    beat("And Huss is the toughest kid in the whole kingdom.", cc, {"huss": C}, "huss",
         [("huss", "pose", "flex_r", "w4"), ("huss", "face", "smug", "w4")], life=(2, 0)),
    beat("He fell flat on his face. No tears.", mv, {"huss": RUNIN}, "huss",
         [("huss", "run", (-1, 0.5), 0), ("huss", "fall", None, "w3")], not_shown={"tears": "none, that is the joke"}),
    beat("He lost the big race. No tears.", cc, {"huss": RUNIN}, "huss", [("huss", "run", (-1, 0.5), 0), ("huss", "face", "angry", "w4")], life=(2, 0), not_shown={"tears": "none, that is the joke"}),
    beat("Every morning, his grandma waved at him from the market.", mv, {"grandma": C}, "grandma",
         [("grandma", "face", "happy", 0), ("grandma", "wave", None, "w4")], life=(2, 0)),
    beat("Then one morning, she wasn't there.", mv, {"huss": C}, "huss", [("huss", "face", "worried", "w3")], life=(1, 0)),
    beat("Huss waited all day.", mv, {"huss": C}, "huss", [("huss", "face", "sad", 0)], life=(0, 0)),
    beat("She never came back.", mv, {"huss": C}, "huss", [("huss", "face", "sad", 0), ("huss", "look", -20, "w2")], life=(0, 0)),
    beat("People said she had moved far away, to a little place by the sea.", mv, {"kid": C}, "kid", [("kid", "face", "sad", 0)], life=(1, 0), not_shown={"sea": "far away, not shown"}),
    beat("Huss never got to say goodbye.", mv, {"huss": C}, "huss", [("huss", "face", "sad", 0)], life=(0, 0)),
    beat("His eyes filled up, and a tear rolled down his face.", cc, {"huss": C}, "huss", [("huss", "face", "cry", 0)], life=(0, 0)),
    beat("The bell rang. Everyone came running.", cc, {"kid": RUNIN}, "kid",
         [("kid", "run", (-1, 0.5), 0), ("kid", "face", "shock", "w3")], life=(3, 1)),
    beat("Then the king walked up and stood right next to him.", cc, {"king": (-6, 0.5, -90), "huss": R}, "king",
         [("king", "walk", (-2.3, 0.5), 0), ("huss", "face", "sad", 0)], life=(0, 0)),
    beat("And the king cried too.", cc, {"king": L, "huss": R}, "king", [("king", "face", "cry", 0), ("huss", "face", "cry", 0)], shots=[{"on": "king", "size": "medium", "height": "chest", "az": -30, "at": 0}, {"on": "huss", "size": "medium", "height": "chest", "az": 30, "at": "w3"}]),
    beat("He said, a tear isn't weakness. It means you loved someone.", cc, {"king": C}, "king", [("king", "face", "sad", 0)], not_shown={"tear": "words"}),
    beat("Now in this kingdom, the bell rings every single day.", cc, {"kid": C}, "kid", [("kid", "face", "happy", "w5")], life=(2, 0)),
    beat("And nobody stares anymore.", cc, {"huss": L, "king": R}, "huss", [("huss", "face", "happy", "w2"), ("king", "face", "happy", "w2")]),
], speedup=1.03)

# 2. SNOWY VILLAGE ----------------------------------------------------------------------------------------------
sv = "snow_village"
build("neil_feels_nothing", {"kid": "greenhat", "neil": "neil", "huss": "huss", "fogg": "fogg"}, [
    beat("In this town, when someone gets hurt, the whole street feels it.", sv, {"kid": RUNIN}, "kid",
         [("kid", "run", (-1, 0.5), 0), ("kid", "face", "shock", "w6")], life=(2, 0)),
    beat("If I trip, the mailman says ouch.", sv, {"fogg": C}, "fogg", [("fogg", "face", "shock", "w5")]),
    beat("Everyone feels everything. Everyone except Neil.", sv, {"neil": C}, "neil", [("neil", "face", "neutral", 0)], life=(2, 0)),
    beat("Huss bumped into him. Nothing.", sv, {"huss": (-6, 0.5, -90), "neil": (1.5, 0.5, 90)}, "huss",
         [("huss", "run", (-1.4, 0.5), 0), ("huss", "fall_back", None, "w3")]),
    beat("He walked into a pole. Nothing.", sv, {"neil": RUNIN}, "neil", [("neil", "walk", (-1, 0.5), 0), ("neil", "fall_back", None, "w4")]),
    beat("He just stood up and said:", sv, {"neil": C}, "neil", [("neil", "get_up", None, 0)],
         sfx=[["meme/nopain", "w5+0.5", 0.55]]),
    beat("The kids called him the Ice Man.", sv, {"huss": L, "kid": R}, "huss", [("huss", "point", (2.5, 0.5), "w3"), ("huss", "face", "smug", 0)]),
    beat("Neil never laughed at jokes. He never cheered at the games.", sv, {"neil": C}, "neil", [("neil", "face", "neutral", 0)], life=(2, 0), not_shown={"games": "just words", "laughed": "he never does"}),
    beat("But one night, I found Neil alone under the lights.", sv, {"neil": C}, "neil", [("neil", "face", "sad", 0)], life=(0, 0)),
    beat("He was crying.", sv, {"neil": C}, "neil", [("neil", "face", "cry", 0)], life=(0, 0)),
    beat("He said, I can't feel pain. But I can't feel happy either.", sv, {"neil": C}, "neil", [("neil", "face", "sad", 0)], life=(0, 0)),
    beat("I just want to feel something.", sv, {"neil": C}, "neil", [("neil", "face", "sad", 0), ("neil", "look", -20, "w3")], life=(0, 0)),
    beat("So I walked over and stood next to him in the snow.", sv, {"kid": (-6, 0.5, -90), "neil": R}, "kid",
         [("kid", "walk", (-2.3, 0.5), 0), ("kid", "face", "sad", 0)], life=(0, 0), shots=[{"on": "kid", "size": "medium", "height": "chest", "az": -30, "at": 0, "follow": True}, {"on": "neil", "size": "medium", "height": "chest", "az": 20, "at": "w6"}]),
    beat("I told him he was my best friend.", sv, {"kid": L, "neil": R}, "kid", [("kid", "face", "happy", "w3")], life=(0, 0)),
    beat("And Neil smiled. For the very first time.", sv, {"neil": C}, "neil", [("neil", "face", "happy", "w2")], life=(0, 0)),
    beat("He said, I felt that.", sv, {"neil": C}, "neil", [("neil", "face", "joy", "w2")], life=(0, 0)),
    beat("His eyes filled up, but this time it was a happy feeling.", sv, {"neil": C}, "neil", [("neil", "face", "cry", 0), ("neil", "face", "happy", "w7")], life=(0, 0)),
    beat("We stood there in the snow for a whole hour.", sv, {"kid": L, "neil": R}, "kid", [("kid", "face", "happy", 0), ("neil", "face", "happy", 0)], life=(0, 0)),
    beat("Now when anyone gets hurt, Neil feels it too.", sv, {"neil": L, "kid": R}, "neil",
         [("neil", "face", "happy", "w4"), ("kid", "face", "happy", "w4")], life=(2, 0)),
    beat("And when anyone smiles, he feels that most of all.", sv, {"neil": C}, "neil", [("neil", "face", "joy", "w4")], life=(2, 0)),
], speedup=1.03, gaps=[("said:", 1.45)])

# 3. SCHOOL ------------------------------------------------------------------------------------------------------
sh, cf, sf = "school_hall", "cafeteria", "school_front"
build("huss_last_place", {"kid": "greenhat", "huss": "huss", "teacher": "teacher", "jax": "jax"}, [
    beat("In this school, your rank floats over your head.", sf, {"huss": RUNIN}, "huss",
         [("huss", "run", (-1, 0.5), 0), ("huss", "face", "smug", "w5")], life=(2, 0)),
    beat("Huss is number one at everything.", sh, {"huss": C}, "huss", [("huss", "pose", "flex_r", "w2")], life=(2, 0), shots=[{"on": "huss", "size": "medium", "height": "chest", "az": 0, "at": 0}, {"on": "huss", "size": "close", "height": "chest", "az": 12, "at": "w3"}, {"on": "huss", "size": "medium", "height": "chest", "az": -15, "at": "w5+0.3"}],
         sfx=[["meme/huss", "w5+0.55", 0.55]]),
    beat("Fastest runner. Best shooter.", sf, {"huss": RUNIN}, "huss", [("huss", "run", (-1, 0.5), 0)]),
    beat("Everyone chants his name in the cafeteria.", cf, {"huss": C}, "huss", [("huss", "face", "joy", "w3")], life=(3, 1)),
    beat("And me? I'm last. Number five hundred.", sh, {"kid": C}, "kid", [("kid", "face", "sad", "w2")], life=(1, 0)),
    beat("My number has never moved. Not once in three years.", sh, {"kid": C}, "kid", [("kid", "face", "sad", 0)], life=(1, 0)),
    beat("Jax laughs at me every single day.", sh, {"jax": L, "kid": R}, "jax", [("jax", "face", "smug", 0), ("jax", "point", (2.5, 0.5), "w3")]),
    beat("One day, Jax took my lunch.", cf, {"jax": L, "kid": R}, "jax", [("jax", "face", "smug", "w3"), ("kid", "face", "sad", "w3")]),
    beat("Huss saw it. He walked over.", cf, {"huss": (-6, 0.5, -90), "jax": R}, "huss", [("huss", "walk", (-2.3, 0.5), "w2"), ("huss", "face", "angry", "w2")]),
    beat("And he shared his lunch with me instead.", cf, {"huss": L, "kid": R}, "huss", [("huss", "face", "happy", "w2"), ("kid", "face", "shock", "w4")]),
    beat("Then the teacher stood up and told us something nobody knew.", sh, {"teacher": C}, "teacher", [("teacher", "face", "neutral", 0)], life=(1, 0)),
    beat("The numbers don't count how good you are.", sh, {"teacher": C}, "teacher", [("teacher", "face", "sad", "w3")], life=(1, 0)),
    beat("They count how many people you helped.", sh, {"teacher": C}, "teacher", [("teacher", "face", "happy", "w4")], life=(1, 0)),
    beat("Huss had helped hundreds.", sh, {"huss": C}, "huss", [("huss", "face", "happy", "w2")], life=(1, 0)),
    beat("He helped everyone, every single day, without telling anyone.", sh, {"huss": C}, "huss", [("huss", "face", "happy", 0)], life=(2, 0)),
    beat("I had never helped anyone.", sh, {"kid": C}, "kid", [("kid", "face", "sad", "w2")], life=(0, 0)),
    beat("So the next day, I helped the new kid find his way.", sh, {"kid": C}, "kid", [("kid", "face", "happy", "w6")], life=(2, 0)),
    beat("And for the first time, my number went up.", sh, {"kid": C}, "kid", [("kid", "face", "joy", "w5"), ("kid", "hop", None, "w7")], life=(1, 0)),
    beat("Huss didn't care about his own number. He just smiled at me.", sh, {"huss": L, "kid": R}, "huss",
         [("huss", "face", "joy", "w8"), ("kid", "face", "joy", "w8")]),
    beat("My number still says four hundred ninety nine. But it's the best number I've ever had.", sh, {"kid": C}, "kid", [("kid", "face", "joy", "w8")], life=(1, 0)),
], speedup=1.05, gaps=[("everything.", 1.8)])

# 4. HOME --------------------------------------------------------------------------------------------------------
bd, dr = "bedroom", "dining_room"
build("light_in_the_window", {"kid": "greenhat", "dad": "dad", "mom": "mom"}, [
    beat("In this town, every time you say I love you, a light turns on.", bd, {"kid": (-6, 0.5, -90)}, "kid", [("kid", "run", (-0.5, 0.5), 0), ("kid", "face", "happy", "w8")]),
    beat("Mom says it at breakfast. The kitchen glows.", dr, {"mom": C}, "mom", [("mom", "face", "happy", 0), ("mom", "wave", None, "w3")], life=(0, 0)),
    beat("My little sister says it to the cat. Her room glows.", bd, {"kid": C}, "kid", [("kid", "face", "happy", "w6")]),
    beat("But Dad never says it. Not once.", dr, {"dad": C}, "dad", [("dad", "face", "neutral", 0)], life=(0, 0)),
    beat("He works late every night. He comes home tired.", dr, {"dad": C}, "dad", [("dad", "face", "sad", "w5")], life=(0, 0)),
    beat("His window is always dark.", bd, {"kid": C}, "kid", [("kid", "face", "sad", "w3")]),
    beat("Every night I look at it before bed, and I hope.", bd, {"kid": C}, "kid", [("kid", "face", "sad", 0)], not_shown={"bed": "in the bedroom set"}),
    beat("I asked Mom why. She just smiled and said, be patient with him.", dr, {"mom": C}, "mom", [("mom", "face", "happy", "w7")], life=(0, 0)),
    beat("On my birthday, Dad missed dinner again.", dr, {"mom": C}, "mom", [("mom", "face", "sad", "w4")], life=(0, 0)),
    beat("I waited by the window until it got really late.", bd, {"kid": C}, "kid", [("kid", "face", "sad", 0)]),
    beat("Then I went to bed sad.", bd, {"kid": C}, "kid", [("kid", "face", "cry", 0)], not_shown={"bed": "in the bedroom set"}),
    beat("Then late at night, Dad came in.", bd, {"dad": (-6, 0.5, -90)}, "dad", [("dad", "walk", (-1, 0.5), 0), ("dad", "face", "sad", "w3")]),
    beat("Dad knelt down next to me and whispered something.", bd, {"dad": L, "kid": R}, "dad", [("dad", "face", "sad", 0)]),
    beat("I love you.", bd, {"dad": C}, "dad", [("dad", "face", "happy", 0)]),
    beat("And every light in the whole house turned on.", bd, {"kid": C}, "kid", [("kid", "face", "shock", "w3")]),
    beat("Then every house around us. Then the whole town.", dr, {"mom": C}, "mom", [("mom", "face", "joy", "w3")], life=(0, 0)),
    beat("Mom told me Dad had been saving it up for years.", dr, {"mom": C}, "mom", [("mom", "face", "happy", "w5")], life=(0, 0)),
    beat("Because he loved me more than one light could hold.", bd, {"dad": L, "kid": R}, "dad",
         [("dad", "face", "happy", "w4"), ("kid", "face", "joy", "w6")]),
    beat("Now our house is the brightest one in town. Dad says it every single night.", dr, {"dad": C}, "dad", [("dad", "face", "happy", "w8")], life=(0, 0)),
], speedup=1.02)

# 5. PARK ---------------------------------------------------------------------------------------------------------
pk, pg = "park", "playground"
build("shadow_sister", {"kid": "greenhat", "nora": "nora", "huss": "huss"}, [
    beat("In this town, your shadow does what you really want to do.", pk, {"kid": RUNIN}, "kid",
         [("kid", "run", (-1, 0.5), 0), ("kid", "face", "shock", "w8")], life=(2, 0)),
    beat("If you want to dance, your shadow dances.", pk, {"kid": C}, "kid", [("kid", "hop", None, "w4"), ("kid", "face", "joy", "w4")], life=(2, 0)),
    beat("Huss's shadow plays basketball all day long.", pk, {"huss": C}, "huss", [("huss", "hop", None, "w3"), ("huss", "face", "joy", "w3")], life=(2, 0)),
    beat("My little sister Nora is shy.", pk, {"nora": C}, "nora", [("nora", "face", "worried", "w3")], life=(1, 0)),
    beat("She never talks to anyone.", pk, {"nora": C}, "nora", [("nora", "face", "sad", "w2"), ("nora", "look", -20, "w3")], life=(1, 0)),
    beat("But her shadow always reaches toward the other kids on the playground.", pk, {"nora": C}, "nora", [("nora", "face", "sad", "w6")], life=(0, 0)),
    beat("Every day, she sits alone on the bench and watches.", pk, {"nora": C}, "nora", [("nora", "sit", "bench1", 0), ("nora", "face", "sad", "w4")], life=(1, 0), shots=[{"on": "nora", "size": "wide", "height": "chest", "az": 0, "at": 0}, {"on": "nora", "size": "medium", "height": "chest", "az": 10, "at": "w5"}]),
    beat("I never noticed. I was always busy with my friends.", pk, {"kid": C}, "kid", [("kid", "face", "happy", 0)], life=(1, 0)),
    beat("One evening, I followed her shadow.", pg, {"kid": C}, "kid", [("kid", "face", "worried", "w2")], life=(1, 0)),
    beat("It wasn't reaching for the kids.", pg, {"kid": C}, "kid", [("kid", "face", "confused", "w3")], life=(1, 0)),
    beat("It was reaching for me.", pg, {"kid": C}, "kid", [("kid", "face", "shock", "w3")], life=(0, 0)),
    beat("All this time, she just wanted her big brother to play with her.", pg, {"nora": C}, "nora", [("nora", "face", "sad", 0)], life=(0, 0)),
    beat("And I was always too busy.", pg, {"kid": C}, "kid", [("kid", "face", "cry", 0)], life=(0, 0)),
    beat("My chest felt really heavy.", pg, {"kid": C}, "kid", [("kid", "face", "sad", 0)], life=(0, 0)),
    beat("So I walked over and held out my hand.", pk, {"kid": (-6, 0.5, -90), "nora": (3.2, 0.5, -35)}, "kid", [("kid", "walk", (-2.3, 0.5), 0)], shots=[{"on": "kid", "size": "medium", "height": "chest", "az": -25, "at": 0, "follow": True}, {"on": "nora", "size": "medium", "height": "chest", "az": 0, "at": "w6"}]),
    beat("Nora looked up and smiled.", pk, {"kid": L, "nora": R}, "nora", [("nora", "face", "happy", "w2")]),
    beat("We played until the sun went down.", pk, {"kid": L, "nora": R}, "kid",
         [("kid", "hop", None, "w2"), ("nora", "hop", None, "w3"), ("kid", "face", "joy", 0), ("nora", "face", "joy", 0)], life=(0, 0)),
    beat("And for the first time, her shadow just stood still next to her.", pk, {"nora": C}, "nora", [("nora", "face", "joy", "w6")], life=(0, 0)),
    beat("Because it finally had everything it wanted.", pk, {"kid": L, "nora": R}, "nora", [("nora", "face", "happy", 0), ("kid", "face", "happy", "w3")]),
    beat("Now every day after school, there are two shadows on the playground, side by side.", pg, {"kid": L, "nora": R}, "kid", [("kid", "face", "joy", 0), ("nora", "face", "joy", 0)], life=(0, 0), shots=[{"on": "kid", "size": "medium", "height": "chest", "az": 0, "at": 0}, {"on": "nora", "size": "medium", "height": "chest", "az": 15, "at": "w5"}, {"on": "kid", "size": "close", "height": "chest", "az": -10, "at": "w11"}]),
], speedup=1.02)
