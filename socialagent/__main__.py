import argparse, sys
from . import reels, safety, config


def main():
    p = argparse.ArgumentParser(prog="socialagent"); s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("test"); r = s.add_parser("reel"); r.add_argument("spec")
    c = s.add_parser("check"); c.add_argument("video"); c.add_argument("--platforms", default="instagram,facebook")
    k = s.add_parser("caption"); k.add_argument("text"); k.add_argument("--tags", default="")
    a = p.parse_args()
    try:
        if a.cmd == "test":
            import unittest; unittest.main(module="tests.test_safety", argv=["x"], exit=True)
        elif a.cmd == "reel":
            safety.backup(); mp4, secs = reels.render(a.spec); print(f"Rendered {mp4} ({secs:.1f}s). Not posted.")
        elif a.cmd == "check":
            safety.check_video_specs(a.video, a.platforms.split(",")); print("Video specs OK:", safety.probe(a.video))
        elif a.cmd == "caption":
            safety.check_caption(a.text, a.tags.split()); print("Caption OK")
    except safety.RuleViolation as e:
        print("RULE VIOLATION:", safety.redact(str(e))); sys.exit(1)


main()
