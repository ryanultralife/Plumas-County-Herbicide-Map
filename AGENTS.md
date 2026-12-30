# AGENTS.md: read this first

For every AI and every person who changes this repo: Claude, the Grok bots, Grok CLI, Cursor, Gemini and
Antigravity (agy). `CLAUDE.md` and `GEMINI.md` point here. Project background is in `CONTINUATION.md`.

## Publishing: once each evening (owner's rule, December 29, 2026)

Every build of this site costs money, and so does every old copy Vercel keeps. On December 29 there were
about 100 builds in one afternoon. So:

1. **Merge to `main` as usual. It does not go live by itself.** Everything merged by about 5 PM Pacific goes
   live together at about 5:10 PM. Later merges go live the next evening.
2. **New map records do not wait.** The map reads them from the database, so they show as soon as they are
   loaded. Only changed files wait: pages, code, and figures or lists kept in this repo.
3. **There are no automatic test copies.** A push to a branch or a pull request builds nothing, and Vercel
   posts no check. Do not wait for a Vercel check before merging; use the `Application counts` check.
4. **Batch your work.** Do not start a publish to see your own change live or to make a post current.

### If you need a test copy

Push a new commit to a branch whose name starts with `preview/`:

    git switch -c preview/short-name
    git commit --allow-empty -m "Test copy"
    git push origin preview/short-name

The commit has to be new: Vercel skips one that is already on another branch. It builds in under a minute
and the address shows on the commit. Each later push to that branch builds again, so push only when you
want a new copy. Open your pull request from your ordinary branch, and delete the preview branch when done.

### If it can't wait

Urgent means the site is broken, it shows something wrong, or it shows something private. A new page, new
figures or a post going out is not urgent. Do one of these:

- Start the title of the merge commit with `[urgent]`, for example `[urgent] Fix the blank Oregon map`.
- Or run the **Publish the site** workflow from the Actions tab, and say why:
  `gh workflow run publish.yml -f reason="Oregon map is blank"`

It goes live in a few minutes, with everything else already on `main`.

### Is my change live?

Open `https://www.spraymapca.org/publish.json`. `main_commit` is the commit the live site was made from.

### Leave these alone

`git.deploymentEnabled` in `vercel.json`, `publish.json`, `scripts/publish.sh` and
`.github/workflows/publish.yml`. The publish switches `main` on in `vercel.json` for a minute or two and
then off again, so two short "Publishing" commits an evening are normal. Do not deploy with the Vercel
command line, the Vercel dashboard or a deploy hook. Only the owner changes this rule.

## State pages: one page for all of them

Every page in `states/<state>/` loads `js/state-app.js`, which gives it the California page's tabs, map and
clickable dots. Keep that one script line in each page's `<head>`, and keep the plain page under it: search
engines and readers without JavaScript see it.

- The look and the Transparency tab are copies of `index.html`. After changing any of
  those there, run `python3 build/gen_state_app.py`. The `Application counts` check fails until you do.
- The dots come from the database, one prepared document per state. New records from a source that is already
  listed show after that state is rebuilt. A new source stays off the pages until someone has checked it for
  private names, addresses and contacts and added it to `staging.state_page_sources`.
- `.github/workflows/refresh-state-pages.yml` rebuilds every state once a day, before the evening publish. A
  state that would lose more than 30% of its records keeps its old page and the run fails, so look at that
  source before anything else.
- The research and water-test cards stay on the California page. The state pages link to them and do not repeat them.
- Plans, permits and standing routes are never counted as spraying, and estimates are never drawn as dots.
