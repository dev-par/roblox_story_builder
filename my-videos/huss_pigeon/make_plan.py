"""Generates bounce/clips/huss_pigeon/plan.json from the script words (run with the project's venv python)."""
import json, sys
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bounce", "clips", "huss_pigeon") + os.sep   # the clip folder the engine reads (bounce/clips is not tracked by git)
words = open(ROOT + "script.txt", encoding="utf8").read().split()
counts = [11, 6, 4, 5, 7, 6, 4, 9, 6, 13, 4, 5, 10, 9, 11, 7, 4, 7, 16, 7, 7, 9, 12]
assert sum(counts) == len(words) == 179, (sum(counts), len(words))

PIG = dict(style="pigeon", scale=0.65)
def pig(id, at, **kw):
    d = dict(id=id, at=at, **PIG); d.update(kw); return d
def f(who, face, at): return {"who": who, "do": "face", "face": face, "at": at}
def talk_burst(who, ws):          # mouth open on each word in ws, closed in between
    out = []
    for w in ws:
        out += [f(who, "talk", "w%d" % w), {"who": who, "do": "nod", "at": "w%d+0.03" % w}, f(who, "happy", "w%d+0.2" % w)]
    return out

B = []
def beat(**kw): B.append(kw)

# 0 hook: Mr. Dunn sprints across the front of class, kids chant HUSS, poof, pigeon
beat(set="classroom", place={"dunn": [-9, -1.5, -90], "leo": [-3.5, 3, 10], "mia": [3.5, 3, -10]},
     do=[{"who": "dunn", "do": "run", "to": [3, -1.5], "at": 0},
         *talk_burst("mia", [3]), f("leo", "worried", "w3"),
         {"who": "dunn", "do": "turkey", "id": "pg", "at": "w9"},
         {"who": "leo", "do": "shock", "at": "w9"}, {"who": "mia", "do": "shock", "at": "w9+0.05"}],
     turkeys=[pig("pg", "dunn", walk=[["w9+0.4", 7, -1.5]], pecks=["w10"])],
     sfx=[["huss", "w3", 0.8]], life=[0, 2])
# 1 Mr. Dunn found out during math
beat(set="classroom", place={"dunn": [0, -1.5, 0], "leo": [-4, 3, 15], "mia": [4, 3, -15]},
     do=[{"who": "dunn", "do": "pose", "pose": "hold_forward", "face": "happy", "at": 0},
         {"who": "dunn", "do": "nod", "at": "w3"}, f("leo", "sus", 0), f("mia", "happy", 0)], life=[0, 2])
# 2 Huss. Huss. Huss. Poof.
beat(set="classroom", place={"dunn": [0, -1.5, 0], "leo": [-4, 3, 15], "mia": [4, 3, -15]},
     do=[*talk_burst("mia", [0, 1, 2]), f("dunn", "worried", "w2"),
         {"who": "dunn", "do": "turkey", "id": "pg", "at": "w3"},
         {"who": "leo", "do": "shock", "at": "w3+0.05"}, {"who": "mia", "do": "shock", "at": "w3+0.1"}],
     turkeys=[pig("pg", "dunn", pecks=["w3+0.6"])], sfx=[["huss", "w0", 0.8]], life=[0, 2])
# 3 He flapped out the window
beat(set="classroom", place={"leo": [-4, 3, 15], "mia": [4, 3, -15]},
     do=[f("leo", "shock", 0), f("mia", "shock", 0), {"who": "leo", "do": "look", "turn": 40, "at": "w1"}],
     turkeys=[pig("pg", [2, -1.5, 90], walk=[["w0", -15, -1]], speed=9.0,
                  z_keys=[["w1+0.3", 0], ["w4", 5.5]], scale_keys=[["w4", 1], ["w4+0.5", 0.05]])],
     life=[0, 2])
# 4 Now every kid in school says it
beat(set="school_hall", place={"mia": [0, 0.5, 0], "leo": [-5, 2.5, 20]},
     do=[*talk_burst("mia", [5]), f("leo", "worried", 0)], sfx=[["huss", "w5", 0.55]], life=[6, 2])
# 5 Before tests. Before homework. Before Mondays.
beat(set="school_hall", place={"mia": [0, 0.5, 0], "leo": [-5, 2.5, 20]},
     do=[{"who": "mia", "do": "hold", "item": "homework", "at": "w2", "until": "w5"},
         *talk_burst("mia", [0, 2, 4]), f("leo", "worried", 0)], life=[5, 2])
# 6 Teachers were vanishing everywhere (pigeons all over the hall)
beat(set="school_hall", place={"leo": [0, 3, 0]},
     do=[f("leo", "shock", 0), {"who": "leo", "do": "look", "turn": -30, "at": "w2"}],
     turkeys=[pig("p1", [-5, 0.5, 60], pecks=["w0", "w2"]), pig("p2", [3.5, 1, -120], walk=[["w1", 8, 0.5]]),
              pig("p3", [9, -1, 200], pecks=["w1"])], life=[3, 2])
# 7 I'm Leo, the one kid who can't say it
beat(set="school_hall", place={"leo": [0, 0.5, 0], "mia": [5, -0.5, -90]},
     do=[f("leo", "sad", 0), *talk_burst("mia", [4])], sfx=[["huss", "w4", 0.45]], life=[5, 2])
# 8 My mouth always comes out hush
beat(set="school_hall", place={"leo": [0, 0.5, 0]},
     do=[f("leo", "talk", "w1"), {"who": "leo", "do": "nod", "at": "w2"}, f("leo", "worried", "w5")], life=[3, 1])
# 9 My mom teaches third grade. My best friend Mia dared her whole class.
beat(set="classroom", place={"mom": [0, -1.5, 0], "mia": [-5, 3, 30], "leo": [4, 3, -20]},
     do=[{"who": "mom", "do": "pose", "pose": "hold_forward", "face": "happy", "at": 0},
         {"who": "mom", "do": "nod", "at": "w2"}, f("leo", "worried", 0),
         {"who": "mia", "do": "point", "xy": [0, -1.5], "at": "w9"}, f("mia", "evil", "w8")], life=[0, 2])
# 10 Huss. Huss. Huss. Poof.
beat(set="classroom", place={"mom": [0, -1.5, 0], "mia": [-5, 3, 30], "leo": [4, 3, -20]},
     do=[*talk_burst("mia", [0, 1, 2]), f("mom", "worried", "w2"),
         {"who": "mom", "do": "turkey", "id": "pg", "at": "w3"}, {"who": "leo", "do": "shock", "at": "w3+0.05"}],
     turkeys=[pig("pg", "mom", pecks=["w3+0.7"])], sfx=[["huss", "w0", 0.8]], life=[0, 2])
# 11 My mom was a pigeon
beat(set="classroom", place={"mia": [-5, 3, 30], "leo": [4, 3, -20]},
     do=[f("leo", "shock", 0), f("mia", "shock", 0)],
     turkeys=[pig("pg", [0, -1.5, 0], walk=[["w1", 1.5, 0.5]], pecks=["w3"])], life=[0, 2])
# 12 Principal Gale saw it and screamed, round up every pigeon!
beat(set="school_hall", place={"gale": [9, 0.5, 100], "leo": [-3, 2, -60]},
     do=[{"who": "gale", "do": "shock", "at": "w2"}, f("gale", "scream", "w5"),
         {"who": "gale", "do": "point", "xy": [0, -0.5], "at": "w6"}, f("leo", "worried", 0)],
     turkeys=[pig("pg", [0, -0.5, -60], pecks=["w5"])], life=[2, 1])
# 13 She grabbed a net and a very big cage
beat(set="school_hall", place={"gale": [8, 1, 100], "leo": [-3, 2, -60]},
     do=[{"who": "gale", "do": "hold", "item": "net", "at": "w1"}, f("gale", "evil", "w1"), f("leo", "shock", "w6")],
     props=[{"prop": "cage", "name": "cage", "pos": [-6.5, -1.5, 0], "yaw": 25}], life=[2, 1])
# 14 I tried bread. Pigeons love bread. Mom just pecked my hand.
beat(set="school_hall", place={"leo": [-3, 2.5, -40]},
     do=[{"who": "leo", "do": "hold", "item": "bread", "at": "w0", "until": "w10"}, f("leo", "happy", 0),
         f("leo", "pain", "w9")],
     turkeys=[pig("pg", [4, 0, 100], walk=[["w3", -1.6, 2.0]], pecks=["w8"], speed=4.0)], life=[2, 1])
# 15 Mia tried singing. Mom pecked her ear.
beat(set="school_hall", place={"mia": [-2, 1.5, 20]},
     do=[{"who": "mia", "do": "pose", "pose": {"arms.swing": (110, 110), "arms.raise": (14, 14)}, "face": "joy", "at": "w1"},
         *talk_burst("mia", [2]), f("mia", "pain", "w5"), {"who": "mia", "do": "shock", "at": "w5+0.05"}],
     turkeys=[pig("pg", [3.5, 0.5, 100], walk=[["w2", 0.9, 1.5]], pecks=["w4"], speed=4.0)], life=[2, 1])
# 16 The net swung down
beat(set="school_hall", place={"gale": [6, 0.5, 110], "leo": [-4, 2.5, -60]},
     do=[{"who": "gale", "do": "hold", "item": "net", "at": 0}, f("gale", "evil", 0),
         {"who": "gale", "do": "pose", "pose": {"rarm.swing": 150, "rarm.raise": -4}, "at": "w1+0.3"},
         {"who": "gale", "do": "pose", "pose": {"rarm.swing": 25, "rarm.raise": -4}, "at": "w2"}, f("leo", "worried", 0)],
     turkeys=[pig("pg", [0, 0, 90], z_keys=[["w2", 0], ["w3", 3]], hover=0.2)],
     sfx=[["whoosh", "w2", 0.5]], life=[2, 1])
# 17 Mom flew straight up to the ceiling
beat(set="school_hall", place={"gale": [6, 0.5, 110], "leo": [-4, 2.5, -60]},
     do=[{"who": "leo", "do": "look", "nod": -18, "at": "w1"}, f("leo", "shock", "w1"),
         {"who": "gale", "do": "look", "nod": -18, "at": "w1"}],
     turkeys=[pig("pg", [0, 0, 90], z_keys=[["w0", 3], ["w5", 9.5]], hover=0.3)], life=[2, 1])
# 18 That's when I remembered the other rule. Nobody reads it. A hug turns a pigeon back.
beat(set="school_hall", place={"leo": [0, 0.5, 0]},
     do=[{"who": "leo", "do": "look", "nod": -12, "at": "w1"}, f("leo", "sus", "w1"), f("leo", "love", "w11")],
     turkeys=[pig("pg", [2.5, -1, 0], z=8.5, hover=0.35)], sfx=[["ding", "w3", 0.6]],
     not_shown={"hug": "rule being explained; the hug is shown in the next beats"}, life=[2, 1])
# 19 I ran down the hall. I jumped.
beat(set="school_hall", place={"leo": [-12, 0.5, -90]},
     do=[{"who": "leo", "do": "run", "to": [-2.5, 0.5], "at": 0}, {"who": "leo", "do": "jump", "dx": 2.5, "height": 4.5, "at": "w5+0.1"},
         f("leo", "scream", "w5")],
     turkeys=[pig("pg", [2.5, 0.5, 0], z=8.5, hover=0.35)], life=[2, 0])
# 20 I hugged my mom in midair. Poof.
beat(set="school_hall", place={"leo": [-1.5, 0.5, -60], "mom": [1.3, 0.5, 90]},
     do=[{"who": "leo", "do": "jump", "dx": 1.0, "height": 4.5, "at": 0},
         {"who": "mom", "do": "unturkey", "id": "pg", "at": "w3"},
         {"who": "leo", "do": "hug", "to": "mom", "at": "w3+0.15", "face": "love"}],
     turkeys=[pig("pg", [1.3, 0.5, 0], z=6.0, hover=0.3)], life=[2, 0])
# 21 She landed in my arms, holding a red pen
beat(set="school_hall", place={"leo": [-0.7, 0.5, -60], "mom": [0.8, 0.5, 90]},
     do=[{"who": "leo", "do": "hug", "to": "mom", "at": 0, "face": "love"},
         {"who": "mom", "do": "hold", "item": "marker", "at": "w5", "arm": "down"}], life=[2, 0])
# 22 Now when kids say HUSS three times, my mom opens her arms.
beat(set="classroom", place={"mom": [0, -1, 0], "mia": [-5, 3, 30], "leo": [-4.5, 2.5, 20]},
     do=[*talk_burst("mia", [4]), {"who": "mom", "do": "pose", "pose": {"arms.swing": (8, 8), "arms.raise": (78, 78)}, "face": "happy", "at": "w9"},
         {"who": "leo", "do": "walk", "to": [-1.5, 0.3], "at": "w7"},
         {"who": "leo", "do": "hug", "to": "mom", "at": "w11", "face": "love"}],
     sfx=[["huss", "w4", 0.7]], life=[0, 2])

def shot(on, size="medium", height="chest", az=0, at=0, **kw):
    d = {"on": on, "size": size, "height": height, "az": az, "at": at}; d.update(kw); return d
SPOT = lambda x, y: {"x": x, "y": y, "yaw": 0}
OV = {
 0: dict(place={"dunn": [-9, -1.5, -90], "leo": [-7, 2.5, 0], "mia": [7, 2.5, 0]},
         shots=[shot("dunn", height="ground", az=25, follow=True), shot(SPOT(3, -1.5), at="w8")]),
 1: dict(place={"dunn": [0, -1.5, 0], "leo": [-6, 3, 0], "mia": [6, 3, 0]}, shots=[shot("dunn")]),
 2: dict(place={"dunn": [0, -1.5, 0], "leo": [-6, 3, 0], "mia": [6, 3, 0]}, shots=[shot("mia", size="close"), shot(SPOT(0, -1.5), at="w2+0.3")]),
 4: dict(place={"mia": [0, 0.5, 0], "leo": [-5, 2.5, 0]}, life=[3, 1], shots=[shot("mia")]),
 5: dict(place={"mia": [0, 0.5, 0], "leo": [-5, 2.5, 0]}, life=[2, 1], shots=[shot("mia")]),
 6: dict(life=[1, 1]),
 7: dict(place={"leo": [0, 0.5, 0], "mia": [5, -0.5, 0]}, life=[0, 1], shots=[shot("leo")]),
 10: dict(shots=[shot("mia", size="close"), shot(SPOT(0, -1.5), at="w2+0.3")]),
 11: dict(place={"mia": [-6, 3, 0], "leo": [6, 3, 0]}, shots=[shot("leo"), shot(SPOT(0, -1.5), at="w1")]),
 12: dict(place={"gale": [9, 0.5, 20], "leo": [-3, 2, 0]}, shots=[shot("gale", az=15), shot("leo", at="w6")]),
 13: dict(place={"gale": [8, 1, 20], "leo": [-3, 2, 0]}, shots=[shot("gale", az=10), shot("prop:cage", at="w6")]),
 14: dict(turkeys=[pig("pg", [4, 0, 100], walk=[["w3", -0.6, 2.0]], pecks=["w8"], speed=4.0)],
          place={"leo": [-3.2, 2.5, 0]}),
 17: dict(shots=[shot(SPOT(0, 0), size="wide", height="ground", az=0, at=0)]),
 18: dict(place={"leo": [0, 0.5, 0]}, shots=[shot("leo"), shot(SPOT(2.5, -1), height="ground", at="w13")]),
 21: dict(not_shown={"landed": "she is already in his arms when the beat starts (the hug shows it)"}),
 22: dict(place={"mom": [0, -1, 0], "mia": [7, 3, 0], "leo": [-4.5, 1.5, 0]},
          do=[*talk_burst("mia", [4]),
              {"who": "mom", "do": "pose", "pose": {"arms.swing": (8, 8), "arms.raise": (58, 58)}, "face": "happy", "at": "w8"},
              {"who": "leo", "do": "walk", "to": [-4.1, -0.5], "at": "w5"},
              {"who": "leo", "do": "hug", "to": "mom", "at": "w9", "face": "love"}],
          shots=[shot("mom"), shot(["mom", "leo"], az=-10, at="w8")]),
}
for i, o in OV.items():
    B[i].update(o)
assert len(B) == len(counts)
k = 0
for b, n in zip(B, counts):
    b["text"] = " ".join(words[k:k + n]); k += n
    b.setdefault("do", []); b.setdefault("life", [2, 1])
plan = {"cast": {"dunn": "teacher", "leo": "red", "mia": "mia", "mom": "mom", "gale": "principal"}, "beats": B}
# key order: text first
plan["beats"] = [{"text": b.pop("text"), **b} for b in B]
json.dump(plan, open(ROOT + "plan.json", "w"), indent=1)
print("wrote", len(B), "beats")
