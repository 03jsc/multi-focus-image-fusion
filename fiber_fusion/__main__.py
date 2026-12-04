"""Run with python -m fiber_fusion --help."""
import argparse
from .io import demo_images, load_images
from .pipeline import run


def main():
    parser = argparse.ArgumentParser(description="多焦点图像融合与全清晰重建")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="使用明确标注的合成演示图")
    source.add_argument("--inputs", nargs="+", metavar="IMAGE", help="两张或更多已配准图片")
    parser.add_argument("--resize", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"),
                        help="显式缩放到指定宽高；不执行配准")
    parser.add_argument("--output", default="outputs", help="结果目录，默认 outputs")
    parser.add_argument("--levels", type=int, default=4)
    parser.add_argument("--gamma", type=float, default=2.0)
    parser.add_argument("--sigma", type=float, default=2.0)
    parser.add_argument("--serve", action="store_true", help="处理完成后启动本地展示页")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    try:
        images = demo_images() if args.demo else load_images(args.inputs, resize=args.resize)
        report = run(images, args.output, levels=args.levels, gamma=args.gamma,
                     sigma=args.sigma, demo=args.demo)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"错误: {exc}\n")
    print(f"完成：{report['num_images']} 张图片；结果位于 {args.output}")
    print("输入类型：" + ("合成演示图" if args.demo else "用户提供图片"))
    if args.serve:
        from .web import create_app
        create_app(args.output).run(host="127.0.0.1", port=args.port, debug=False)


if __name__ == "__main__":
    main()
