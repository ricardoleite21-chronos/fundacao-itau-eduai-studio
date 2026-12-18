"""Executa inferência GGUF real e grava uma evidência local reproduzível."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from .demo import sample_brief
from .planning import make_plan
from .providers import GGUFProvider

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", default="examples/llm-real.json")
    args = parser.parse_args()
    path = Path(args.model)
    with path.open("rb") as file:
        digest = hashlib.file_digest(file,"sha256").hexdigest()
    started = time.perf_counter()
    provider = GGUFProvider(path)
    plan = make_plan(sample_brief(), provider)
    import llama_cpp
    evidence = {"model_sha256":digest,"runtime_version":llama_cpp.__version__,
                "elapsed_seconds":round(time.perf_counter()-started,2),
                "status":"draft","model_validation":"JSON e estrutura aceitos; conteúdo requer revisão humana.",
                "plan":plan}
    dest = Path(args.output)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(dest),"elapsed_seconds":evidence["elapsed_seconds"],"engine":plan["engine"]}))

if __name__ == "__main__":
    main()
