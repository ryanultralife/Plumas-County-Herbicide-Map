#!/usr/bin/env bash
# Publish the site once. Run only by .github/workflows/publish.yml, never by hand.
#
#   scripts/publish.sh evening   once a Pacific day, at or after 5 PM, only if something changed
#   scripts/publish.sh urgent    right now
#
# Vercel does not build main on its own (vercel.json, git.deploymentEnabled). Vercel reads that setting
# from the commit that was pushed, so this makes two commits: one with main switched on, which Vercel
# builds and puts live, and one that switches it off again. No Vercel key is needed.
set -euo pipefail

KIND="${1:?evening or urgent}"
ON='"main": true'
OFF='"main": false'
TZ_SITE='America/Los_Angeles'
TODAY="$(TZ=$TZ_SITE date +%F)"
WAIT_TRIES="${WAIT_TRIES:-40}"
WAIT_SECONDS="${WAIT_SECONDS:-15}"

git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'

field() { python3 -c 'import json,sys; print(json.load(open("publish.json")).get(sys.argv[1],""))' "$1"; }

latest() { git fetch -q origin main && git checkout -q -B main origin/main; }

switch_main() { # switch_main FROM TO: flips exactly one line, or stops
  [ "$(grep -c "\"main\": \(true\|false\)" vercel.json)" = 1 ] || { echo "vercel.json has no single main switch"; exit 1; }
  sed -i "s/$1/$2/" vercel.json
  grep -q "$2" vercel.json
}

# commit_on_latest FUNCTION MESSAGE: redo the edit on the newest main until the push goes through
commit_on_latest() {
  local i
  for i in 1 2 3 4 5 6; do
    latest
    "$1"
    git add vercel.json publish.json
    git diff --cached --quiet && return 0
    git commit -q -m "$2"
    git push -q origin main && return 0
    sleep $((i * 2))
  done
  echo "could not push to main"; return 1
}

latest
if [ "$KIND" = evening ]; then
  if [ "$(TZ=$TZ_SITE date +%-H)" -lt 17 ]; then echo "Before 5 PM Pacific. Nothing to do."; exit 0; fi
  if [ "$(field evening)" = "$TODAY" ]; then echo "Already published this evening."; exit 0; fi
  last="$(field main_commit)"
  if [ -n "$last" ] && git cat-file -e "$last^{commit}" 2>/dev/null \
     && git diff --quiet "$last" HEAD -- . ':(exclude)vercel.json' ':(exclude)publish.json'; then
    echo "Nothing changed since the last publish."; exit 0
  fi
fi

cp publish.json /tmp/publish.before.json

turn_on() {
  KIND="$KIND" TODAY="$TODAY" SHA="$(git rev-parse HEAD)" python3 - <<'PY'
import datetime, json, os
d = json.load(open('publish.json'))
if os.environ['KIND'] == 'evening':
    d['evening'] = os.environ['TODAY']
d['kind'] = os.environ['KIND']
d['published_at'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
d['main_commit'] = os.environ['SHA']
with open('publish.json', 'w') as f:
    json.dump(d, f, indent=2)
    f.write('\n')
PY
  switch_main "$OFF" "$ON"
}
turn_off() { switch_main "$ON" "$OFF"; }
turn_off_failed() { turn_off; cp /tmp/publish.before.json publish.json; }

# From the first commit on, whatever happens, main is switched off again.
finish() {
  local code=$?
  trap - EXIT
  if [ "$code" = 0 ]; then
    commit_on_latest turn_off "Publishing: done, main switched off again"
  else
    commit_on_latest turn_off_failed "Publishing: did not go live, main switched off again" || true
    exit "$code"
  fi
}
trap finish EXIT

commit_on_latest turn_on "Publishing: $KIND $TODAY"
sha="$(git rev-parse HEAD)"
echo "Asked Vercel to publish $sha"

state=''
for _ in $(seq "$WAIT_TRIES"); do
  sleep "$WAIT_SECONDS"
  state="$(gh api "repos/$GITHUB_REPOSITORY/commits/$sha/status" --jq '[.statuses[]|select(.context=="Vercel")|.state][0] // ""' || true)"
  echo "Vercel: ${state:-nothing yet}"
  case "$state" in
    success) echo "Live."; exit 0 ;;
    failure|error) echo "Vercel could not build it. The site stays on the last good version."; exit 1 ;;
  esac
done
echo "Vercel did not answer in time."; exit 1
