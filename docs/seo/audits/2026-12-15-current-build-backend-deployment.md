# Search visibility backend deployment

**15 December 2026** · Production file deployment completed through MCP DTB. All six PHP files were read back and matched the local source. The hosting rewrite was read back separately. SiteGround global page-cache purge returned success.

## Deployed files

Paths below are relative to `drywalltoolbox/wp/wp-content/mu-plugins/`.

| File | Readback SHA-256 | Rollback backup ID |
| --- | --- | --- |
| `dtb-platform/Seo/ProductRoutePolicy.php` | `67e9043def96cb982b42c79ebd4d2defb1d12a7d191e96526313c80415557c13` | New file |
| `dtb-platform/bootstrap.php` | `973fdbfbae79c741a3ccabe757edaa0c37b2190462e422acc89debf1ea183091` | `20261215-125529-cXOhWrbA` |
| `dtb-catalog-platform/Services/BrandNormalizer.php` | `c7d4fd1405f5fce2f1f1d81266661306832d6cf09726ea49d6fa3927db9d3f56` | `20261215-125535-WgsA5VFX` |
| `dtb-platform/Seo/SitemapUrlRepository.php` | `b5038aa86cf269f43d3a282cf08e2b2b36eaefe9b76ee509281b38f62dc6d07a` | `20261215-125539-hP8YoOcZ` |
| `dtb-platform/Seo/SitemapService.php` | `df5e08e94022396dcc27c02fbc024b1bde32f028d6c9eb3f3e0a2e520a51d418` | `20261215-125808-6IRUkGK8` |
| `dtb-platform/Seo/StorefrontRouteRenderer.php` | `031d2a2875d967459ca16d13a053ae54a0cf79a5dfb0ac700c0d09ce119e5387` | `20261215-125552-xpuepICb` |

The sitemap service backup above contains the immediately preceding deployment. Its prior backup is `20261215-125544-uK0sDSgm`. The live root `.htaccess` received only the parts-brand category rewrite, preserving the existing hosting rules. Its SHA-256 changed from `017681acadfd9493f8c3b013069fbd71824817b8dd02b54a85f8d70dbc1a627b` to `4f5a35615ac40691de55015549ed7a8fb64cc30812b3a2c7e8d3480d64dd71f6`.

## Verification and limits

- PHP syntax checks and focused local PHP contract tests passed. The Python audit suite passed 15 tests with one optional browser test skipped.
- The MCP status check succeeded after deployment. The accessible debug log was last modified in October, so it cannot establish current PHP error rates.
- Ordinary production HTTP probes returned a SiteGround CAPTCHA response (202) for the sitemap and sampled storefront routes. Public HTML, live canonical and robots output, rendered links and crawler reachability remain unverified.
- The matching frontend production build completed locally. Webpack reported cache restoration warnings and an entrypoint size warning. Repository-wide lint reported three errors in unrelated files. The frontend was not published by this backend deployment.
- No Google indexing or traffic improvement has been measured for this release.

## Matching frontend release

[Production publish #218](https://github.com/drywalltoolbox/dwt.production/actions/runs/49546357382) completed successfully from `7e767b1212ee12f62fcdcfb1a3008c197185d6b7`. This commit includes the SEO frontend changes. The build, managed-file snapshot and publish, and deployed-hash and public-root verification steps succeeded. The separate storefront HTML and hydration checks remain open because the public audit client received a SiteGround challenge.

## Recovery

Use the recorded MCP backups with guarded writes to restore affected files if needed. Revert the bootstrap dependency before removing the new policy file. For `.htaccess`, remove only the new parts-brand category rule after checking the current file hash and surrounding rules. Purge the page cache after a rollback and recheck representative routes. Preserve any unrelated changes made since deployment.

## Follow-up validation

[Release #218 validation](2026-12-15-release-218-validation.md) identified two additional catalog dependencies missing from the initial deployment. Both were subsequently deployed and read back, and live API filtering was retested.
