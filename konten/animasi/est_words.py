# Timestamp kata PERKIRAAN (untuk set gambar sebelum VO dirender). Diganti words dari ElevenLabs setelah VO.
import json, re, sys
src = open(sys.argv[1]).read()
n = re.search(r"## Narasi.*?```\n(.*?)```", src, re.S).group(1).strip()
t = 0.0; out = []
for para in n.split("\n\n"):
    for w in para.split():
        d = 0.07 + 0.058 * len(re.sub(r"[^\w]", "", w))
        out.append([w, round(t, 3), round(t + d, 3)]); t += d + 0.06
        if w.endswith("..."): t += 0.7
        elif w[-1] in ".?!\"": t += 0.4
        elif w[-1] in ",:": t += 0.18
    t += 0.35
json.dump(out, open("ep01_words.json", "w"))
open("ep01_words.js", "w").write("const WORDS=" + json.dumps(out) + ";")
print(len(out), "kata, ~", round(t, 1), "detik (perkiraan)")
