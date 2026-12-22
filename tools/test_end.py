"""TEST ONLY (never for the release): a test disc whose Jean's-story slot plays a route's ending + staff credits
on a new game, to check the credits pictures in the game (NOTES.md, "Story scripts").

    python -X utf8 tools/test_end.py NAME nadia      -> test_NAME/ : Jean's ending
    python -X utf8 tools/test_end.py NAME misato     -> test_NAME/ : Misato's ending (her script in Jean's slot)

Then: tools/redux/plans/jean.lua with YM_SECS=900 (Story Mode, Jean, CIRCLE every 4 s)."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import insert
import mes
import build_disc

ROUTES = {"nadia": ("NADIA.MES", "3b 13", 5), "misato": ("MISATO.MES", "3b 1f", 4),
          "noriko": ("TOP.MES", "3b 17", 5), "shinji": ("SINZI.MES", "3b 1b", 4)}


def main(name, route):
    src, flag, last = ROUTES[route]
    members, files = insert.build_all()
    d = bytearray(members[src])

    def swap(n, m):           # the test is rewritten to use Jean's flag (3b 13), the one that is 0 in her slot
        pat = bytes.fromhex("0f 2d 08 " + flag) + bytes([0x30 + n]) + bytes.fromhex("27 03")
        assert d.count(pat) == 1, (n, d.count(pat))
        i = d.find(pat)
        d[i + 3:i + 6] = bytes.fromhex("3b 13") + bytes([0x30 + m])

    swap(0, 15)
    swap(last, 0)
    mes.Mes(bytes(d))
    members["NADIA.MES"] = bytes(d)
    print(build_disc.build(name, members, files))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
