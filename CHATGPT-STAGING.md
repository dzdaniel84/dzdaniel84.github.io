# Portfolio staging and R2 maintenance

## Site preview

- Production: `master` → existing GitHub Pages workflow → daniel-zhang.me.
- Staging: `chatgpt/staging` or a feature branch. Open a draft pull request to trigger the existing build-and-test workflow. The deploy job is skipped on pull requests.
- The built `github-pages` artifact is the source for a private ChatGPT staging Site, not a deployment to the public domain. The agent can refresh the separate Site from a successful branch artifact. Review the preview and PR diff before merging to master.
- GitHub source branches are public because this repository is public. The preview itself is private. Unpublished photos should not be committed to this public repository without the owner's permission.

## R2 authorization (owner setup, once)

1. In Cloudflare dashboard, R2 → Manage API tokens: create an Object Read & Write token scoped only to `personal-website-photos`. Do not use an account-wide admin token.
2. In GitHub repository Settings → Environments, create `photo-storage` and constrain deployments to the default branch `master` where available. Add these **environment secrets** via the GitHub settings UI:
   - `R2_ACCESS_KEY_ID`
   - `R2_SECRET_ACCESS_KEY`
   - `R2_ENDPOINT` (the exact S3 API endpoint shown by Cloudflare; not the public photos domain)
3. Review the PR and merge the maintenance workflow when ready. It does not run on push, pull request, or the regular production site build. Run the Portfolio R2 maintenance workflow from `master`, choosing `probe` first. It writes, reads back and removes one random synthetic test object to verify connectivity.
4. For approved new photo files in a branch, choose `plan` with that branch, review the dry run, then choose `upload` with the same pinned commit. The candidate build job does not receive R2 credentials; only a separate job with trusted default-branch scripts can use them. Uploads fail rather than overwrite existing objects; files are checked by downloading and comparing them. Download the verified registry artifact, review changes to `content/photo-assets.json`, and commit it to the candidate branch. Rebuild the staging preview.
5. For removal, first remove references and registry entries from the production site and deploy that change. Explicitly dispatch `delete` with the exact image key twice. The helper refuses registered production objects, wildcards, and prefixes. This is permanent R2 deletion; keep original photos offline. The public R2 origin is separate from the private preview and new R2 uploads can be publicly accessible immediately.

Never put secrets in Git, workflow inputs, or chat. No production site deploy or R2 operation is required just to create or view a staging branch.
