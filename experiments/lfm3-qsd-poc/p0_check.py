"""P0 checks without the GPU: versions, CUDA visibility, chat template, LoRA target names. Writes results/p0_check.json."""
import collections, json, pathlib, sys
import peft, torch, transformers, trl
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = sys.argv[1] if len(sys.argv) > 1 else r"C:\LeonAI-DO\AI MODELS\bin\LiquidAI\LFM3-1.7B"
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "in_proj", "out_proj", "w1", "w2", "w3"]  # Liquid cookbook list

tok = AutoTokenizer.from_pretrained(MODEL)
chat = [{"role": "user", "content": "Is X required before Y?"}, {"role": "assistant", "content": "yes"}]
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cpu", trust_remote_code=True)
linear = collections.Counter(n.rsplit(".", 1)[-1] for n, m in model.named_modules() if isinstance(m, torch.nn.Linear))
out = {
    "versions": {"python": sys.version.split()[0], "torch": torch.__version__, "cuda_build": torch.version.cuda,
                 "transformers": transformers.__version__, "trl": trl.__version__, "peft": peft.__version__},
    "cuda_available": torch.cuda.is_available(),
    "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    "model_class": type(model).__name__, "parameters": model.num_parameters(),
    "template_prompt_no_think": tok.apply_chat_template(chat[:1], tokenize=False, add_generation_prompt=True, enable_thinking=False),
    "template_full_no_think": tok.apply_chat_template(chat, tokenize=False, enable_thinking=False),
    "linear_layer_names": dict(linear),
    "lora_targets_found": {t: linear.get(t, 0) for t in TARGETS},
}
assert all(out["lora_targets_found"].values()), out["lora_targets_found"]
pathlib.Path("results").mkdir(exist_ok=True)
pathlib.Path("results/p0_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
