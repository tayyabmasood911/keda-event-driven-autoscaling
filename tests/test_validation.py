import os
import unittest
import yaml


def load_docs(path):
    with open(path, "r", encoding="utf-8") as f:
        return [d for d in yaml.safe_load_all(f) if d]


class TestKedaManifests(unittest.TestCase):
    def test_core_files_exist(self):
        required = [
            "README.md",
            "Makefile",
            ".github/workflows/ci.yml",
            "config/production.env.example",
            "serviceaccount.yaml",
            "redis-secret.example.yaml",
            "consumer-deployment.yaml",
            "redis-consumer-deployment.yaml",
            "worker.py",
            "trigger-auth.yaml",
            "scaledobject-sqs.yaml",
            "scaledobject-redis.yaml",
            "scaledjob-sqs.yaml",
        ]
        for path in required:
            self.assertTrue(os.path.exists(path), f"{path} must be present")

    def test_all_yaml_parses(self):
        for name in os.listdir("."):
            if name.endswith((".yaml", ".yml")):
                docs = load_docs(name)
                self.assertGreater(len(docs), 0, f"{name} must contain YAML documents")
                for doc in docs:
                    self.assertIn("apiVersion", doc, name)
                    self.assertIn("kind", doc, name)

    def test_serviceaccount_and_secret_references(self):
        sa_docs = load_docs("serviceaccount.yaml")
        sa_names = {d["metadata"]["name"] for d in sa_docs if d["kind"] == "ServiceAccount"}
        consumer = load_docs("consumer-deployment.yaml")[0]
        self.assertIn(consumer["spec"]["template"]["spec"]["serviceAccountName"], sa_names)

        secret_docs = load_docs("redis-secret.example.yaml")
        secret_keys = {
            d["metadata"]["name"]: set(d.get("stringData", {}).keys())
            for d in secret_docs
            if d["kind"] == "Secret"
        }
        trigger_auths = load_docs("trigger-auth.yaml")
        redis_auth = [t for t in trigger_auths if t["metadata"]["name"] == "redis-trigger-auth"][0]
        for ref in redis_auth["spec"]["secretTargetRef"]:
            self.assertIn(ref["name"], secret_keys)
            self.assertIn(ref["key"], secret_keys[ref["name"]])

    def test_scaledobject_targets_exist(self):
        deployments = {
            load_docs("consumer-deployment.yaml")[0]["metadata"]["name"],
            load_docs("redis-consumer-deployment.yaml")[0]["metadata"]["name"],
        }
        for path in ["scaledobject-sqs.yaml", "scaledobject-redis.yaml"]:
            so = load_docs(path)[0]
            self.assertEqual(so["kind"], "ScaledObject")
            self.assertIn(so["spec"]["scaleTargetRef"]["name"], deployments)


if __name__ == "__main__":
    unittest.main()
