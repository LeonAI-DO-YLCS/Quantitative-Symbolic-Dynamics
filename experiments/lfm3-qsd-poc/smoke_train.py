"""P0 smoke test: 20 LoRA steps on a few QSD Horn items. Usage: smoke_train.py <horn_curriculum.jsonl>. Writes results/p0_smoke.json."""
import json, pathlib, sys, time
import torch
from datasets import Dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

MODEL = r"C:\LeonAI-DO\AI MODELS\bin\LiquidAI\LFM3-1.7B"
tok = AutoTokenizer.from_pretrained(MODEL)
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
prompt = lambda q: tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
data = Dataset.from_list([{"prompt": prompt(r["question"]), "completion": f"{r['answer']}<|im_end|>\n"} for r in rows])

model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda", trust_remote_code=True)
lora = LoraConfig(r=16, lora_alpha=16, lora_dropout=0.0, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "in_proj", "out_proj", "w1", "w2", "w3"])
cfg = SFTConfig(output_dir=".tmp-smoke", max_steps=20, per_device_train_batch_size=1, gradient_accumulation_steps=8,
                learning_rate=1e-4, max_length=1024, bf16=True, logging_steps=1, save_strategy="no", report_to="none", seed=0)
trainer = SFTTrainer(model=model, args=cfg, train_dataset=data, processing_class=tok, peft_config=lora)
torch.cuda.reset_peak_memory_stats()
t0 = time.time()
trainer.train()
losses = [h["loss"] for h in trainer.state.log_history if "loss" in h]
out = {"steps": trainer.state.global_step, "seconds": round(time.time() - t0, 1),
       "peak_vram_mib": round(torch.cuda.max_memory_allocated() / 2**20), "first_loss": losses[0], "last_loss": losses[-1],
       "all_finite": all(map(lambda x: x == x and abs(x) != float("inf"), losses)),
       "trainable_params": sum(p.numel() for p in trainer.model.parameters() if p.requires_grad), "items": len(rows),
       "sample_tokens": tok.convert_ids_to_tokens(tok(data[0]["prompt"] + data[0]["completion"])["input_ids"][:3])}
pathlib.Path("results").mkdir(exist_ok=True)
pathlib.Path("results/p0_smoke.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
