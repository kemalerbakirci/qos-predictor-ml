from __future__ import annotations
import argparse
from .config import ensure_dirs
from .synth import generate as gen_fn
from .train import train_model as train_fn

def main():
    ensure_dirs()
    parser = argparse.ArgumentParser(prog="qos-predictor", description="QoS Predictor pipeline")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("generate", help="Generate synthetic dataset")
    p_gen.add_argument("--n", type=int, default=1000)
    p_gen.add_argument("--seed", type=int, default=42)

    p_train = sub.add_parser("train", help="Train classifier")
    p_train.add_argument("--max-depth", type=int, default=4)
    p_train.add_argument("--seed", type=int, default=42)

    p_rec = sub.add_parser("recommend", help="Recommend QoS for given network stats")
    p_rec.add_argument("--latency", type=float, required=True)
    p_rec.add_argument("--loss", type=float, required=True)
    p_rec.add_argument("--jitter", type=float, required=True)
    p_rec.add_argument("--bandwidth", type=float, required=True)

    args = parser.parse_args()

    if args.cmd == "generate":
        train_p, test_p = gen_fn(args.n, args.seed)
        print(f"[ok] data → {train_p} ; {test_p}")
    elif args.cmd == "train":
        model_p, metrics_p = train_fn(args.max_depth, args.seed)
        print(f"[ok] model → {model_p}\n[ok] metrics → {metrics_p}")
    elif args.cmd == "recommend":
        from .recommend import recommend as rec_fn
        rec_fn(args.latency, args.loss, args.jitter, args.bandwidth)

if __name__ == "__main__":
    main()