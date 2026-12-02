# Remix audio supaya fokus: SFX diperkecil (relatif ke VO), disaring (tanpa desis tinggi/dengung rendah),
# dan di-"duck" otomatis saat narator bicara. Video tidak dirender ulang (copy).
# Pakai: python3 mix_audio.py <video_lama.mp4> <vo.mp3> <sfx.wav> <gain_sfx_db> <out.mp4>
import json, re, subprocess, sys
vid, vo, sfx, gdb, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
G = (f"[1:a]adelay=200|200,asplit=2[vo][vosc];[2:a]highpass=f=120,lowpass=f=6500,volume={gdb}dB[fx];"
     "[fx][vosc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300:makeup=1[fxd];"
     "[vo][fxd]amix=inputs=2:normalize=0:duration=longest,apad[mix]")
DUR = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid],capture_output=True,text=True).stdout.strip()
def run(extra, final=False):
    fc = G + ";[mix]" + extra + "[a]"
    cmd = ["ffmpeg", "-y", "-hide_banner", "-i", vid, "-i", vo, "-i", sfx, "-filter_complex", fc, "-map", "[a]", "-t", DUR]
    if final: cmd += ["-map", "0:v", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    else: cmd += ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{.*?\}", run("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"), re.S).group(0))
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,volume=1.1dB,alimiter=limit=0.72:attack=3:release=40:level=disabled")
run(ln, True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
s = m[m.rfind("Summary"):]
print("I:", re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1), "| TP:", re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
