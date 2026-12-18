import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dashboard import SourceError, summarise
# Test fixture only, labelled.
I={"data":[{"from":"a","to":"b","intensity":{"forecast":100,"actual":120,"index":"moderate"}}]}
G={"data":{"generationmix":[{"fuel":"wind","perc":40},{"fuel":"gas","perc":60}]}}
class T(unittest.TestCase):
    def test_summary(self):
        r=summarise(I,G); self.assertEqual(r["forecast_error_gco2_kwh"],20); self.assertEqual(r["renewable_share_percent"],40)
    def test_drift(self):
        with self.assertRaises(SourceError): summarise({},G)
if __name__=="__main__": unittest.main()
