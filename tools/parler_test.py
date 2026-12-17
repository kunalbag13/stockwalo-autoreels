"""Free open-source Hindi TTS test (AI4Bharat Indic Parler-TTS) on GitHub CPU. Writes out/parler_<speaker>.wav"""
import os, sys, time
import torch, soundfile as sf
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

MID = "ai4bharat/indic-parler-tts"
model = ParlerTTSForConditionalGeneration.from_pretrained(MID)
tok = AutoTokenizer.from_pretrained(MID)
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
TEXT = ("मूविंग एवरेज मतलब पिछले कुछ दिनों का एवरेज क्लोज़। ट्वेंटी डे एवरेज: लास्ट बीस दिन के क्लोज़ जोड़ो, और बीस से भाग दो। "
        "बस की तरह सोचो: एवरेज लाइन बस है, प्राइस पैसेंजर।")
os.makedirs("out", exist_ok=True)
for spk in sys.argv[1:] or ["Rohit"]:
    desc = (f"{spk} speaks in an energetic, expressive and confident tone at a moderately fast pace, like a YouTube teacher. "
            "The recording is very clear with no background noise.")
    t = time.time()
    d = dtok(desc, return_tensors="pt")
    p = tok(TEXT, return_tensors="pt")
    torch.manual_seed(7)
    audio = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    a = audio.cpu().numpy().squeeze()
    sf.write(f"out/parler_{spk}.wav", a, model.config.sampling_rate)
    print(f"{spk}: {len(a)/model.config.sampling_rate:.1f}s audio in {time.time()-t:.0f}s CPU")
