import unittest
from verify_compact_trial import verify_archive,check


class CompactTests(unittest.TestCase):
    def test_unapproved_bytes_never_extract(self):
        for kind in ("gemini-content","classifier-csv"):
            with self.assertRaises(ValueError):verify_archive(kind,b"not approved")

    def test_wrong_receipt(self):
        self.assertFalse(check("classifier-csv",{"comparisons":12,"accepted":8,"rejected":4,"results":[]}))
        self.assertFalse(check("gemini-content",[]))


if __name__=="__main__":unittest.main()
