import http.server
import threading
import unittest
from datetime import datetime, timedelta, timezone

from timespace_units import (blocks_for, format_ago, format_duration, format_in,
                             format_point_in_time, get_tip_height, human_unit,
                             parse_duration, round_blocks, target_height)
from timespace_units.__main__ import main


class Formatting(unittest.TestCase):
    def test_spec_example(self):
        self.assertEqual(format_duration(timedelta(hours=6)), "about 36 blocks (6 hours)")

    def test_one_block(self):
        self.assertEqual(format_duration(timedelta(minutes=10)), "about 1 block (10 minutes)")

    def test_day_and_week(self):
        self.assertEqual(format_duration(timedelta(days=1)), "about 144 blocks (1 day)")
        self.assertEqual(format_duration(timedelta(days=7)), "about 1,000 blocks (7 days)")

    def test_ago_and_in(self):
        self.assertEqual(format_ago(timedelta(days=3)), "about 430 blocks ago (3 days)")
        self.assertEqual(format_in(timedelta(days=1)), "in about 144 blocks (1 day)")

    def test_long_ranges_round_to_hundreds(self):
        self.assertEqual(round_blocks(4383), 4400)
        self.assertEqual(round_blocks(52596), 52600)
        self.assertEqual(format_duration(timedelta(days=365.25)), "about 52,600 blocks (1 year)")

    def test_rounding_bands(self):
        self.assertEqual(round_blocks(35.6), 36)
        self.assertEqual(round_blocks(432), 430)
        self.assertEqual(round_blocks(1444), 1400)
        self.assertEqual(round_blocks(144), 144)
        self.assertEqual(round_blocks(432), 430)

    def test_human_units(self):
        self.assertEqual(human_unit(90), "1.5 minutes")
        self.assertEqual(human_unit(timedelta(hours=1)), "1 hour")
        self.assertEqual(human_unit(timedelta(days=21)), "3 weeks")
        self.assertEqual(human_unit(timedelta(days=90)), "3 months")

    def test_negative_durations_use_magnitude(self):
        self.assertEqual(blocks_for(timedelta(hours=-1)), 6.0)


class Parsing(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_duration("6h"), timedelta(hours=6))
        self.assertEqual(parse_duration("90m"), timedelta(minutes=90))
        self.assertEqual(parse_duration("2w"), timedelta(weeks=2))
        self.assertEqual(parse_duration("36b"), timedelta(hours=6))

    def test_parse_rejects_junk(self):
        with self.assertRaises(ValueError):
            parse_duration("soon")
        with self.assertRaises(ValueError):
            parse_duration("5 parsecs")


class Heights(unittest.TestCase):
    def test_target_height(self):
        self.assertEqual(target_height(1000, timedelta(hours=1)), 1006)
        self.assertEqual(target_height(1000, timedelta(hours=-1)), 994)

    def test_point_in_time(self):
        now = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
        when = now + timedelta(hours=24)
        out = format_point_in_time(when, 978_652, now=now, tz_label="UTC")
        self.assertEqual(out, "around block 978,796 (Dec 4, ~12 PM UTC)")

    def test_point_in_time_needs_aware_datetimes(self):
        with self.assertRaises(ValueError):
            format_point_in_time(datetime(2026, 1, 1), 1)


class TipLookup(unittest.TestCase):
    def test_lookup_from_configurable_api(self):
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"978652\n" if self.path == "/api/blocks/tip/height" else b"nope"
                self.send_response(200 if body != b"nope" else 404)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            api = f"http://127.0.0.1:{srv.server_port}/api"
            self.assertEqual(get_tip_height(api), 978_652)
            self.assertEqual(main(["--height", "--api", api]), 0)
        finally:
            srv.shutdown()
            srv.server_close()


class Cli(unittest.TestCase):
    def test_cli_duration(self):
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(["6h"])
        self.assertEqual(buf.getvalue().strip(), "about 36 blocks (6 hours)")


if __name__ == "__main__":
    unittest.main()
