import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import r2_maintenance as r2

class R2MaintenanceTest(unittest.TestCase):
    def test_exact_unregistered_key(self):
        key = "content/countries/test/photo.jpg"
        self.assertEqual(r2.validate_delete(key, key, {"objects": {}}), key)

    def test_rejects_registered_or_malformed(self):
        registry = {"objects": {"protected.jpg": {}}, "sources": {"protected2.webp": {}}}
        for key in ["protected.jpg", "protected2.webp", "../bad.jpg", "folder/*.jpg", "folder//a.jpg", "/a.jpg", "folder", "x.txt", "x\n.jpg"]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                r2.validate_delete(key, key, registry)
        with self.assertRaises(ValueError):
            r2.validate_delete("a.jpg", "b.jpg", registry)

    def test_probe_only_exact_unique_key(self):
        operations = []
        payload = None
        def fake_call(*args, capture=False):
            nonlocal payload
            operations.append(args)
            if args[0] == "copyto":
                payload = Path(args[1]).read_bytes()
            elif args[0] == "cat":
                return payload
        with patch.object(r2, "call", side_effect=fake_call):
            r2.probe()
        self.assertEqual([a[0] for a in operations], ["copyto", "cat", "deletefile"])
        self.assertIn("--immutable", operations[0])
        self.assertTrue(operations[0][2].startswith(r2.REMOTE + "/_chatgpt-access-probe/"))
        self.assertEqual(operations[0][2], operations[1][1])
        self.assertEqual(operations[0][2], operations[2][1])

if __name__ == "__main__":
    unittest.main()
