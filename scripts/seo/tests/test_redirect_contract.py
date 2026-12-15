import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class RedirectContractTests(unittest.TestCase):
    def test_public_product_route_loads_specification_policy(self):
        bootstrap = (ROOT / 'drywalltoolbox/wp/wp-content/mu-plugins/dtb-catalog-platform/bootstrap.php').read_text(encoding='utf-8')
        public_branch = bootstrap.split('$_dtb_request_path', 1)[1].split('} elseif', 1)[0]
        policy = "require_once __DIR__ . '/Domain/CatalogSpecificationPolicy.php';"
        route = "require_once __DIR__ . '/Application/RegisterStorefrontProductRoute.php';"
        self.assertIn(policy, public_branch)
        self.assertIn(route, public_branch)
        self.assertLess(public_branch.index(policy), public_branch.index(route))

    def test_aliases_resolve_both_legacy_bases_before_generic_redirect(self):
        routing = (ROOT / "drywalltoolbox/.htaccess").read_bytes()
        self.assertEqual(routing, (ROOT / "frontend/.htaccess").read_bytes())
        text = routing.decode("utf-8")
        generic = text.index("RewriteRule ^product/([^/]+)/?$")
        rules = re.findall(
            r"RewriteRule (\^products\?/[a-z0-9_-]+/\?\$) (/products/[a-z0-9_-]+) \[R=301,L,NE\]",
            text[:generic],
        )
        self.assertEqual(len(rules), 13)
        for pattern, destination in rules:
            slug = pattern.removeprefix("^products?/").removesuffix("/?$")
            for base in ("product", "products"):
                for slash in ("", "/"):
                    self.assertIsNotNone(re.fullmatch(pattern, f"{base}/{slug}{slash}"))
            self.assertNotEqual(destination, f"/products/{slug}")
            self.assertIsNone(re.fullmatch(pattern, f"products/{slug}-other"))


if __name__ == "__main__":
    unittest.main()
