import unittest,copy
import check
class MetadataBenchmark(unittest.TestCase):
    def setUp(self):
        self.data=check.load('cases.json')
        self.p=check.load('probe_results.json')
        self.c=check.load('commons_exact.json')
        self.v=check.load('alaska_versions.json')
    def run_check(self): return check.validate(self.data,self.p,self.c,self.v)
    def test_clean(self): self.assertEqual(self.run_check(),{'image':14,'video':14})
    def test_no_approval(self):
        self.data['story_approved']=True
        with self.assertRaises(AssertionError): self.run_check()
    def test_no_ready_asset(self):
        self.data['cases'][0]['image']['edit_ready']=True
        with self.assertRaises(AssertionError): self.run_check()
    def test_no_counting_missing(self):
        self.data['cases'][4]['image']['discovery']='catalogue_exact'
        with self.assertRaises(AssertionError): self.run_check()
    def test_quality_history(self):
        self.v[1]['height']=609
        with self.assertRaises(AssertionError): self.run_check()
if __name__=='__main__':unittest.main()
