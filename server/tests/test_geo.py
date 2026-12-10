"""Geocoding and time zone providers on a fake network (no requests leave the machine)."""
import unittest

from tests import helpers as H
from examrunner import geo


class Net:
    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def get_json(self, url, headers=None):
        self.calls.append((url, headers))
        for prefix, body in self.answers.items():
            if url.startswith(prefix):
                return body
        raise AssertionError(url)


class Geocoders(unittest.TestCase):
    def test_nominatim(self):
        net = Net({"https://nominatim.test/search?": [
            {"display_name": "Seattle, King County, Washington, United States", "lat": "47.6038321", "lon": "-122.330062",
             "address": {"country_code": "us"}}]})
        g = geo.Nominatim("https://nominatim.test", "matrixconformity-tests", net, min_interval_s=0)
        r = g.search("Seattle")
        self.assertEqual((r[0]["lat"], r[0]["lon"], r[0]["country_code"]), (47.603832, -122.330062, "US"))
        url, headers = net.calls[0]
        self.assertIn("format=jsonv2", url)
        self.assertEqual(headers["User-Agent"], "matrixconformity-tests")

    def test_nominatim_needs_user_agent(self):
        with self.assertRaises(geo.GeoError):
            geo.Nominatim("https://nominatim.test", None)

    def test_google(self):
        net = Net({geo.GoogleGeocoder.URL: {"status": "OK", "results": [
            {"formatted_address": "Mumbai, Maharashtra, India", "geometry": {"location": {"lat": 19.076, "lng": 72.8777}},
             "address_components": [{"short_name": "IN", "types": ["country", "political"]}]}]},
            geo.GoogleTZ.URL: {"status": "OK", "timeZoneId": "Asia/Kolkata"}})
        r = geo.GoogleGeocoder("k", net).search("Mumbai")
        self.assertEqual(r[0]["country_code"], "IN")
        self.assertEqual(geo.GoogleTZ("k", net).zone(r[0]), "Asia/Kolkata")
        bad = Net({geo.GoogleGeocoder.URL: {"status": "REQUEST_DENIED"}})
        with self.assertRaises(geo.GeoError):
            geo.GoogleGeocoder("k", bad).search("x")

    def test_static(self):
        g = geo.StaticGeocoder.from_file(H.PLACES)
        self.assertEqual(g.search("bombay")[0]["tz"], "Asia/Kolkata")
        self.assertEqual(g.search("nowhere"), [])

    def test_timezonefinder(self):
        try:
            tz = geo.TimezoneFinderTZ()
        except geo.GeoError:
            self.skipTest("timezonefinder not installed")
        self.assertEqual(tz.zone({"lat": 47.6, "lon": -122.3}), "America/Los_Angeles")
        self.assertEqual(tz.zone({"lat": -33.87, "lon": 151.21}), "Australia/Sydney")


if __name__ == "__main__":
    unittest.main()
