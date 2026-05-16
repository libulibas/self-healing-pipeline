import os, sys
from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv()
MODEL = "claude-sonnet-4-20250514"

def claude(prompt, system="", max_tokens=2000, tools=None, messages=None):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY (copy .env.example to .env).")
    c = Anthropic(api_key=key)
    kw = dict(model=MODEL, max_tokens=max_tokens,
              messages=messages or [{"role": "user", "content": prompt}])
    if system: kw["system"] = system
    if tools: kw["tools"] = tools
    r = c.messages.create(**kw)
    if tools: return r
    return "".join(b.text for b in r.content if b.type == "text")



import traceback

class SelfHealingPipeline:
    def __init__(self, max_retries=3):
        self.max_retries = max_retries

    def run_step(self, name, fn, *args):
        attempt, code_fn = 0, fn
        while attempt <= self.max_retries:
            try:
                return code_fn(*args)
            except Exception:
                tb = traceback.format_exc()
                print(f"[{name}] failed (attempt {attempt+1}):\n{tb}")
                if attempt == self.max_retries:
                    raise
                fix = claude(
                    f"This Python step raised an error. Return ONLY a corrected "
                    f"Python function body for a function named `patched` taking "
                    f"the same args.\n\nError:\n{tb}", max_tokens=800)
                src = fix.strip().strip("`")
                if src.startswith("python"): src = src[6:]
                ns = {}
                try:
                    exec(src, ns)  # noqa: S102 (intentional self-repair)
                    code_fn = ns.get("patched", code_fn)
                except Exception:
                    pass
                attempt += 1
        return None

if __name__ == "__main__":
    p = SelfHealingPipeline()
    def flaky(xs):  # intentional bug: sums strings
        return sum(xs)
    print(p.run_step("sum", flaky, ["1", "2", "3"]))
